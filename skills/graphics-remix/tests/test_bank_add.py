#!/usr/bin/env python3
"""Check that bank-add registers an extracted template in a Video Manifest without touching creator templates."""
import json
import subprocess
import tempfile
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'scripts' / 'tpl.py'
HFT = '''<!doctype html>
<html lang="en" data-composition-variables='[{"id":"headline","type":"string","label":"Headline","default":"Quit"}]'>
  <head>
    <meta charset="UTF-8" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      #__COMP__-root { position: absolute; inset: 0; }
      #__COMP__-root #__COMP__-chip { position: absolute; left: 100px; top: 200px; opacity: 0; }
    </style>
  </head>
  <body>
    <div id="__COMP__-root" data-composition-id="__COMP__" data-start="0" data-duration="3" data-width="1920" data-height="1080">
      <div id="__COMP__-chip" data-var-text="headline">Quit</div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      tl.fromTo("#__COMP__-chip", { opacity: 0 }, { opacity: 1, duration: 0.2 }, 0);
      window.__timelines["__COMP__"] = tl;
    </script>
  </body>
</html>
'''
CARD = {'kind': 'callout', 'mediaMode': 'overlay', 'duration': 3, 'useWhen': ['callout'],
        'describe': 'a one-word chip that names a tool', 'limits': 'one or two words', 'speaker': 'none'}


def tpl(*args):
    return subprocess.run(['python3', str(script), *args], capture_output=True, text=True)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    t = root / 'run' / 'templates' / 'chip'
    (t / 'fonts').mkdir(parents=True)
    (t / 'template.hft').write_text(HFT)
    (t / 'template.json').write_text(json.dumps(CARD))
    (t / 'fonts' / 'X.ttf').write_bytes(b'font')
    d = root / 'manifest'
    (d / 'templates').mkdir(parents=True)
    starter = {'id': 'lower-third', 'name': 'Lower third', 'origin': 'starter', 'path': 'templates/lower-third/index.html'}
    (d / 'manifest.json').write_text(json.dumps({'name': 'x', 'templates': [starter], '_locked': []}))

    r = tpl('bank-add', str(t), str(d), '--meta', json.dumps({'id': 'chip-abc', 'name': 'Chip', 'source': 'https://youtu.be/abc'}))
    assert r.returncode == 0, r.stderr
    m = json.loads((d / 'manifest.json').read_text())
    entry = m['templates'][-1]
    assert m['templates'][0] == starter
    assert entry == {'id': 'chip-abc', 'name': 'Chip', 'category': 'callout', 'path': 'templates/chip-abc/index.html',
                     'variables': {'headline': 'Quit'}, 'durationSec': 3, 'use': CARD['describe'], 'layouts': ['full'],
                     'build': 'hyperframes', 'origin': 'extracted', 'source': 'https://youtu.be/abc'}, entry
    html = (d / 'templates' / 'chip-abc' / 'index.html').read_text()
    assert '__COMP__' not in html and 'window.__hyperframes' in html and 'hf-autoplay' in html
    assert (d / 'templates' / 'chip-abc' / 'fonts' / 'X.ttf').exists()

    assert tpl('bank-add', str(t), str(d), '--meta', json.dumps({'id': 'chip-abc', 'name': 'Chip 2'})).returncode == 0
    m = json.loads((d / 'manifest.json').read_text())
    assert [x['id'] for x in m['templates']] == ['lower-third', 'chip-abc'] and m['templates'][1]['name'] == 'Chip 2'

    r = tpl('bank-add', str(t), str(d), '--meta', json.dumps({'id': 'lower-third', 'name': 'Clash'}))
    assert r.returncode != 0 and 'starter' in r.stderr
    assert tpl('bank-add', str(t), str(d), '--meta', json.dumps({'id': 'Bad Id', 'name': 'x'})).returncode != 0
    assert tpl('bank-add', str(t), str(root / 'missing'), '--meta', json.dumps({'id': 'a', 'name': 'b'})).returncode != 0
print('bank-add registration, replacement and creator-template protection passed')
