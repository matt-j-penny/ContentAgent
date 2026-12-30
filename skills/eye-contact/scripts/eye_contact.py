#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["mediapipe==1.5.0", "numpy", "opencv-contrib-python"]
# ///
"""Move a speaker's irises so they look into the lens. Runs locally: MediaPipe finds the eyes, a small warp moves them."""
import argparse, hashlib, json, os, subprocess, sys, urllib.request
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
MODEL_SHA = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
MODEL = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "contentagent" / "face_landmarker.task"

# Landmark numbers: (left corner, right corner) as seen in the frame, iris centre, iris edge, eyelid outline.
EYES = [
    dict(a=33, b=133, iris=468, edge=[469, 470, 471, 472],
         lid=[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], top=159, bottom=145),
    dict(a=362, b=263, iris=473, edge=[474, 475, 476, 477],
         lid=[362, 398, 384, 385, 386, 387, 388, 466, 263, 249, 390, 373, 374, 380, 381, 382], top=386, bottom=374),
]
# Eye corners in MediaPipe's canonical face (cm, y up, z towards the camera).
CORNERS = [(np.array([-4.446, 2.664, 3.173]), np.array([-1.856, 2.585, 3.758])),
           (np.array([1.856, 2.585, 3.758]), np.array([4.446, 2.664, 3.173]))]
DEFAULT_CENTRE = np.array([0.0, 0.2, -0.15])  # eyeball centre from the corners' midpoint, mirrored for the other eye
EYEBALL = 1.2  # cm


def run(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, check=True).stdout


def probe(path):
    s = json.loads(run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height,r_frame_rate,avg_frame_rate,pix_fmt,color_space,color_transfer,color_primaries,color_range"
                       ":stream_side_data=rotation:format=duration", "-of", "json", path))
    v = s["streams"][0]
    turn = next((d["rotation"] for d in v.get("side_data_list", []) if "rotation" in d), 0)
    w, h = (v["height"], v["width"]) if abs(int(turn)) % 180 == 90 else (v["width"], v["height"])
    if w % 2 or h % 2:
        sys.exit("the video's width and height must be even numbers")
    rate = v["r_frame_rate"] if Fraction(v["r_frame_rate"]) <= 120 else v["avg_frame_rate"]
    tags = {k: v[k] for k in ("color_space", "color_transfer", "color_primaries", "color_range") if v.get(k) not in (None, "unknown")}
    return w, h, rate, "10" in v["pix_fmt"] or "12" in v["pix_fmt"], tags, float(s["format"]["duration"])


def seconds(text):
    total = 0.0
    for part in text.split(":"):
        total = total * 60 + float(part)
    return total


def spans(text):
    out = []
    for item in filter(None, (text or "").split(",")):
        start, _, end = item.partition("-")
        out.append((seconds(start), seconds(end)))
        if not end or out[-1][1] <= out[-1][0]:
            sys.exit(f"bad time range: {item} (use start-end, for example 0:05-0:32)")
    return out


