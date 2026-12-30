#!/usr/bin/env python3
"""Check the bundled Resolve templates parse and that minting a new frame rate rewrites only the rate fields."""
import importlib.util
import re
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
script = root / 'scripts' / 'mint-template.py'
spec = importlib.util.spec_from_file_location('mint', script)
mint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mint)


def rate_fields(drp):
    xml = zipfile.ZipFile(drp).read('project.xml').decode('utf-8')
    cfg = bytes.fromhex(re.search(r'<CommonConfig>.*?<FieldsBlob>([0-9a-fA-F]+)</FieldsBlob>', xml, re.S).group(1))
    lenpos = 12 + struct.unpack('>I', cfg[8:12])[0] + 5
    ba = cfg[lenpos + 4:lenpos + 4 + struct.unpack('>I', cfg[lenpos:lenpos + 4])[0]]
    pb = mint.zstd.decompress(ba[9:9 + struct.unpack('>I', ba[4:8])[0] - 1])
    fields = {f: pb[s:e] for s, e, f, _ in mint.parse_fields(pb)}
    rest = b''.join(pb[s:e] for s, e, f, _ in mint.parse_fields(pb) if f not in (15, 248))
    return fields, rest


base, base_rest = rate_fields(root / 'assets' / 'templates' / '1080p30.drp')
assert base[248][-4:] == struct.pack('<f', 30.0)
f2997, _ = rate_fields(root / 'assets' / 'templates' / '1080p2997.drp')
assert abs(struct.unpack('<f', f2997[248][-4:])[0] - 29.97) < 1e-3

with tempfile.TemporaryDirectory() as tmp:
    for fps, enum in ((25.0, 50), (60.0, 120)):
        out = Path(tmp) / f'{int(fps)}.drp'
        subprocess.run(['python3', str(script), str(root / 'assets' / 'templates' / '1080p30.drp'), str(fps), str(out)],
                       check=True, capture_output=True)
        got, rest = rate_fields(out)
        assert got[15] == mint.encode_varint(15 << 3) + mint.encode_varint(enum)
        assert got[248][-4:] == struct.pack('<f', fps)
        assert rest == base_rest, 'other project settings changed'
    out = Path(tmp) / '24.drp'
    subprocess.run(['python3', str(script), str(root / 'assets' / 'templates' / '1080p30.drp'), '24', str(out)], check=True, capture_output=True)
    got, rest = rate_fields(out)
    assert 15 not in got and 248 not in got and rest == base_rest
print('Bundled templates and frame-rate minting passed')
