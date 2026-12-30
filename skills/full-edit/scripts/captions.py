#!/usr/bin/env python3
"""Group word-timed transcripts into captions, write SRT, and burn styled captions into a video.

Rendering uses Pillow and plain ffmpeg overlays, so it works without libass or drawtext.
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FONT = Path(__file__).resolve().parents[1] / 'assets' / 'fonts' / 'Inter-Bold.otf'
DEFAULTS = {
    'mode': 'word', 'maxWords': 3, 'maxChars': 22, 'maxLines': 2, 'sizePctOfHeight': 5.5,
    'yPct': 72, 'color': '#FFFFFF', 'highlight': '#FFD400', 'stroke': '#000000',
    'strokePct': 12, 'box': None, 'boxPadPct': 35, 'uppercase': False,
    'fontFile': None, 'gapBreak': 0.45, 'hold': 0.4,
}
_split = re.compile(r'^(\W*)(.*?)(\W*)$', re.S)


def load_words(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict) and 'results' in data:
        raw = data['results']['channels'][0]['alternatives'][0]['words']
        words = [{'text': w.get('punctuated_word') or w['word'], 'start': w['start'], 'end': w['end']} for w in raw]
    else:
        words = data['words'] if isinstance(data, dict) else data
    out = []
    for w in words:
        text = str(w['text']).strip()
        start, end = float(w['start']), float(w['end'])
        if not text:
            continue
        if not (math.isfinite(start) and math.isfinite(end)) or start < 0 or end < start:
            raise ValueError(f'Invalid word timing: {w}')
        out.append({'text': text, 'start': start, 'end': end})
    if not out:
        raise ValueError('Transcript has no timed words')
    if any(b['start'] < a['start'] for a, b in zip(out, out[1:])):
        raise ValueError('Words must be in time order')
    return out


def apply_corrections(words, path):
    if not path:
        return []
    cfg = json.loads(Path(path).read_text())
    auto = {k.lower(): v for k, v in cfg.get('auto', {}).items()}
    flag = {w.lower() for w in cfg.get('flag', [])}
    flagged = []
    for w in words:
        pre, core, post = _split.match(w['text']).groups()
        if core.lower() in auto:
            w['text'] = pre + auto[core.lower()] + post
        elif core.lower() in flag:
            flagged.append(f"{w['start']:.2f}s {core}")
    return flagged


def chunk(words, style):
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = w['text'].rstrip()
        chars = sum(len(x['text']) for x in cur) + len(cur) - 1
        gap = words[i + 1]['start'] - w['end'] if i + 1 < len(words) else math.inf
        if (text.endswith(('.', '!', '?')) or (text.endswith((',', ':', ';')) and len(cur) >= 2)
                or len(cur) >= style['maxWords'] or chars >= style['maxChars'] or gap > style['gapBreak']):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def core(text):
    return _split.match(text).group(2).lower()


def events(chunks, style, keywords):
    """One event per caption state: a line (line mode) or a line with its active word (word mode)."""
    out = []
    for ci, ch in enumerate(chunks):
        nxt = chunks[ci + 1][0]['start'] if ci + 1 < len(chunks) else math.inf
        line_end = min(ch[-1]['end'] + style['hold'], nxt)
        keys = [core(w['text']) in keywords for w in ch]
        if style['mode'] == 'line':
            out.append({'start': ch[0]['start'], 'end': line_end, 'words': [w['text'] for w in ch], 'hot': keys})
            continue
        for wi, w in enumerate(ch):
            end = ch[wi + 1]['start'] if wi + 1 < len(ch) else line_end
            hot = [k or j == wi for j, k in enumerate(keys)]
            out.append({'start': w['start'], 'end': max(end, w['start'] + 0.04), 'words': [x['text'] for x in ch], 'hot': hot})
    return out


def srt_time(t):
    ms = round(t * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def write_srt(chunks, style, path):
    lines = []
    for i, ch in enumerate(chunks, 1):
        nxt = chunks[i][0]['start'] if i < len(chunks) else math.inf
        end = min(ch[-1]['end'] + style['hold'], nxt)
        text = ' '.join(w['text'] for w in ch)
        lines.append(f"{i}\n{srt_time(ch[0]['start'])} --> {srt_time(end)}\n{text.upper() if style['uppercase'] else text}\n")
    Path(path).write_text('\n'.join(lines), encoding='utf-8')


def rgb(value):
    value = value.lstrip('#')
    if not re.fullmatch(r'[0-9a-fA-F]{6}', value):
        raise ValueError(f'Colours must be #RRGGBB, got {value!r}')
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def layout(words, font, draw, max_width, max_lines):
    """Greedy-wrap words into at most max_lines lines that fit max_width."""
    space = draw.textlength(' ', font=font)
    lines, cur, width = [], [], 0
    for i, w in enumerate(words):
        wl = draw.textlength(w, font=font)
        if cur and width + space + wl > max_width and len(lines) + 1 < max_lines:
            lines.append(cur)
            cur, width = [], 0
        cur.append(i)
        width += (space if len(cur) > 1 else 0) + wl
    lines.append(cur)
    return lines


def render_band(event, style, size, font_path):
    from PIL import Image, ImageDraw, ImageFont
    width, height = size
    px = max(8, round(height * style['sizePctOfHeight'] / 100))
    words = [w.upper() if style['uppercase'] else w for w in event['words']]
    max_width = width * 0.88
    while True:
        font = ImageFont.truetype(str(font_path), px)
        probe = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        lines = layout(words, font, probe, max_width, style['maxLines'])
        widths = [sum(probe.textlength(words[i], font=font) for i in ln) + probe.textlength(' ', font=font) * (len(ln) - 1) for ln in lines]
        if max(widths) <= max_width or px <= 8:
            break
        px = max(8, int(px * 0.9))
    stroke = round(px * style['strokePct'] / 100) if style['stroke'] else 0
    ascent, descent = font.getmetrics()
    line_h = ascent + descent
    pad = round(px * style['boxPadPct'] / 100) if style['box'] else 0
    band_h = (line_h * len(lines)) + round(px * 0.15) * (len(lines) - 1) + 2 * (pad + stroke) + 4
    img = Image.new('RGBA', (width, band_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    space = draw.textlength(' ', font=font)
    y = pad + stroke + 2
    if style['box']:
        bw = max(widths) + 2 * pad
        draw.rounded_rectangle([(width - bw) / 2, 0, (width + bw) / 2, band_h - 1], radius=round(px * 0.3), fill=rgb(style['box']))
    for ln, lw in zip(lines, widths):
        x = (width - lw) / 2
        for i in ln:
            fill = rgb(style['highlight'] if event['hot'][i] else style['color'])
            draw.text((x, y), words[i], font=font, fill=fill, stroke_width=stroke,
                      stroke_fill=rgb(style['stroke']) if stroke else None)
            x += draw.textlength(words[i], font=font) + space
        y += line_h + round(px * 0.15)
    return img


def probe(path):
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                               'format=duration:stream=codec_type,width,height,r_frame_rate', '-of', 'json', str(path)]))
    video = next((s for s in info.get('streams', []) if s['codec_type'] == 'video'), None)
    if video is None:
        raise ValueError('Input has no video stream')
    return video['width'], video['height'], float(info['format']['duration']), video['r_frame_rate']


def burn(video, evs, style, out, alpha=False):
    from PIL import Image
    width, height, duration, fps = probe(video)
    if width % 2 or height % 2:
        raise ValueError('Video dimensions must be even for H.264 output')
    font_path = Path(style['fontFile']).expanduser() if style['fontFile'] else FONT
    if not font_path.is_file():
        raise ValueError(f'Font not found: {font_path}')
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        bands = [render_band(e, style, (width, height), font_path) for e in evs]
        band_h = max(b.height for b in bands)
        top = min(max(0, round(height * style['yPct'] / 100 - band_h / 2)), height - band_h)
        blank = tmp / 'blank.png'
        Image.new('RGBA', (width, band_h), (0, 0, 0, 0)).save(blank)
        entries, cursor = [], 0.0
        for i, (e, band) in enumerate(zip(evs, bands)):
            start, end = max(e['start'], cursor), min(e['end'], duration)
            if end <= start:
                continue
            if start > cursor:
                entries.append((blank, start - cursor))
            frame = Image.new('RGBA', (width, band_h), (0, 0, 0, 0))
            frame.paste(band, (0, (band_h - band.height) // 2))
            path = tmp / f'c{i:05d}.png'
            frame.save(path)
            entries.append((path, end - start))
            cursor = end
        if cursor < duration:
            entries.append((blank, duration - cursor))
        listing = ['ffconcat version 1.0'] + [f"file '{p.name}'\nduration {d:.4f}" for p, d in entries] + [f"file '{entries[-1][0].name}'"]
        (tmp / 'captions.ffconcat').write_text('\n'.join(listing) + '\n')
        if alpha:
            cmd = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-n', '-f', 'concat', '-safe', '0',
                   '-i', str(tmp / 'captions.ffconcat'), '-vf',
                   f'format=rgba,pad={width}:{height}:0:{top}:color=0x00000000,fps={fps},format=argb',
                   '-c:v', 'qtrle', '-t', f'{duration:.4f}', str(out)]
        else:
            cmd = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-n', '-i', str(video), '-f', 'concat', '-safe', '0',
                   '-i', str(tmp / 'captions.ffconcat'), '-filter_complex',
                   f'[1:v]format=rgba[c];[0:v][c]overlay=0:{top}:eof_action=pass:format=auto[v]',
                   '-map', '[v]', '-map', '0:a?', '-map_metadata', '0', '-c:v', 'libx264', '-crf', '18',
                   '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-t', f'{duration:.4f}', str(out)]
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('transcript', help='Deepgram response JSON, or {"words":[{"text","start","end"}]}')
    p.add_argument('--video', help='video to caption; timestamps must be on its timeline')
    p.add_argument('--out', help='new captioned video path')
    p.add_argument('--srt', help='write an SRT file')
    p.add_argument('--overlay-out', help='write a transparent caption-only .mov (QuickTime Animation) sized and timed to --video, for placing in an editor')
    p.add_argument('--style', help='JSON style file; see SKILL.md')
    p.add_argument('--keywords', default='', help='comma-separated words always shown in the highlight colour')
    p.add_argument('--corrections', help='JSON {"auto": {"wrong": "Right"}, "flag": ["word"]}')
    p.add_argument('--until', type=float, help='only caption words starting before this second (for previews)')
    a = p.parse_args()
    if not (a.srt or a.out or a.overlay_out):
        p.error('Give --out or --overlay-out (with --video), and/or --srt')
    if (a.out or a.overlay_out) and not a.video:
        p.error('--out and --overlay-out need --video')
    if a.overlay_out and not a.overlay_out.lower().endswith('.mov'):
        p.error('--overlay-out must be a .mov file')
    style = dict(DEFAULTS)
    if a.style:
        style.update(json.loads(Path(a.style).read_text()))
    if style['mode'] not in ('word', 'line'):
        raise ValueError('mode must be "word" or "line"')
    words = load_words(a.transcript)
    flagged = apply_corrections(words, a.corrections)
    if a.until is not None:
        words = [w for w in words if w['start'] < a.until]
    keywords = {core(k) for k in a.keywords.split(',') if k.strip()}
    chunks = chunk(words, style)
    for target in (a.srt, a.out, a.overlay_out):
        if target and Path(target).expanduser().exists():
            raise ValueError(f'Output already exists: {target}')
    if a.srt:
        write_srt(chunks, style, Path(a.srt).expanduser())
        print(f'SRT: {a.srt} ({len(chunks)} captions)')
    if a.out or a.overlay_out:
        if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
            raise ValueError('ffmpeg and ffprobe are required')
        video = Path(a.video).expanduser().resolve()
        if not video.is_file():
            raise ValueError(f'Video not found: {video}')
        evs = events(chunks, style, keywords)
        if a.out:
            burn(video, evs, style, Path(a.out).expanduser().resolve())
            print(f'Captioned video: {a.out} ({len(chunks)} captions, {style["mode"]} mode)')
        if a.overlay_out:
            burn(video, evs, style, Path(a.overlay_out).expanduser().resolve(), alpha=True)
            print(f'Caption overlay: {a.overlay_out} (transparent, {len(chunks)} captions)')
    if flagged:
        print('Check these words in context: ' + ', '.join(flagged))


if __name__ == '__main__':
    try:
        main()
    except ImportError:
        sys.exit('Caption rendering needs Pillow: pip install pillow')
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as e:
        sys.exit(f'Captions failed: {e}')