def frames(path, w, h, rate, deep, start, count):
    """Yield (Y, U, V) planes straight from the decoder, so untouched pixels never change colour."""
    fmt, kind, width = ("yuv420p10le", np.uint16, 2) if deep else ("yuv420p", np.uint8, 1)
    size = w * h * 3 // 2 * width
    cut = [] if count is None else ["-frames:v", count]
    p = subprocess.Popen([str(a) for a in ["ffmpeg", "-v", "error", "-i", path, "-an", "-sn", "-vf",
                          f"fps={rate},trim=start_frame={start},setpts=PTS-STARTPTS", *cut, "-f", "rawvideo", "-pix_fmt", fmt, "-"]],
                         stdout=subprocess.PIPE)
    try:
        while len(buf := p.stdout.read(size)) == size:
            flat = np.frombuffer(buf, kind)
            y, u, v = np.split(flat, [w * h, w * h * 5 // 4])
            yield y.reshape(h, w), u.reshape(h // 2, w // 2), v.reshape(h // 2, w // 2)
    finally:
        p.stdout.close()
        if p.poll() is None:
            p.terminate()
        p.wait()


def rgb(planes, deep):
    y, u, v = [(p >> 2).astype(np.uint8) if deep else p for p in planes]
    h, w = y.shape
    return cv2.cvtColor(np.concatenate([y.ravel(), u.ravel(), v.ravel()]).reshape(h * 3 // 2, w), cv2.COLOR_YUV2RGB_I420)


def model():
    if not MODEL.exists():
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        data = urllib.request.urlopen(MODEL_URL, timeout=60).read()
        if hashlib.sha256(data).hexdigest() != MODEL_SHA:
            sys.exit("the face model download doesn't match the expected file; nothing was saved")
        MODEL.write_bytes(data)
    return str(MODEL)


def detector():
    import mediapipe as mp
    vision = mp.tasks.vision
    return mp, vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=model()), running_mode=vision.RunningMode.VIDEO,
        num_faces=1, output_facial_transformation_matrixes=True))


RING = np.linspace(0, 2 * np.pi, 48, endpoint=False)
SCALE = 80  # each eye is resized to this many pixels wide before its iris is measured


def find_iris(luma, pts, e):
    """MediaPipe under-reports eyes that look down, so find the iris by the light-to-dark edge around it."""
    a, b, guess = pts[e["a"]], pts[e["b"]], pts[e["iris"]]
    k = SCALE / np.linalg.norm(b - a)
    mid, side = (a + b) / 2, int(SCALE * 1.5)
    m = np.float32([[k, 0, side / 2 - mid[0] * k], [0, k, side / 2 - mid[1] * k]])
    patch = cv2.GaussianBlur(cv2.warpAffine(luma, m, (side, side), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR,
                                            borderMode=cv2.BORDER_REPLICATE), (0, 0), 1.0).astype(np.float32)
    to = lambda q: (q - mid) * k + side / 2
    lids = np.zeros((side, side), np.uint8)
    cv2.fillPoly(lids, [np.round(to(pts[e["lid"]])).astype(np.int32)], 1)
    lids = cv2.erode(lids, np.ones((3, 3), np.uint8)).astype(np.float32)
    r0, g = np.linalg.norm(pts[e["edge"]] - guess, axis=1).mean() * k, to(guess)
    off = np.arange(-r0 * 0.7, r0 * 0.71, 1.0)
    r, cy, cx = np.meshgrid(r0 * np.array([0.82, 0.88, 0.94, 1.0, 1.06]), g[1] + off, g[0] + off, indexing="ij")
    def ring(img, f):
        x = cx[..., None] + f * r[..., None] * np.cos(RING)
        y = cy[..., None] + f * r[..., None] * np.sin(RING)
        flat_x, flat_y = (v.reshape(-1, len(RING)).astype(np.float32) for v in (x, y))
        return cv2.remap(img, flat_x, flat_y, cv2.INTER_LINEAR).reshape(x.shape)
    seen = ring(lids, 1.14) * ring(lids, 0.86)
    step = np.clip(ring(patch, 1.14) - ring(patch, 0.86), -30, 60) * seen
    share = seen.mean(-1)
    score = step.sum(-1) / np.maximum(seen.sum(-1), 1e-6) * np.minimum(share / 0.35, 1)
    score -= 4 * ((cx - g[0]) ** 2 + (cy - g[1]) ** 2) / r0 ** 2
    best = score.max()
    if best < 6:
        return guess, r0 / k
    w = np.clip(score - (best - max(best * 0.06, 0.8)), 0, None)
    w /= w.sum()
    centre = np.array([(w * cx).sum(), (w * cy).sum()])
    return (centre - side / 2) / k + mid, (w * r).sum() / k


def find_eyes(mp, finder, planes, deep, ms):
    img = rgb(planes, deep)
    h, w = img.shape[:2]
    found = finder.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=img), ms)
    if not found.face_landmarks:
        return None
    pts = np.array([(p.x * w, p.y * h) for p in found.face_landmarks[0]])
    pose = np.array(found.facial_transformation_matrixes[0])
    rot = pose[:3, :3] / np.cbrt(np.linalg.det(pose[:3, :3]))
    # Turn the head pose so the line from the face to the lens is the z axis.
    z = -pose[:3, 3] / np.linalg.norm(pose[:3, 3])
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x)
    luma = (planes[0] >> 2).astype(np.uint8) if deep else planes[0]
    return pts, np.stack([x, np.cross(z, x), z]) @ rot, [find_iris(luma, pts, e) for e in EYES]


