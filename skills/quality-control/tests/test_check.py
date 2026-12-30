"""Build one good video and one with known faults, and check that only the faults are reported: python3 test_check.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "check.py"


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", *map(str, args)], check=True)


def check(*args, ok=True):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)
    assert (r.returncode == 0) == ok, r.stderr + r.stdout
    if not ok:
        return r.stderr
    found = json.loads((Path(args[args.index("--out") + 1]) / "report.json").read_text())["findings"]
    return {(f["check"], f["level"]): f for f in found}


def words(text, start=0.2, step=0.3):
    out = []
    for i, w in enumerate(text.split()):
        out.append({"word": w.strip(".").lower(), "punctuated_word": w, "start": round(start + i * step, 2), "end": round(start + i * step + 0.25, 2)})
    return out


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    tone = "sine=f=300:r=48000,tremolo=f=4:d=0.4,pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-2,aresample=48000"
    enc = ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", "12"]
    ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30", "-f", "lavfi", "-i", tone, *enc, d / "good.mp4")
    good = words("This is the first line of the video. Here is another thought about something else. Then we finish on time.")
    (d / "good.json").write_text(json.dumps({"results": {"channels": [{"alternatives": [{"words": good}]}]}}))
    (d / "profile.json").write_text(json.dumps({"aspect": "16:9", "audio": {"dialogue": {"lufs": -14, "truePeak": -1}}, "pacing": {"maxStaticSec": 3}}))
    r = check(d / "good.mp4", "--out", d / "g", "--manifest", d / "profile.json", "--transcript", d / "good.json")
    assert not [k for k in r if k[1] != "pass"], r
    assert (d / "g" / "sheet-01.jpg").exists() and (d / "g" / "transcript.txt").exists()

    # black at 3-4 s, frozen from 5 s, a 2-frame flash at 2 s, quiet left-only sound with a silent stretch
    ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30", "-f", "lavfi", "-i", "sine=f=300:r=48000", "-filter_complex",
       "[0:v]drawbox=c=white:t=fill:enable='between(n,60,61)',drawbox=c=black:t=fill:enable='between(t,3,4)',trim=0:5,tpad=stop_mode=clone:stop_duration=7[v];"
       "[1:a]volume=0.2,volume=0:enable='between(t,8,10)',pan=stereo|c0=c0|c1=0*c0[a]", "-map", "[v]", "-map", "[a]", *enc, d / "bad.mp4")
    bad = words("So today I want to show you this. So today I want to show you that. um and then and then I think I think the end is")
    bad[-1].update(start=11.7, end=11.99)
    bad.insert(-1, {"text": "the real real", "start": 9.0, "end": 9.2})
    (d / "bad.json").write_text(json.dumps({"words": [dict(text=w.get("punctuated_word") or w["text"], start=w["start"], end=w["end"]) for w in bad]}))
    r = check(d / "bad.mp4", "--out", d / "b", "--aspect", "9:16", "--transcript", d / "bad.json")
    for want in [("Shape", "fix"), ("Resolution", "look"), ("Black screen", "fix"), ("Still picture", "look"), ("Flash frame", "look"), ("Loudness", "fix"),
                 ("Silence", "look"), ("One-sided sound", "fix"), ("Ending", "fix"), ("Pause", "look"), ("Filler word", "look"), ("Possible leftover take", "look")]:
        assert want in r, (want, list(r))
    assert abs(r["Black screen", "fix"]["at"] - 3) < 0.1 and abs(r["Flash frame", "look"]["at"] - 2) < 0.1 and abs(r["Silence", "look"]["at"] - 8) < 0.2
    assert "left" not in r["One-sided sound", "fix"]["note"]
    assert list((d / "b").glob("spot-*.jpg"))

    ff("-i", d / "good.mp4", "-an", "-c", "copy", "-t", "2", d / "mute.mp4")
    assert ("Sound", "fix") in check(d / "mute.mp4", "--out", d / "m")
    assert "already exists" in check(d / "good.mp4", "--out", d / "g", ok=False)
    (d / "text.mp4").write_text("not a video")
    assert "can't be opened" in check(d / "text.mp4", "--out", d / "t", ok=False)
    assert "isn't a transcript of this file" in check(d / "mute.mp4", "--out", d / "m2", "--transcript", d / "good.json", ok=False)
print("A clean video passes, and every planted fault is found")
