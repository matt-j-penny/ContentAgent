#!/usr/bin/env python3
"""Check caption grouping, SRT output, burned-in timing and overwrite protection."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'captions.py'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=blue:size=360x640:rate=25', '-f', 'lavfi',
                    '-i', 'sine=frequency=440:sample_rate=44100', '-t', '3', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-shortest', str(root / 'source.mp4')], check=True)
    words = [{'text': t, 'start': s, 'end': s + 0.3} for t, s in
             [('Hello', 0.5), ('there', 0.8), ('friend.', 1.1), ('ai', 2.0), ('rocks', 2.3)]]
    (root / 'words.json').write_text(json.dumps({'words': words}))
    (root / 'fix.json').write_text(json.dumps({'auto': {'ai': 'AI'}, 'flag': ['rocks']}))
    (root / 'style.json').write_text(json.dumps({'yPct': 50, 'color': '#FFFFFF', 'highlight': '#FF0000', 'sizePctOfHeight': 8}))
    digest = hashlib.sha256((root / 'source.mp4').read_bytes()).digest()
    run = subprocess.run(['python3', str(script), str(root / 'words.json'), '--video', str(root / 'source.mp4'),
                          '--out', str(root / 'out.mp4'), '--srt', str(root / 'out.srt'), '--style', str(root / 'style.json'),
                          '--corrections', str(root / 'fix.json')], check=True, capture_output=True, text=True)
    assert 'rocks' in run.stdout
    srt = (root / 'out.srt').read_text()
    assert srt.count('-->') == 2 and 'Hello there friend.' in srt and 'AI rocks' in srt
    assert '00:00:00,500 --> 00:00:01,800' in srt

    def band(t):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(root / 'out.mp4'), '-vf',
                                       'crop=360:80:0:280', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        px = [raw[i:i + 3] for i in range(0, len(raw), 3)]
        return sum(p[0] > 200 and p[1] < 80 for p in px), sum(p[0] > 200 and p[1] > 200 for p in px)
    red, white = band(0.2)
    assert red == 0 and white == 0
    red, white = band(0.6)
    assert red > 20 and white > 20
    red, white = band(1.95)
    assert red == 0 and white == 0
    audio = lambda name: subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(root / name), '-map', '0:a:0', '-f', 'md5', '-'])
    assert audio('source.mp4') == audio('out.mp4')
    assert hashlib.sha256((root / 'source.mp4').read_bytes()).digest() == digest
    again = subprocess.run(['python3', str(script), str(root / 'words.json'), '--srt', str(root / 'out.srt')], capture_output=True)
    assert again.returncode != 0
    (root / 'line.json').write_text(json.dumps({'mode': 'line'}))
    subprocess.run(['python3', str(script), str(root / 'words.json'), '--video', str(root / 'source.mp4'),
                    '--out', str(root / 'line.mp4'), '--style', str(root / 'line.json')], check=True, capture_output=True)
    subprocess.run(['python3', str(script), str(root / 'words.json'), '--video', str(root / 'source.mp4'),
                    '--overlay-out', str(root / 'captions.mov'), '--style', str(root / 'style.json')], check=True, capture_output=True)
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,pix_fmt,width,height,r_frame_rate:format=duration',
                                               '-of', 'json', str(root / 'captions.mov')]))
    st = info['streams'][0]
    assert (st['codec_name'], st['pix_fmt'], st['width'], st['height'], st['r_frame_rate']) == ('qtrle', 'argb', 360, 640, '25/1'), st
    assert abs(float(info['format']['duration']) - 3.0) < 0.1
    def alpha(t, y):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(root / 'captions.mov'), '-vf',
                                       f'crop=360:80:0:{y}', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'])
        return sum(raw[i + 3] > 200 for i in range(0, len(raw), 4))
    assert alpha(0.6, 280) > 40 and alpha(0.2, 280) == 0 and alpha(0.6, 0) == 0
print('Caption grouping, SRT, burn-in timing, transparent overlay, audio preservation and overwrite protection passed')
