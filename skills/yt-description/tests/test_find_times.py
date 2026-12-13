#!/usr/bin/env python3
"""Check chapter phrase matching against Deepgram and plain word transcripts."""
import json
import subprocess
import tempfile
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'find_times.py'
text = ("all right guys so today I'm building an agent that edits my videos . "
        "first the software stack you're going to need is free . "
        "now let's do the live demo of the whole thing . "
        "so that's it final thoughts before you go")
words = [{'word': w.strip('.').lower(), 'punctuated_word': w, 'start': 2.0 * i + 0.4, 'end': 2.0 * i + 1.0}
         for i, w in enumerate(t for t in text.split() if t != '.')]
deepgram = {'results': {'channels': [{'alternatives': [{'words': words}]}]}}
plain = {'words': [{'text': w['punctuated_word'], 'start': w['start'], 'end': w['end']} for w in words]}

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / 'dg.json').write_text(json.dumps(deepgram))
    (root / 'plain.json').write_text(json.dumps(plain))
    (root / 'phrases.txt').write_text("# chapters\nall right guys so today I'm building\n\nthe software stack youre going to need\nlets do the live demo\nfinal thoughts before you go\n")
    for name in ('dg.json', 'plain.json'):
        out = subprocess.run(['python3', str(script), '--transcript', str(root / name), '--phrases', str(root / 'phrases.txt')],
                             capture_output=True, text=True, check=True).stdout.splitlines()
        rows = [l.split(' | ') for l in out if ' | ' in l]
        assert [r[0].strip() for r in rows] == ['0:00', '0:28', '0:48', '1:12'], out
        assert all(float(r[1]) >= 0.9 for r in rows), out
        assert 'LOW' not in '\n'.join(out)
    out = subprocess.run(['python3', str(script), '--transcript', str(root / 'dg.json'), 'a sentence that was cut from the video entirely'],
                         capture_output=True, text=True, check=True).stdout
    assert 'LOW' in out and 'not usable' in out
    assert subprocess.run(['python3', str(script), '--transcript', str(root / 'dg.json')], capture_output=True).returncode != 0
print('Chapter matching on Deepgram and plain transcripts passed')
