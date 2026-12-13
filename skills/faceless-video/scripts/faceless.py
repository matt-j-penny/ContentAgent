#!/usr/bin/env python3
"""Faceless video pipeline helpers. All state lives in one job folder.

  faceless.py tts        <job>               script.md -> voiceover.mp3 (Inworld; needs INWORLD_API_KEY)
  faceless.py transcribe <job>               voiceover.mp3 -> transcript.json + words.json (Deepgram)
  faceless.py check      <job>               validate shots.json against words.json, the cut speed and images/
  faceless.py render     <job> --out FILE    images/NN.png (or clips/NN.mp4) + voiceover.mp3 -> MP4 with Ken Burns moves

Settings come from <job>/settings.json; missing keys use DEFAULTS.
"""
import argparse
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

FPS = 30
CANVAS = {'9:16': (1080, 1920), '16:9': (1920, 1080), '1:1': (1080, 1080), '4:5': (1080, 1350)}
SPACING = {'fast': (1.2, 3.5), 'medium': (2.0, 5.0), 'slow': (3.0, 8.0)}
DEFAULTS = {'length': 60, 'aspect': '9:16', 'visuals': 'images', 'cut_speed': 'fast', 'ken_burns': 1.12,
            'voice': 'Blake', 'tts_model': 'inworld-tts-2', 'speaking_rate': 1.0}


def settings(job):
    s = dict(DEFAULTS)
    path = job / 'settings.json'
    if path.exists():
        s.update(json.loads(path.read_text()))
    if s['aspect'] not in CANVAS or s['cut_speed'] not in SPACING or s['visuals'] not in ('images', 'video'):
        raise ValueError(f'Invalid settings: aspect {list(CANVAS)}, cut_speed {list(SPACING)}, visuals images|video')
    if not 1.0 <= float(s['ken_burns']) <= 1.4:
        raise ValueError('ken_burns must be between 1.0 and 1.4')
    return s


def env_key(name):
    if not os.environ.get(name):
        raise ValueError(f'{name} is not set. Add it to your environment (for Claude Code, the env block of ~/.claude/settings.json); never paste keys into chat')
    return os.environ[name]


def duration(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)]))


def spoken_text(md):
    lines = [l.strip() for l in md.splitlines()]
    return ' '.join(l for l in lines if l and not l.startswith(('#', '>', '<!--')))


def chunks(text, limit=1900):
    out, cur = [], ''
    for sent in re.split(r'(?<=[.!?])\s+', text):
        if cur and len(cur) + len(sent) + 1 > limit:
            out.append(cur)
            cur = sent
        else:
            cur = f'{cur} {sent}'.strip()
    return out + ([cur] if cur else [])


