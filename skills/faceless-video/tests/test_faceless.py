#!/usr/bin/env python3
"""Check shot validation, Ken Burns rendering, cut timing, audio length and overwrite protection."""
import importlib.util
import json
import subprocess
import tempfile
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'faceless.py'
spec = importlib.util.spec_from_file_location('faceless', script)
fv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fv)

assert fv.spoken_text('# Title\n\nHello there.\n> note\nBye.') == 'Hello there. Bye.'
assert fv.chunks('A b. C d. E f.', 8) == ['A b.', 'C d.', 'E f.']

with tempfile.TemporaryDirectory() as tmp:
    job = Path(tmp)
    def ff(*args): subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)
    ff('-f', 'lavfi', '-i', 'sine=frequency=300:sample_rate=44100', '-t', '4', '-c:a', 'libmp3lame', str(job / 'voiceover.mp3'))
    (job / 'images').mkdir()
    for i, colour in enumerate(['red', 'blue']):
        ff('-f', 'lavfi', '-i', f'color={colour}:size=400x300', '-frames:v', '1', str(job / 'images' / f'{i:02d}.png'))
    words = [{'text': t, 'start': s, 'end': s + 0.3} for t, s in [('Rome', 0.0), ('burned', 0.6), ('Fire', 2.0), ('spread', 2.6)]]
    (job / 'words.json').write_text(json.dumps({'words': words}))
    (job / 'settings.json').write_text(json.dumps({'aspect': '9:16', 'cut_speed': 'fast'}))
    (job / 'shots.json').write_text(json.dumps({'shots': [{'start': 0.0, 'anchor': 'Rome', 'prompt': 'Rome'},
                                                          {'start': 2.0, 'anchor': 'Fire', 'prompt': 'Fire'}]}))
    ok = subprocess.run(['python3', str(script), 'check', str(job)], capture_output=True, text=True)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    subprocess.run(['python3', str(script), 'render', str(job), '--out', 'out.mp4'], check=True, capture_output=True)
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration',
                                               '-of', 'json', str(job / 'out.mp4')]))
    video = next(s for s in info['streams'] if s['codec_type'] == 'video')
    assert (video['width'], video['height']) == (1080, 1920)
    assert any(s['codec_type'] == 'audio' for s in info['streams'])
    assert abs(float(info['format']['duration']) - 4.0) < 0.15
    def pixel(t):
        return subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', str(job / 'out.mp4'), '-vf', 'scale=1:1',
                                        '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    assert pixel(1.0)[0] > 200 and pixel(3.0)[2] > 200
    assert subprocess.run(['python3', str(script), 'render', str(job), '--out', 'out.mp4'], capture_output=True).returncode != 0
    (job / 'shots.json').write_text(json.dumps({'shots': [{'start': 0.0, 'prompt': 'Rome'}, {'start': 1.1, 'prompt': 'x'}]}))
    bad = subprocess.run(['python3', str(script), 'check', str(job)], capture_output=True, text=True)
    assert bad.returncode != 0 and 'not a word start' in bad.stdout
    (job / 'shots.json').write_text(json.dumps({'shots': [{'start': 0.0, 'prompt': 'Rome'}]}))
    assert 'longer than' in subprocess.run(['python3', str(script), 'check', str(job)], capture_output=True, text=True).stdout
print('Shot validation, Ken Burns render, cut timing and overwrite protection passed')
