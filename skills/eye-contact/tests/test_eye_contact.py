# /// script
# requires-python = ">=3.10"
# dependencies = ["mediapipe==1.5.0", "numpy", "opencv-contrib-python"]
# ///
"""Correct a drawn face whose eyes look away by a known amount: uv run test_eye_contact.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

import cv2
import numpy as np

SCRIPT = Path(__file__).parents[1] / "scripts" / "eye_contact.py"
W, H, FPS = 960, 720, 25
EYES = [(400, 318), (560, 318)]


def face(look, blink=False):
    img = np.full((H * 2, W * 2, 3), (150, 140, 128), np.uint8)
    at = lambda *p: tuple(int(round(v * 2 * 16)) for v in p)
    oval = lambda c, r, col, a0=0, a1=360, t=-1: cv2.ellipse(img, at(*c), at(*r), 0, a0, a1, col, t, cv2.LINE_AA, 4)
    skin, shade = (150, 178, 222), (118, 146, 196)
    cv2.rectangle(img, (820, 1000), (1100, 1440), shade, -1)
    oval((480, 330), (178, 235), (38, 48, 66))
    oval((480, 365), (155, 215), skin)
    for ex, ey in EYES:
        s = 1 if ex > 480 else -1
        cv2.ellipse(img, at(ex + 3 * s, ey - 36), at(44, 12), 0, 190, 350, (40, 50, 70), 14, cv2.LINE_AA, 4)
        opening = np.zeros(img.shape[:2], np.uint8)
        t = np.linspace(-1, 1, 40)
        lid = 15 * (1 - t ** 2)
        outline = np.concatenate([np.stack([ex + 37 * t, ey - lid], 1), np.stack([ex + 37 * t[::-1], ey + 0.8 * lid], 1)])
        poly = [np.round(outline * 32).astype(np.int32)]
        if blink:
            cv2.ellipse(img, at(ex, ey), at(37, 8), 0, 0, 180, (60, 70, 100), 5, cv2.LINE_AA, 4)
            continue
        cv2.fillPoly(opening, poly, 255, cv2.LINE_AA, 4)
        eye = np.full_like(img, (232, 234, 236))
        c = (ex + look[0], ey - 1 + look[1])
        for r, col in ((14, (52, 74, 98)), (12.5, (78, 112, 146)), (6, (16, 16, 18))):
            cv2.circle(eye, at(*c), int(r * 32), col, -1, cv2.LINE_AA, 4)
        m = opening[..., None] / 255
        img[:] = (img * (1 - m) + eye * m).astype(np.uint8)
        cv2.polylines(img, poly, True, (62, 76, 110), 5, cv2.LINE_AA, 4)
    cv2.polylines(img, [np.array([[950, 660], [936, 820], [915, 868], [960, 886], [1005, 868], [984, 820], [970, 660]])], False, shade, 7, cv2.LINE_AA)
    oval((480, 497), (52, 13), (92, 92, 176))
    cv2.line(img, (860, 994), (1060, 994), (62, 62, 120), 5, cv2.LINE_AA)
    noise = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 6, img.shape[:2]).astype(np.float32), (0, 0), 1.2)
    return cv2.resize(np.clip(img + noise[..., None], 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA)


def write(path, shots, extra=()):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "sine=440", "-shortest", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", *extra, str(path)],
                         stdin=subprocess.PIPE)
    for look, blink, n in shots:
        buf = face(look, blink).tobytes()
        for _ in range(n):
            p.stdin.write(buf)
    p.stdin.close()
    assert p.wait() == 0


def grab(path, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(int)


def pupils(img):
    """Centre of the dark pupil, read from the pixels rather than from the detector."""
    out = []
    for ex, ey in EYES:
        box = img[ey - 9:ey + 9, ex - 28:ex + 28].sum(2)
        ys, xs = np.nonzero(box < 130)
        out.append((xs.mean() - 28, ys.mean() - 8))
    return np.mean(out, 0)


def info(path):
    s = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                                            "stream=codec_type,codec_name,nb_read_frames,width,height,pix_fmt", "-of", "json", str(path)]))["streams"]
    return s


def tool(*args, ok=True):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)
    assert (r.returncode == 0) == ok, r.stderr[-1500:]
    return json.loads(r.stdout) if ok else r.stderr


if __name__ == "__main__":
    keep = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    with tempfile.TemporaryDirectory() as d:
        d = keep or Path(d)
        clip, out = d / "clip.mp4", d / "out.mp4"
        # 0-1 s into the lens, 1-3 s down and to the side with a blink, 3-4 s into the lens again
        write(clip, [((0, 0), False, 25), ((8, 4), False, 20), ((8, 4), True, 5), ((8, 4), False, 25), ((0, 0), False, 25)])
        r = tool(clip, "--out", out, "--reference", "0-1", "--ranges", "1-3", "--strength", 1, "--compare", d / "stills")
        a, b = pupils(grab(clip, 35)), pupils(grab(out, 35))
        truth = pupils(grab(clip, 10))
        print("into the lens", truth.round(1), "| before", a.round(1), "| after", b.round(1), "|", r["ranges"])
        assert np.hypot(*(a - truth)) > 6 and np.hypot(*(b - truth)) < 1.8
        assert np.abs(grab(clip, 10) - grab(out, 10)).max() < 25, "a frame outside the range changed"
        away = np.abs(grab(clip, 35) - grab(out, 35))
        away[270:360, 340:620] = 0
        assert away.max() < 25, "something other than the eyes changed"
        shut = np.abs(grab(clip, 47) - grab(out, 47))[270:360, 340:620]
        assert shut.mean() < 3, "closed eyes were changed"
        i, o = info(clip), info(out)
        assert [s["nb_read_frames"] for s in i] == [s["nb_read_frames"] for s in o] and o[1]["codec_name"] == "aac"
        assert "already exists" in tool(clip, "--out", out, ok=False)
        assert "overlap" in tool(clip, "--ranges", "0-2,1-3", ok=False)

        phone, up = d / "phone.mp4", d / "up.mp4"
        write(d / "ten.mp4", [((8, 4), False, 20)], ["-vf", "transpose=2,format=yuv420p10le", "-pix_fmt", "yuv420p10le", "-c:v", "libx265", "-x265-params", "log-level=error", "-tag:v", "hvc1"])
        subprocess.run(["ffmpeg", "-v", "error", "-display_rotation", "-90", "-i", str(d / "ten.mp4"), "-c", "copy", str(phone)], check=True)
        assert "--reference" in tool(phone, "--out", up, ok=False)
        tool(phone, "--out", up, "--no-reference")
        v = info(up)[0]
        assert (v["width"], v["height"], v["pix_fmt"], v["nb_read_frames"]) == (W, H, "yuv420p10le", "20"), v
        assert np.hypot(*(pupils(grab(up, 10)) - truth)) < 5
        write(d / "blank.mp4", [((0, 0), True, 1)], ["-vf", "drawbox=0:0:iw:ih:gray:fill"])
        assert tool(d / "blank.mp4")["ranges"][0]["no_face"] == 1
    print("Known gaze correction, untouched frames and background, blinks, sync, 10-bit phone footage and refusals passed")
