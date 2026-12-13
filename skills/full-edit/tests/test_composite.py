#!/usr/bin/env python3
"""Check zoom framing, transparent and opaque graphic placement, audio preservation and validation."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'composite.py'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def ff(*args): subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)
    ff('-f', 'lavfi', '-i', 'color=red:size=160x240:rate=25', '-f', 'lavfi', '-i', 'color=blue:size=160x240:rate=25',
       '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=44100', '-filter_complex', '[0:v][1:v]hstack[v]', '-map', '[v]',
       '-map', '2:a', '-t', '4', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(root / 'source.mp4'))
    ff('-f', 'lavfi', '-i', 'color=black@0.0:size=320x240:rate=25,format=rgba', '-t', '1',
       '-vf', "geq=r='0':g='255':b='0':a='if(lt(Y,60),255,0)'", '-c:v', 'qtrle', str(root / 'overlay.mov'))
    ff('-f', 'lavfi', '-i', 'color=yellow:size=640x480:rate=25', '-t', '1', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(root / 'card.mp4'))
    ff('-f', 'lavfi', '-i', 'color=white:size=240x240:rate=25', '-t', '1', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(root / 'square.mp4'))
    plan = {'video': 'source.mp4', 'maxZoom': 2,
            'zooms': [{'start': 0.6, 'end': 1.2, 'scale': 2.0, 'cx': 0.25, 'cy': 0.5, 'ramp': 0.1}],
            'graphics': [{'file': 'overlay.mov', 'at': 1.8}, {'file': 'card.mp4', 'at': 3.0, 'duration': 0.5}]}
    (root / 'plan.json').write_text(json.dumps(plan))
    digest = hashlib.sha256((root / 'source.mp4').read_bytes()).digest()
    subprocess.run(['python3', str(script), str(root / 'plan.json'), '--out', str(root / 'out.mp4')], check=True, capture_output=True)

    def pixel(t, x, y):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(root / 'out.mp4'), '-vf',
                                       f'crop=4:4:{x}:{y},scale=1:1', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        return tuple(raw)
    def red(p): return p[0] > 180 and p[2] < 80
    def blue(p): return p[2] > 180 and p[0] < 80
    assert blue(pixel(0.2, 280, 120)) and red(pixel(0.2, 20, 120))
    assert red(pixel(0.9, 280, 120)), 'zoom on the left half should fill the frame with red'
    assert blue(pixel(1.5, 280, 120)), 'zoom should ease back out'
    top, below = pixel(2.2, 280, 20), pixel(2.2, 280, 160)
    assert top[1] > 150 and top[0] < 80, 'transparent overlay should draw its green bar'
    assert blue(below), 'transparent overlay should leave the footage visible'
    card = pixel(3.2, 150, 120)
    assert card[0] > 180 and card[1] > 180 and card[2] < 80, 'opaque card should cover the frame'
    assert blue(pixel(3.7, 280, 120)), 'card should end after its duration'
    audio = lambda n: subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(root / n), '-map', '0:a:0', '-f', 'md5', '-'])
    assert audio('source.mp4') == audio('out.mp4')
    assert hashlib.sha256((root / 'source.mp4').read_bytes()).digest() == digest
    assert subprocess.run(['python3', str(script), str(root / 'plan.json'), '--out', str(root / 'out.mp4')], capture_output=True).returncode != 0
    for bad in ({'zooms': [{'start': 1, 'end': 2}, {'start': 1.9, 'end': 3}]},
                {'graphics': [{'file': 'square.mp4', 'at': 0}]},
                {'graphics': [{'file': 'overlay.mov', 'at': 3.5}]},
                {'zooms': [{'start': 1, 'end': 2, 'scale': 2.5}]}):
        (root / 'bad.json').write_text(json.dumps({'video': 'source.mp4', **bad}))
        assert subprocess.run(['python3', str(script), str(root / 'bad.json'), '--out', str(root / 'bad.mp4')], capture_output=True).returncode != 0, bad
print('Zoom framing, graphic placement, audio preservation and validation passed')
