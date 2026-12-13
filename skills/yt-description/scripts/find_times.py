#!/usr/bin/env python3
"""Find where chapter-opening lines land on the final video's timeline.

You pick the chapter boundaries from the script, then this gives the timestamp of each
one by fuzzy-matching your phrase against a word-timed transcript of the final export
(a Deepgram response, or {"words": [{"text"|"word", "start", ...}]}).

  find_times.py --transcript final.json --phrases phrases.txt
  find_times.py --transcript final.json "so without further ado" "the first thing I did"

phrases.txt: one phrase per line, in running order; blank lines and # lines are ignored.
A phrase is 5-10 words of what the creator actually says as that chapter opens.

Output: TIME | SCORE | phrase | what matched. SCORE below 0.6 means the phrase probably
isn't in the final cut. Never ship a low-score time.
"""
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

WORD_RE = re.compile(r"[a-z0-9]+")


def norm(text):
    return WORD_RE.findall(text.replace("'", "").replace("’", "").lower())


def load_words(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict) and "results" in data:
        raw = data["results"]["channels"][0]["alternatives"][0]["words"]
    else:
        raw = data["words"] if isinstance(data, dict) else data
    times, words = [], []
    for w in raw:
        for token in norm(str(w.get("punctuated_word") or w.get("text") or w.get("word") or "")):
            times.append(float(w["start"]))
            words.append(token)
    return times, words


def fmt(seconds):
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def best_match(tokens, times, words, start_at=0):
    n = len(tokens)
    if not n or not words:
        return None
    best = (0.0, None, "")
    for i in range(start_at, max(start_at + 1, len(words) - n + 1)):
        window = words[i:i + n]
        score = SequenceMatcher(None, tokens, window).ratio()
        if score > best[0]:
            best = (score, i, " ".join(window))
        if score == 1.0:
            break
    score, idx, matched = best
    return (score, times[idx], matched, idx) if idx is not None else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--phrases")
    ap.add_argument("rest", nargs="*")
    a = ap.parse_args()
    if a.phrases:
        phrases = [l.strip() for l in Path(a.phrases).read_text().splitlines() if l.strip() and not l.lstrip().startswith("#")]
    else:
        phrases = a.rest
    if not phrases:
        sys.exit("no phrases given")
    times, words = load_words(a.transcript)
    if not words:
        sys.exit(f"no timed words in {a.transcript}")
    cursor, low = 0, False
    for phrase in phrases:
        hit = best_match(norm(phrase), times, words, start_at=cursor)
        if not hit:
            print(f"      ? | 0.00 | {phrase} | <no match>")
            low = True
            continue
        score, when, matched, idx = hit
        low = low or score < 0.6
        print(f"{fmt(when):>7} | {score:.2f} | {phrase} | {matched}" + ("" if score >= 0.6 else "   <-- LOW, verify by hand"))
        if score >= 0.6:
            cursor = min(idx + max(1, len(norm(phrase))), len(words) - 1)
    if low:
        print("\nLow-score rows are not usable timestamps: that line isn't in the final cut. "
              "Pick a different opening phrase from the same beat.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, json.JSONDecodeError) as e:
        sys.exit(f"find_times failed: {e}")
