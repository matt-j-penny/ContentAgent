#!/usr/bin/env python3
"""Person matte with RobustVideoMatting, optionally composited with a graphic placed behind the person."""
import argparse, json, subprocess, sys
from pathlib import Path

STILLS = {".png", ".jpg", ".jpeg", ".webp"}


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    w, h = s["width"], s["height"]
    turn = next((d["rotation"] for d in s.get("side_data_list", []) if "rotation" in d), 0)
    # ffmpeg turns phone footage upright when decoding, so swap the stored size to match.
    return (h, w, s["r_frame_rate"]) if abs(int(turn)) % 180 == 90 else (w, h, s["r_frame_rate"])


def matte(video, alpha, w, h, rate, ds, chunk=4):
    import numpy as np
    import torch
    dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    model = torch.hub.load("PeterL1n/RobustVideoMatting", "mobilenetv3", trust_repo=True).eval().to(dev)
    part = alpha.with_name("alpha.part.mp4")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", f"fps={rate}", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", rate,
                            "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(part)], stdin=subprocess.PIPE)
    size, rec = w * h * 3, [None] * 4
    with torch.no_grad():
        while buf := dec.stdout.read(size * chunk):
            src = torch.from_numpy(np.frombuffer(buf, np.uint8).reshape(-1, h, w, 3).copy()).to(dev)
            _, pha, *rec = model(src.permute(0, 3, 1, 2).float().div(255).unsqueeze(0), *rec, ds)
            enc.stdin.write(pha[0, :, 0].mul(255).round().byte().cpu().numpy().tobytes())
    enc.stdin.close()
    if dec.wait() or enc.wait():
        sys.exit("ffmpeg failed while making the matte")
    part.rename(alpha)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--out-dir", required=True, help="one folder per clip; a finished matte in it is reused")
    p.add_argument("--downsample", type=float)
    p.add_argument("--behind", help="still or alpha video to place between background and person")
    p.add_argument("--composite", help="output file for the layered result")
    a = p.parse_args()
    video, out = Path(a.video).resolve(), Path(a.out_dir).resolve()
    if not video.is_file():
        p.error("video not found")
    if bool(a.behind) != bool(a.composite):
        p.error("--behind and --composite go together")
    if a.behind and not Path(a.behind).is_file():
        p.error("--behind file not found")
    if a.composite and Path(a.composite).exists():
        p.error("composite output already exists")
    w, h, rate = probe(video)
    ds = a.downsample or (0.25 if max(w, h) >= 3000 else 0.375 if max(w, h) >= 1500 else 0.5)
    out.mkdir(parents=True, exist_ok=True)
    alpha, fgr = out / "alpha.mp4", out / "foreground.mov"

    if not alpha.exists():
        matte(video, alpha, w, h, rate, ds)

    if not fgr.exists():
        part = out / "foreground.part.mov"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(alpha), "-filter_complex",
                        f"[0:v]fps={rate}[c];[1:v]format=gray[m];[c][m]alphamerge,format=yuva444p10le",
                        "-c:v", "prores_ks", "-profile:v", "4444", "-an", str(part)], check=True)
        part.rename(fgr)

    if a.composite:
        eof = "repeat" if Path(a.behind).suffix.lower() in STILLS else "pass"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-i", str(Path(a.behind).resolve()), "-i", str(fgr),
                        "-filter_complex", f"[0:v]fps={rate}[c];[1:v]scale={w}:{h}[g];[c][g]overlay=eof_action={eof}[b];[b][2:v]overlay[v]",
                        "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                        a.composite], check=True)
    print(json.dumps({"alpha": str(alpha), "foreground": str(fgr), "composite": a.composite}))


if __name__ == "__main__":
    sys.exit(main())
