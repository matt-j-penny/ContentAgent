#!/usr/bin/env python3
"""Find where and when a screen recording changes (clicks, typing, menus opening) and propose zoom targets.

Samples the screen at --fps, diffs consecutive frames on a 16x9 grid, and merges busy moments into zoom suggestions:
[{"start", "end", "box": [x, y, w, h] in 0-1 of the frame, "zoom", "score"}].
"""
import argparse, json, math, subprocess
from pathlib import Path

GW, GH = 16, 9


def frames(video, fps, w, h):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    size = w * h
    while chunk := p.stdout.read(size):
        if len(chunk) == size:
            yield chunk
    p.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("screen"); ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=4); ap.add_argument("--min-gap", type=float, default=2.5)
    ap.add_argument("--hold", type=float, default=2.0); ap.add_argument("--max-zoom", type=float, default=2.2)
    a = ap.parse_args()
    if not (0.5 <= a.fps <= 15 and math.isfinite(a.min_gap) and a.hold > 0 and a.max_zoom >= 1):
        ap.error("bad settings")
    w, h, cw, ch = GW * 20, GH * 20, 20, 20
    prev, events = None, []
    for i, f in enumerate(frames(Path(a.screen), a.fps, w, h)):
        if prev:
            cells = []
            for gy in range(GH):
                for gx in range(GW):
                    d = 0
                    for y in range(gy * ch, (gy + 1) * ch, 2):
                        row = y * w
                        d += sum(abs(f[row + x] - prev[row + x]) > 18 for x in range(gx * cw, (gx + 1) * cw, 2))
                    if d > 4:
                        cells.append((gx, gy, d))
            # a local change (not a full-screen cut or scroll) is a likely click target
            if cells and len(cells) <= GW * GH * 0.35:
                xs, ys = [c[0] for c in cells], [c[1] for c in cells]
                events.append((i / a.fps, min(xs), min(ys), max(xs) + 1, max(ys) + 1, sum(c[2] for c in cells)))
        prev = f
    zooms = []
    for t, x0, y0, x1, y1, s in events:
        if zooms and t - zooms[-1]["end"] < a.min_gap:
            z = zooms[-1]
            bx, by, bw, bh = z["box"]
            nx0, ny0 = min(bx, x0 / GW), min(by, y0 / GH)
            nx1, ny1 = max(bx + bw, x1 / GW), max(by + bh, y1 / GH)
            z.update(end=t + a.hold, box=[nx0, ny0, nx1 - nx0, ny1 - ny0], score=z["score"] + s)
        else:
            zooms.append(dict(start=max(0, t - 0.4), end=t + a.hold, box=[x0 / GW, y0 / GH, (x1 - x0) / GW, (y1 - y0) / GH], score=s))
    for z in zooms:
        bw, bh = z["box"][2], z["box"][3]
        z["zoom"] = round(max(1.0, min(a.max_zoom, 0.7 / max(bw, bh, 1e-3))), 2)
        z["box"] = [round(v, 3) for v in z["box"]]
        z["start"], z["end"] = round(z["start"], 2), round(z["end"], 2)
    zooms = [z for z in zooms if z["zoom"] > 1.15]
    Path(a.out).write_text(json.dumps(zooms, indent=1))
    print(len(zooms), "zoom suggestions ->", a.out)


if __name__ == "__main__":
    main()
