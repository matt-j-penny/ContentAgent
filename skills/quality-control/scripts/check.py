#!/usr/bin/env python3
"""Measure a finished video and list anything that looks wrong. Reads the file only; never changes it."""
import argparse, json, math, re, subprocess, sys
from difflib import SequenceMatcher
from fractions import Fraction
from pathlib import Path


def ff(*args):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, errors="replace")


def clock(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def words_of(path):
    data = json.loads(Path(path).read_text())
    if "results" in data:
        data = data["results"]["channels"][0]["alternatives"][0]
    out = [(w.get("punctuated_word") or w.get("text") or w["word"], float(w["start"]), float(w["end"])) for w in data["words"]]
    if not out:
        sys.exit("the transcript has no words")
    return out


def plain(text):
    return re.sub(r"[^\w']", "", text.lower())


def speech(words, length, gap, fillers, add):
    add("fix" if length - words[-1][2] < 0.05 else "pass", "Ending", "The last word runs right up to the end of the file, so it may be cut off"
        if length - words[-1][2] < 0.05 else "The last word finishes before the video does", length)
    for a, b in zip(words, words[1:]):
        if b[1] - a[2] >= gap:
            add("look", "Pause", f"{b[1] - a[2]:.1f}s with no speech after \"{a[0]}\"", a[2])
    for w in words:
        if plain(w[0]) in fillers:
            add("look", "Filler word", f"\"{w[0]}\"", w[1])
    keys, i = [plain(w[0]) for w in words], 0
    while i < len(keys):
        n = next((n for n in range(min(12, (len(keys) - i) // 2), 2, -1) if keys[i:i + n] == keys[i + n:i + 2 * n]), 0)
        if n:
            add("look", "Repeated words", "\"" + " ".join(w[0] for w in words[i:i + n]) + "\" is said twice in a row", words[i][1])
        i += max(n * 2, 1)
    lines, line = [], []
    for w in words:
        line.append(w)
        if w[0][-1:] in ".?!":
            lines, line = lines + [line], []
    for i, a in enumerate(lines):
        for b in lines[i + 1:i + 3]:
            x, y = [plain(w[0]) for w in a], [plain(w[0]) for w in b]
            if min(len(x), len(y)) >= 5 and SequenceMatcher(None, x, y).ratio() > 0.75:
                add("look", "Possible leftover take", "\"" + " ".join(w[0] for w in a)[:90] + "\" is said again at " + clock(b[0][1]), a[0][1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("--out", required=True, help="new folder for the report and contact sheets")
    p.add_argument("--manifest", help="resolved Video Manifest profile (manifest.py resolve ... > profile.json)")
    p.add_argument("--transcript", help="word-timed transcript of this exact file")
    p.add_argument("--aspect", help="for example 16:9 or 9:16")
    p.add_argument("--lufs", type=float)
    p.add_argument("--true-peak", type=float)
    p.add_argument("--max-static", type=float, help="longest time the picture may stay still, in seconds")
    p.add_argument("--max-pause", type=float, default=1.2)
    a = p.parse_args()
    video, out = Path(a.video).expanduser().resolve(), Path(a.out).expanduser().resolve()
    if not video.is_file():
        p.error("video not found")
    if out.exists():
        p.error("the report folder already exists")
    m = json.loads(Path(a.manifest).read_text()) if a.manifest else {}
    pick = lambda given, *path: given if given is not None else dig(m, path)
    aspect = pick(a.aspect, "aspect")
    lufs = pick(a.lufs, "audio", "dialogue", "lufs")
    lufs = -14.0 if lufs is None else float(lufs)
    peak = pick(a.true_peak, "audio", "dialogue", "truePeak")
    peak = -1.0 if peak is None else float(peak)
    static = float(pick(a.max_static, "pacing", "maxStaticSec") or 5)
    fillers = {plain(f) for f in dig(m, ("pacing", "fillers", "remove")) or ["um", "uh"]}

    r = ff("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video)
    if r.returncode:
        sys.exit("this file can't be opened as a video: " + r.stderr.strip()[-300:])
    info = json.loads(r.stdout)
    v = next((s for s in info["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    s = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit("this file has no picture")
    length = float(info["format"]["duration"])
    found = []
    add = lambda level, check, note, at=None: found.append(dict(level=level, check=check, note=note, at=None if at is None else round(at, 2)))

    turn = next((d["rotation"] for d in v.get("side_data_list", []) if "rotation" in d), 0)
    w, h = (v["height"], v["width"]) if abs(int(turn)) % 180 == 90 else (v["width"], v["height"])
    if aspect:
        x, y = (float(n) for n in str(aspect).split(":"))
        same = abs(w / h - x / y) < 0.01
        add("pass" if same else "fix", "Shape", f"{w}x{h}" + ("" if same else f", but this format should be {aspect}"))
    add("pass" if min(w, h) >= 1080 else "look", "Resolution", f"{w}x{h}" + ("" if min(w, h) >= 1080 else ", below 1080p"))
    fps, real = Fraction(v["r_frame_rate"]), Fraction(v["avg_frame_rate"])
    steady = real and abs(float(fps / real) - 1) < 0.01
    add("pass" if steady else "look", "Frame rate", f"{float(real):.2f} fps" + ("" if steady else ", and it varies"))
    ok = v["codec_name"] in ("h264", "hevc", "av1", "vp9", "prores")
    add("pass" if ok else "look", "Format", f"{v['codec_name']}, {v.get('pix_fmt')}" + ("" if ok else ", which some sites may not accept"))
    if v["codec_name"] == "hevc" and v.get("codec_tag_string") == "hev1":
        add("fix", "Format", "HEVC is tagged hev1, so QuickTime and Apple devices may not play it. Retag it hvc1")

    graph = f"[0:v:0]scale=320:-2,blackdetect=d=0.1:pic_th=0.98,freezedetect=n=0.0005:d={static},select='gt(scene,0.3)',showinfo[v]"
    maps = ["-map", "[v]"]
    if s:
        graph += ";[0:a:0]silencedetect=noise=-50dB:d=1,astats=measure_perchannel=RMS_level:measure_overall=none,ebur128=peak=true:framelog=quiet[a]"
        maps += ["-map", "[a]"]
    log = ff("ffmpeg", "-hide_banner", "-nostats", "-i", video, "-filter_complex", graph, *maps, "-f", "null", "-").stderr
    broken = [l for l in log.splitlines() if re.search(r"error while decoding|corrupt|invalid data|error submitting packet", l, re.I)]
    add("fix" if broken else "pass", "File", f"{len(broken)} damaged spots found while playing it through" if broken else "Plays from start to finish with no damage")

    for start, end in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log):
        start, end = float(start), float(end)
        edge = start < 0.1 or end > length - 0.1
        add("look" if edge else "fix", "Black screen", f"{end - start:.1f}s of black" + (" at the very start or end" if edge else ""), start)
    starts = [float(t) for t in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(t) for t in re.findall(r"freeze_end: ([\d.]+)", log)] + [length]
    for start, end in zip(starts, ends):
        add("look", "Still picture", f"nothing moves for {end - start:.1f}s", start)
    cuts = [float(t) for t in re.findall(r"showinfo.*?pts_time:([\d.]+)", log)]
    for x, y in zip(cuts, cuts[1:]):
        if y - x < 0.15:
            add("look", "Flash frame", f"a shot lasts only {round((y - x) * float(fps))} frame(s)", x)

    if not s:
        add("fix", "Sound", "the video has no sound track")
    else:
        tail = log[log.rfind("Summary:"):]
        num = lambda key: next((float(x) for x in re.findall(key + r":\s+(-?[\d.]+)", tail)), -math.inf)
        loud, spread, top = num(r"\bI"), num("LRA"), num("Peak")
        if loud < -60:
            add("fix", "Sound", "the sound track is silent")
        else:
            off = loud - lufs
            add("pass" if abs(off) <= 1 else "fix" if abs(off) > 3 else "look", "Loudness",
                f"{loud:.1f} LUFS, target {lufs:g}" + ("" if abs(off) <= 1 else f" ({abs(off):.1f} too {'loud' if off > 0 else 'quiet'})"))
            add("pass" if top <= peak + 0.3 else "fix" if top > 0 else "look", "Peaks",
                f"{top:.1f} dBTP, limit {peak:g}" + ("" if top <= peak + 0.3 else ". It may crackle after upload"))
            add("pass" if spread <= 8 else "look", "Evenness", f"loudness range {spread:.1f} LU" + ("" if spread <= 8 else ". Some parts are much louder than others"))
            for start, end in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", log):
                add("look", "Silence", f"{float(end) - max(float(start), 0):.1f}s with no sound at all", max(float(start), 0))
            sides = [float(x) if x != "-inf" else -math.inf for x in re.findall(r"RMS level dB: (-?[\d.]+|-inf)", log)]
            if len(sides) == 2 and abs(sides[0] - sides[1]) > 12:
                add("fix", "One-sided sound", f"the {'right' if sides[0] > sides[1] else 'left'} speaker is almost silent")
        gap = float(s.get("duration", length)) - float(v.get("duration", length))
        if abs(gap) > 0.25:
            add("look", "Length", f"the sound is {abs(gap):.1f}s {'longer' if gap > 0 else 'shorter'} than the picture")

    out.mkdir(parents=True)
    if a.transcript:
        said = words_of(a.transcript)
        if said[-1][2] > length + 0.5:
            sys.exit("the transcript is longer than the video, so it isn't a transcript of this file")
        speech(said, length, a.max_pause, fillers, add)
        (out / "transcript.txt").write_text("\n".join(f"{clock(x[0][1])}  " + " ".join(w[0] for w in x) for x in
                                                      (said[i:i + 14] for i in range(0, len(said), 14))) + "\n")
    every = max(length / 120, 1.0)
    cell = "scale=320:-2" if w >= h else "scale=-2:400"
    ff("ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1/{every:.4f}:round=up,{cell},tile={'5x6' if w >= h else '8x3'}:padding=4", "-q:v", "3", out / "sheet-%02d.jpg")
    spots = sorted({f["at"] for f in found if f["at"] is not None and f["level"] != "pass"})[:40]
    for t in spots:
        ff("ffmpeg", "-v", "error", "-ss", max(min(t + 0.05, length - 0.1), 0), "-i", video, "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", out / f"spot-{t:08.2f}s.jpg")

    order = {"fix": 0, "look": 1, "pass": 2}
    found.sort(key=lambda f: (order[f["level"]], f["at"] or 0))
    (out / "report.json").write_text(json.dumps(dict(video=str(video), seconds=round(length, 2), sheet_every_seconds=round(every, 2), findings=found), indent=1))
    for level, title in (("fix", "FIX"), ("look", "LOOK"), ("pass", "PASS")):
        for f in (f for f in found if f["level"] == level):
            print(f"{title:5}{clock(f['at']) if f['at'] is not None else '':>8}  {f['check']}: {f['note']}")
    print(f"\nSheets show one frame every {every:.1f}s. Report: {out}")


def dig(data, path):
    for key in path:
        data = data.get(key) if isinstance(data, dict) else None
    return data


if __name__ == "__main__":
    main()
