#!/usr/bin/env python3
"""Render punch-in zooms and rendered motion-graphic clips over an edited video, keeping its audio."""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def asset_path(value, root):
    path = Path(value).expanduser()
    return (root / path).resolve() if not path.is_absolute() else path.resolve()


def number(value, name, low=0.0, high=math.inf):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f'{name} must be a number from {low} to {high}')
    return float(value)


def probe(path):
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                               'format=duration:stream=codec_type,width,height,r_frame_rate', '-of', 'json', str(path)]))
    video = next((s for s in info.get('streams', []) if s['codec_type'] == 'video'), None)
    if video is None:
        raise ValueError(f'No video stream: {path}')
    num, den = video['r_frame_rate'].split('/')
    return video['width'], video['height'], float(info['format']['duration']), float(num) / float(den or 1)


def zoom_filter(zooms, width, height, fps, length, max_scale):
    """zoompan with one expression: each zoom ramps in, holds, and ramps out around its beat."""
    if not zooms:
        return None
    terms, cx_terms, cy_terms, previous = [], [], [], -math.inf
    for z in sorted(zooms, key=lambda z: z['start']):
        start, end = number(z['start'], 'zoom start', 0, length), number(z['end'], 'zoom end', 0, length)
        scale = number(z.get('scale', 1.15), 'zoom scale', 1.0, max_scale)
        ramp = number(z.get('ramp', 0.25), 'zoom ramp', 0.04, 2)
        cx, cy = number(z.get('cx', 0.5), 'zoom cx', 0, 1), number(z.get('cy', 0.5), 'zoom cy', 0, 1)
        a, b = max(0.0, start - ramp * 0.6), min(length, end + ramp * 0.6)
        if end <= start or a < previous:
            raise ValueError('Zooms must have end > start and must not overlap, including their ramps')
        previous = b
        env = f'min(clip((it-{a:.4f})/{ramp:.4f},0,1),clip(({b:.4f}-it)/{ramp:.4f},0,1))'
        terms.append(f'{scale - 1:.4f}*{env}')
        inside = f'between(it,{a:.4f},{b:.4f})'
        cx_terms.append(f'{cx - 0.5:.4f}*{inside}')
        cy_terms.append(f'{cy - 0.5:.4f}*{inside}')
    zexpr = '1+' + '+'.join(terms)
    cx = '0.5+' + '+'.join(cx_terms)
    cy = '0.5+' + '+'.join(cy_terms)
    x = f"clip(({cx})*iw-iw/zoom/2,0,iw-iw/zoom)"
    y = f"clip(({cy})*ih-ih/zoom/2,0,ih-ih/zoom)"
    return f"scale={width * 2}:{height * 2},zoompan=z='{zexpr}':x='{x}':y='{y}':d=1:s={width}x{height}:fps={fps:.6f}"


def run(plan_path, output_path):
    plan_path = Path(plan_path).resolve()
    plan = json.loads(plan_path.read_text())
    root = plan_path.parent
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        raise ValueError('ffmpeg and ffprobe are required')
    source = asset_path(plan['video'], root)
    output = Path(output_path).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f'Video not found: {source}')
    if output.exists():
        raise ValueError(f'Output already exists: {output}')
    width, height, length, fps = probe(source)
    if width % 2 or height % 2:
        raise ValueError('Video dimensions must be even for H.264 output')
    zooms, graphics = plan.get('zooms', []), plan.get('graphics', [])
    if not isinstance(zooms, list) or not isinstance(graphics, list) or not (zooms or graphics):
        raise ValueError('Give at least one zoom or graphic')
    cmd = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-n', '-i', str(source)]
    filters, last = [], '0:v:0'
    zf = zoom_filter(zooms, width, height, fps, length, number(plan.get('maxZoom', 1.5), 'maxZoom', 1, 3))
    if zf:
        filters.append(f'[{last}]{zf},setsar=1[z]')
        last = 'z'
    for i, g in enumerate(graphics, 1):
        asset = asset_path(g['file'], root)
        if not asset.is_file():
            raise ValueError(f'Graphic not found: {asset}')
        gw, gh, glen, _ = probe(asset)
        if abs(gw / gh - width / height) > 0.01:
            raise ValueError(f'{asset.name} is {gw}x{gh}; render graphics at the video canvas aspect ({width}x{height})')
        at = number(g['at'], 'graphic at', 0, length)
        duration = number(g.get('duration', glen), 'graphic duration', 0.04, glen + 0.001)
        if at + duration > length + 0.001:
            raise ValueError(f'{asset.name} runs past the end of the video')
        cmd.extend(['-i', str(asset)])
        filters.append(f'[{i}:v:0]trim=duration={duration:.4f},setpts=PTS-STARTPTS+{at:.4f}/TB,'
                       f'scale={width}:{height},format=rgba[g{i}]')
        filters.append(f"[{last}][g{i}]overlay=0:0:eof_action=pass:repeatlast=0:format=auto:"
                       f"enable='between(t,{at:.4f},{at + duration:.4f})'[v{i}]")
        last = f'v{i}'
    cmd.extend(['-filter_complex', ';'.join(filters), '-map', f'[{last}]', '-map', '0:a?', '-map_metadata', '0',
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-t', f'{length:.4f}', str(output)])
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    print(f'Full edit: {output} ({len(zooms)} zooms, {len(graphics)} graphics)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    try:
        run(args.plan, args.out)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError, json.JSONDecodeError) as e:
        sys.exit(f'Composite failed: {e}')