def flat(p):
    """Image point to a complex number with y up."""
    return complex(p[0], -p[1])


def measure(face, eye):
    """Iris position along the eye: 0 is the left corner, 1 the right corner. Independent of size and tilt."""
    pts, e = face[0], EYES[eye]
    a, b = flat(pts[e["a"]]), flat(pts[e["b"]])
    return (flat(face[2][eye][0]) - a) / (b - a)


def aim(face, eye, centre):
    """Where the iris sits when this eye looks into the lens: in line with the eyeball's centre."""
    a, b = CORNERS[eye]
    seen = lambda v: complex(*(face[1] @ v)[:2])
    return seen((a + b) / 2 + centre * [1 if eye else -1, 1, 1] - a) / seen(b - a)


def openness(face, eye):
    pts, e = face[0], EYES[eye]
    return np.linalg.norm(pts[e["top"]] - pts[e["bottom"]]) / np.linalg.norm(pts[e["a"]] - pts[e["b"]])


def calibrate(faces):
    """Fit each eyeball's centre from frames where the speaker does look into the lens."""
    out = []
    for eye in (0, 1):
        a, b = CORNERS[eye]
        good = np.median([openness(f, eye) for f in faces]) * 0.8
        rows, want = [], []
        for f in (f for f in faces if openness(f, eye) > good):
            place = measure(f, eye) * complex(*(f[1] @ (b - a))[:2]) - complex(*(f[1] @ ((b - a) / 2))[:2])
            rows += [f[1][0], f[1][1]]
            want += [place.real, place.imag]
        sign = np.array([1 if eye else -1, 1, 1])
        rows, want = np.array(rows) * sign, np.array(want)
        keep = np.eye(3) * np.sqrt(len(rows) * np.array([1e-4, 1e-4, 0.05]))  # depth is only known if the head turns
        out.append(np.linalg.lstsq(np.vstack([rows, keep]), np.concatenate([want, keep @ DEFAULT_CENTRE]), rcond=None)[0])
    return out


def smooth(values, sigma):
    """Gaussian smoothing over time that skips missing frames."""
    values = np.asarray(values)
    ok = ~np.isnan(values.real)
    r = int(sigma * 3 + 1)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    total = np.convolve(np.where(ok, values, 0), k, "same") if len(values) >= len(k) else \
        np.convolve(np.pad(np.where(ok, values, 0), r), k, "valid")
    weight = np.convolve(ok.astype(float), k, "same") if len(values) >= len(k) else np.convolve(np.pad(ok.astype(float), r), k, "valid")
    return np.where(ok, total / np.maximum(weight, 1e-9), np.nan)