def post_json(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **headers})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def cmd_tts(job):
    s = settings(job)
    out = job / 'voiceover.mp3'
    if out.exists():
        raise ValueError(f'{out} already exists; move it aside to make a new one')
    text = spoken_text((job / 'script.md').read_text())
    auth = {'Authorization': f"Basic {env_key('INWORLD_API_KEY')}"}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []
        for i, c in enumerate(chunks(text)):
            r = post_json('https://api.inworld.ai/tts/v1/voice', {
                'text': c, 'voiceId': s['voice'], 'modelId': s['tts_model'],
                'audioConfig': {'audioEncoding': 'MP3', 'speakingRate': float(s['speaking_rate'])}}, auth)
            part = tmp / f'{i:03d}.mp3'
            part.write_bytes(base64.b64decode(r['audioContent']))
            parts.append(part)
        (tmp / 'list.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts))
        subprocess.run(['ffmpeg', '-v', 'error', '-n', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt'), '-c', 'copy', str(out)], check=True)
    target = float(s['length'])
    got = duration(out)
    print(f'voiceover.mp3: {got:.1f}s (target {target:.0f}s, {100 * (got - target) / target:+.0f}%), voice {s["voice"]}, {len(text.split())} words')


def cmd_transcribe(job):
    url = 'https://api.deepgram.com/v1/listen?model=nova-2&smart_format=true&punctuate=true&paragraphs=true&utterances=true&words=true'
    req = urllib.request.Request(url, data=(job / 'voiceover.mp3').read_bytes(), headers={
        'Authorization': f"Token {env_key('DEEPGRAM_API_KEY')}", 'Content-Type': 'audio/mpeg'})
    with urllib.request.urlopen(req, timeout=300) as r:
        t = json.loads(r.read())
    (job / 'transcript.json').write_text(json.dumps(t))
    words = [{'text': w['punctuated_word'], 'start': round(w['start'], 3), 'end': round(w['end'], 3)}
             for w in t['results']['channels'][0]['alternatives'][0]['words']]
    if not words:
        raise ValueError('Deepgram returned no words')
    (job / 'words.json').write_text(json.dumps({'words': words}, indent=0))
    print(f'words.json: {len(words)} words, last ends {words[-1]["end"]:.2f}s')
    for w in words[:10]:
        print(f'  {w["start"]:6.2f}  {w["text"]}')


def load_shots(job, end):
    shots = json.loads((job / 'shots.json').read_text())['shots']
    if not shots:
        raise ValueError('shots.json has no shots')
    frames = [0] + [round(float(x['start']) * FPS) for x in shots[1:]] + [round(end * FPS)]
    for i, x in enumerate(shots):
        x['start'], x['end'] = frames[i] / FPS, frames[i + 1] / FPS
    return shots


def problems(shots, words, cut_speed):
    lo, hi = SPACING[cut_speed]
    starts = {round(w['start'], 2) for w in words}
    found = []
    for i, x in enumerate(shots):
        length = x['end'] - x['start']
        if length <= 0:
            found.append(f'shot {i}: starts must be strictly increasing')
        elif length > hi + 0.05:
            found.append(f'shot {i}: {length:.2f}s is longer than the {cut_speed} limit of {hi}s')
        elif length < lo - 0.05 and i < len(shots) - 1:
            found.append(f'shot {i}: {length:.2f}s is shorter than the {cut_speed} limit of {lo}s')
        if i and round(x['start'], 2) not in starts and not any(abs(x['start'] - st) <= 1 / FPS for st in starts):
            found.append(f'shot {i}: start {x["start"]:.2f}s is not a word start in words.json')
        if not x.get('prompt'):
            found.append(f'shot {i}: missing prompt')
    return found


def media(job, i, visuals):
    clip = job / 'clips' / f'{i:02d}.mp4'
    if visuals == 'video' and clip.exists():
        return clip
    for ext in ('png', 'jpg', 'jpeg', 'webp'):
        img = job / 'images' / f'{i:02d}.{ext}'
        if img.exists():
            return img
    return None


def cmd_check(job):
    s = settings(job)
    end = duration(job / 'voiceover.mp3')
    words = json.loads((job / 'words.json').read_text())['words']
    shots = load_shots(job, end)
    found = problems(shots, words, s['cut_speed'])
    for i, x in enumerate(shots):
        have = media(job, i, s['visuals'])
        print(f'{i:02d}  {x["start"]:6.2f}s  {x["end"] - x["start"]:4.1f}s  {x.get("anchor", ""):<18} {"ok" if have else "missing"}  {x.get("prompt", "")[:60]}')
    if found:
        print('\n'.join(['', 'Problems:'] + found))
        sys.exit(1)
    print(f'{len(shots)} shots cover {end:.1f}s of voiceover')


def segment_cmd(src, n, w, h, motion, out):
    if src.suffix == '.mp4':
        vf = f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},format=yuv420p'
        inputs = ['-stream_loop', '-1', '-i', str(src)]
    else:
        a, b = motion
        z = f'{a}+({b - a:.4f})*on/{max(n - 1, 1)}'
        vf = (f'scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2},'
              f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={w}x{h}:fps={FPS},format=yuv420p")
        inputs = ['-i', str(src)]
    return ['ffmpeg', '-v', 'error', '-y', *inputs, '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264',
            '-preset', 'veryfast', '-crf', '16', '-r', str(FPS), str(out)]


def cmd_render(job, out):
    s = settings(job)
    out = Path(out).expanduser()
    out = out if out.is_absolute() else job / out
    if out.exists():
        raise ValueError(f'Output already exists: {out}')
    w, h = CANVAS[s['aspect']]
    voice = job / 'voiceover.mp3'
    end = duration(voice)
    shots = load_shots(job, end)
    sources = [media(job, i, s['visuals']) for i in range(len(shots))]
    missing = [i for i, m in enumerate(sources) if m is None]
    if missing:
        raise ValueError(f'Missing images for shots {missing}; expected images/NN.png')
    strength = float(s['ken_burns'])
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, (x, src) in enumerate(zip(shots, sources)):
            n = round((x['end'] - x['start']) * FPS)
            motion = (1.0, strength) if i % 2 == 0 else (strength, 1.0)
            subprocess.run(segment_cmd(src, n, w, h, motion, tmp / f'{i:03d}.mp4'), check=True)
        (tmp / 'list.txt').write_text(''.join(f"file '{i:03d}.mp4'\n" for i in range(len(shots))))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt'),
                        '-c', 'copy', str(tmp / 'visuals.mp4')], check=True)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', str(tmp / 'visuals.mp4'), '-i', str(voice), '-map', '0:v:0',
                        '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{end:.3f}', str(out)], check=True)
    print(f'Rendered {out}: {len(shots)} shots, {end:.1f}s, {w}x{h}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['tts', 'transcribe', 'check', 'render'])
    p.add_argument('job', type=Path)
    p.add_argument('--out')
    a = p.parse_args()
    job = a.job.expanduser().resolve()
    if not job.is_dir():
        raise ValueError(f'Job folder not found: {job}')
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise ValueError('ffmpeg and ffprobe are required')
    if a.cmd == 'render' and not a.out:
        p.error('render needs --out')
    {'tts': lambda: cmd_tts(job), 'transcribe': lambda: cmd_transcribe(job), 'check': lambda: cmd_check(job),
     'render': lambda: cmd_render(job, a.out)}[a.cmd]()


if __name__ == '__main__':
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as e:
        sys.exit(f'Faceless video failed: {e}')
