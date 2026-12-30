"""Layering check with a ready-made matte, so it needs ffmpeg but not PyTorch: python3 test_matte.py"""
import subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "matte.py"


def ff(*args):
    return subprocess.run(["ffmpeg", "-v", "error", *map(str, args)], check=True, capture_output=True).stdout


def pixel(video, t, x, y):
    return tuple(ff("-ss", t, "-i", video, "-frames:v", 1, "-vf", f"crop=2:2:{x}:{y},scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"))


def check(rotate):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        w, h = (180, 320) if rotate else (320, 180)
        ff("-f", "lavfi", "-i", "color=blue:s=320x180:r=25:d=2", "-pix_fmt", "yuv420p", d / "flat.mp4")
        clip = d / "flat.mp4"
        if rotate:
            clip = d / "phone.mp4"
            ff("-display_rotation", 90, "-i", d / "flat.mp4", "-c", "copy", clip)
        (d / "m").mkdir()
        ff("-f", "lavfi", "-i", f"color=black:s={w}x{h}:r=25:d=2,drawbox=0:0:{w // 2}:{h}:white:fill", "-pix_fmt", "yuv420p", d / "m/alpha.mp4")
        ff("-f", "lavfi", "-i", f"color=red:s={w}x{h}", "-frames:v", 1, d / "title.png")
        subprocess.run([sys.executable, SCRIPT, clip, "--out-dir", d / "m", "--behind", d / "title.png", "--composite", d / "out.mp4"],
                       check=True, capture_output=True)
        for t in (0.1, 1.6):
            person, behind = pixel(d / "out.mp4", t, w // 4, h // 2), pixel(d / "out.mp4", t, w * 3 // 4, h // 2)
            assert person[2] > 200 and person[0] < 60, (rotate, t, "person should be on top", person)
            assert behind[0] > 200 and behind[2] < 60, (rotate, t, "title should stay up behind", behind)


check(False)
check(True)
print("ok")