def ramp(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def uncover(part, open_eye, dist, radius):
    """The eye as if there were no eyelids: hidden iris filled from its own rings, hidden white from the white around it."""
    part = part.astype(np.float32)
    bins = np.minimum(dist / radius * 12, 13).astype(int)
    iris = open_eye ** 2 * (dist < radius * 1.08)
    total = np.bincount(bins.ravel(), iris.ravel(), 14)
    ring = np.bincount(bins.ravel(), (iris * part).ravel(), 14)
    ring = np.interp(np.arange(14), np.nonzero(total > 0.5)[0], (ring / np.maximum(total, 1e-6))[total > 0.5]) if (total > 0.5).any() else None
    white = open_eye ** 2 * (dist > radius * 1.15)
    blur = lambda m, k: cv2.GaussianBlur(m, (0, 0), radius * k)
    near, far = blur(white, 0.35), blur(white, 1.5)
    if white.sum() < 4:
        return part
    wide = blur(white * part, 1.5) / np.maximum(far, 1e-4)
    fill = (blur(white * part, 0.35) + 0.02 * wide) / (near + 0.02)
    if ring is not None:
        inner = np.interp(dist / radius * 12 - 0.5, np.arange(14), ring).astype(np.float32)
        edge = np.float32(ramp(dist, radius * 0.95, radius * 1.1))
        near = blur(iris, 0.3)
        inner = (blur(iris * (part - inner), 0.3) / (near + 0.05)) + inner  # match the light and shade next to the gap
        fill = inner * (1 - edge) + fill * edge
    return part * open_eye + fill * (1 - open_eye)


def shift_eye(planes, outline, iris, radius, move):
    """Slide the iris by `move` pixels behind the eyelids, stretching the white of the eye around it."""
    y = planes[0]
    pad = int(radius * 1.5 + 4)
    x0, y0 = (int(v) for v in np.maximum(np.floor(outline.min(0)) - pad, 0) // 2 * 2)
    x1, y1 = (int(v) for v in np.minimum(np.ceil(outline.max(0)) + pad, [y.shape[1], y.shape[0]]) // 2 * 2)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return
    gx, gy = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32))
    shape = np.zeros(gx.shape, np.uint8)
    cv2.fillPoly(shape, [np.round((outline - [x0, y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    soft = max(radius * 0.08, 0.6)
    mask = cv2.GaussianBlur(shape.astype(np.float32) / 255, (0, 0), soft)
    inside = cv2.distanceTransform((shape > 127).astype(np.uint8), cv2.DIST_L2, 5)
    open_eye = np.float32(ramp(inside, radius * 0.14, radius * 0.42))
    move = np.float32(move)
    old = np.hypot(gx - np.float32(iris[0]), gy - np.float32(iris[1])).astype(np.float32)
    dist = np.hypot(gx - np.float32(iris[0] + move[0]), gy - np.float32(iris[1] + move[1])).astype(np.float32)
    reach = max(radius * 1.1, float(np.hypot(*move)) * 1.9)
    weight = np.float32(1 - ramp(dist, radius * 1.08, radius * 1.08 + reach))
    slide = weight * float(np.hypot(*move))
    mask *= np.float32(ramp(slide, 0, max(radius * 0.12, 0.8)))  # where nothing moves, keep the original pixels
    upper = gy < np.interp(gx, *(lambda q: (q[:, 0], q[:, 1]))(outline[[0, len(outline) // 2]]))
    gap = cv2.remap(1 - open_eye, gx - x0 - move[0] * weight, gy - y0 - move[1] * weight, cv2.INTER_LINEAR, borderValue=1)
    shade = 1 - gap * np.where(upper, 0.38, 0.12).astype(np.float32) * np.exp(-inside / (radius * 0.3))
    for i, plane in enumerate(planes):
        step = 2 if i else 1
        part = plane[y0 // step:y1 // step, x0 // step:x1 // step]
        sub = (lambda m: cv2.resize(m, part.shape[::-1], interpolation=cv2.INTER_AREA)) if i else (lambda m: m)
        wt, mk = sub(weight), sub(mask)
        whole = uncover(part, sub(open_eye), sub(old) / step, radius / step)
        px, py = np.meshgrid(np.arange(part.shape[1], dtype=np.float32), np.arange(part.shape[0], dtype=np.float32))
        moved = cv2.remap(whole, px - move[0] / step * wt, py - move[1] / step * wt, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        moved = moved if i else moved * shade
        part[:] = np.clip(np.rint(part * (1 - mk) + moved * mk), 0, np.iinfo(part.dtype).max if part.dtype == np.uint8 else 1023).astype(part.dtype)


def plan(faces, centres, rate, strength, limit, fade):
    """Per frame and eye: iris centre, radius and the pixels to move it, faded for blinks, glances away and range edges."""
    n = len(faces)
    fps = float(Fraction(rate))
    edge = np.minimum(np.arange(n) + 1, n - np.arange(n)) / max(fade * fps, 1)
    moves, angles = [[None, None] for _ in range(n)], []
    width = [np.linalg.norm(CORNERS[e][1] - CORNERS[e][0]) for e in (0, 1)]
    radii = [np.median([f[2][eye][1] / np.linalg.norm(f[0][EYES[eye]["a"]] - f[0][EYES[eye]["b"]]) for f in faces if f]) for eye in (0, 1)]
    gaps = []
    per_eye = []
    for eye in (0, 1):
        want = smooth([aim(f, eye, centres[eye]) if f else complex(np.nan) for f in faces], max(fps * 0.08, 1))
        here = smooth([measure(f, eye) if f else complex(np.nan) for f in faces], 0.6)
        lid = np.array([openness(f, eye) if f else np.nan for f in faces])
        per_eye.append((want, here, lid / np.nanmedian(lid)))
        gaps.append(np.abs(want - here) * width[eye] / EYEBALL)
    angle = np.degrees(np.arcsin(np.clip(np.mean(gaps, 0), 0, 1)))
    for i, f in enumerate(faces):
        if not f:
            continue
        pts, amount = f[0], strength * ramp(edge[i], 0, 1) * (1 - ramp(angle[i], limit, limit * 1.3))
        for eye, (want, here, lid) in enumerate(per_eye):
            e = EYES[eye]
            d = (want[i] - here[i]) * (flat(pts[e["b"]]) - flat(pts[e["a"]])) * amount * ramp(lid[i], 0.35, 0.7)
            size = np.linalg.norm(pts[e["a"]] - pts[e["b"]])
            moves[i][eye] = (pts[e["lid"]], f[2][eye][0], radii[eye] * size, np.array([d.real, -d.imag]))
    return moves, angle


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--out", help="new .mp4 or .mov; without it, only measure and report")
    p.add_argument("--ranges", help="parts to correct, for example 0:05-0:32,1:10-1:40 (default: the whole video)")
    p.add_argument("--reference", help="a second or more where the speaker does look into the lens, for example 0:40-0:43")
    p.add_argument("--no-reference", action="store_true", help="aim for an average face instead; can be about 10 degrees off")
    p.add_argument("--strength", type=float, default=0.9, help="0 to 1; a little under 1 keeps some natural movement")
    p.add_argument("--max-angle", type=float, default=22, help="leave the eyes alone when they look further away than this")
    p.add_argument("--fade", type=float, default=0.2, help="seconds to ease in and out at each end of a range")
    p.add_argument("--compare", help="folder for before-and-after stills of the eyes")
    a = p.parse_args()
    src = Path(a.video).expanduser().resolve()
    out = Path(a.out).expanduser().resolve() if a.out else None
    if not src.is_file():
        p.error("video not found")
    if out and out.exists():
        p.error("the output file already exists")
    if out and out.suffix.lower() not in (".mp4", ".mov"):
        p.error("--out must end in .mp4 or .mov")
    if out and not a.reference and not a.no_reference:
        p.error("give --reference, a moment where they look into the lens (or --no-reference if there isn't one)")
    if not 0 < a.strength <= 1:
        p.error("--strength must be above 0 and at most 1")
    w, h, rate, deep, tags, length = probe(src)
    fps = float(Fraction(rate))
    ranges = sorted(spans(a.ranges)) or [(0.0, length)]
    if any(r[0] >= length for r in ranges):
        p.error("a range starts after the end of the video")
    if any(x[1] > y[0] for x, y in zip(ranges, ranges[1:])):
        p.error("ranges overlap")

    def scan(start, end):
        first, count = round(start * fps), round((min(end, length) - start) * fps)
        mp, finder = detector()
        with finder:
            return first, [find_eyes(mp, finder, f, deep, round(i * 1000 / fps))
                           for i, f in enumerate(frames(src, w, h, rate, deep, first, count))]

    centres = [DEFAULT_CENTRE, DEFAULT_CENTRE]
    if a.reference:
        looks = [f for r in spans(a.reference) for f in scan(*r)[1] if f]
        if len(looks) < 10:
            p.error("no face found in --reference")
        centres = calibrate(looks)
    todo, report = {}, []
    for start, end in ranges:
        first, faces = scan(start, end)
        if not any(faces):
            report.append(dict(range=[start, end], frames=len(faces), no_face=len(faces)))
            continue
        moves, angle = plan(faces, centres, rate, a.strength, a.max_angle, a.fade)
        todo.update({first + i: m for i, m in enumerate(moves)})
        report.append(dict(range=[round(start, 2), round(min(end, length), 2)], frames=len(faces), no_face=sum(f is None for f in faces),
                           looking_away_degrees=round(float(np.nanmedian(angle)), 1),
                           left_alone=int(np.nansum(angle > a.max_angle * 1.3))))
    result = dict(calibrated=bool(a.reference), ranges=report, output=str(out) if out else None)

    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name(out.stem + ".part" + out.suffix)
        colour = [x for k, o in (("color_space", "-colorspace"), ("color_transfer", "-color_trc"),
                                 ("color_primaries", "-color_primaries"), ("color_range", "-color_range")) if k in tags for x in (o, tags[k])]
        codec = ["-c:v", "libx265", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1", "-x265-params", "log-level=error"] \
            if deep else ["-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p"]
        enc = subprocess.Popen([str(x) for x in ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p10le" if deep else "yuv420p",
                                "-s", f"{w}x{h}", "-r", rate, *colour, "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
                                *codec, *colour, "-movflags", "+faststart", part]], stdin=subprocess.PIPE)
        stills = set()
        if a.compare:
            Path(a.compare).mkdir(parents=True, exist_ok=True)
            usable = [n for n, m in sorted(todo.items()) if m[0] is not None]
            stills = {usable[int(len(usable) * q)] for q in (0.1, 0.3, 0.5, 0.7, 0.9)} if usable else set()
        for n, planes in enumerate(frames(src, w, h, rate, deep, 0, None)):
            if n in todo and todo[n][0] is not None:
                planes = [q.copy() for q in planes]
                before = rgb(planes, deep) if n in stills else None
                for outline, iris, radius, move in todo[n]:
                    if np.hypot(*move) > 0.05:
                        shift_eye(planes, outline, iris, radius, move)
                if n in stills:
                    pts = np.vstack([m[0] for m in todo[n]])
                    c, r = pts.mean(0).astype(int), int(np.ptp(pts[:, 0]) * 0.75)
                    box = np.s_[max(c[1] - r // 2, 0):c[1] + r // 2, max(c[0] - r, 0):c[0] + r]
                    pair = np.vstack([before[box], rgb(planes, deep)[box]])
                    cv2.imwrite(str(Path(a.compare) / f"{n / fps:08.2f}s.png"), cv2.cvtColor(pair, cv2.COLOR_RGB2BGR))
            for q in planes:
                enc.stdin.write(np.ascontiguousarray(q).tobytes())
        enc.stdin.close()
        if enc.wait():
            sys.exit("ffmpeg failed while writing the video")
        part.rename(out)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
