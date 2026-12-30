---
name: quality-control
description: Check a finished video before it's published and list what to fix. Measures loudness, peaks, silences, black or frozen frames, flash frames, shape and format, looks for leftover takes, pauses, spelling mistakes in captions and graphics, covered faces and off-brand graphics, and compares it with the creator's Video Manifest. Use when the user asks to check, review or QC a video or export, asks "is this ready to upload?", or when another skill has finished an edit.
metadata:
  version: 1.0.0
  last_updated: 2026-12-30
---

# Quality control

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. This skill only checks. It never changes the video, and it doesn't fix anything until the user says so.

Needs Python 3, ffmpeg and ffprobe, plus `DEEPGRAM_API_KEY` for the speech checks.

## 1. Get the file and the rules

1. Check the **final export**, the exact file that will be uploaded, not a project or a draft render.
2. Find the rules. If there is a Video Manifest, resolve the matching profile with `video-manifest` (`manifest.py resolve <dir> --profile <id> > profile.json`). Without one, ask only where it's going (YouTube, Shorts, Reels and so on) and use the defaults: -14 LUFS, -1 dBTP, 16:9 for long videos and 9:16 for short ones.
3. If the video has a script, title, thumbnail or description, get those too, from the Content OS idea or the local idea folder.

## 2. Measure

Transcribe the export with `rough-cut`'s transcription steps. Add `filler_words=true` to the Deepgram request, or leftover "um"s won't appear. Then, with `<SKILL_DIR>` as this skill's folder:

```bash
python3 <SKILL_DIR>/scripts/check.py final.mp4 --out qc-1 --manifest profile.json --transcript transcript.json
```

Without a manifest, use `--aspect 9:16` and, if needed, `--lufs`, `--true-peak` and `--max-static`. Long 4K files take a few minutes.

It prints FIX, LOOK and PASS lines, and saves contact sheets, a picture of every flagged moment (`spot-*.jpg`) and a timed transcript. FIX is a clear fault. LOOK needs your judgement: a held screen recording, a dramatic pause and a repeated catchphrase are all fine.

## 3. Look and read

Open every contact sheet and every flagged picture. The script can't judge these:

- **Text on screen**: spelling, names, numbers and prices match what's said. Zoom in with `ffmpeg -ss <time> -i final.mp4 -frames:v 1 frame.png` when text is small.
- **Graphics**: nothing covers the face or is cut off, colours and fonts match the brand, and nothing sits under the app's buttons (`layouts.safeZones`).
- **Captions**: match the words, in time, no misheard brand names.
- **Privacy**: no visible emails, API keys, passwords, private messages, addresses or customer names in screen recordings.
- **Leftovers**: placeholder images, template text, watermarks, notes to the editor, empty gaps.
- **Style**: the manifest's `workflow.qa` list and its `never` rules, one by one.

Read the timed transcript from start to finish:

- The opening delivers what the title and thumbnail promise.
- No half sentences, leftover takes, or lines that make no sense after a cut.
- Links, tools and offers mentioned are in the description, if there is one.
- The call to action is there, if the creator wanted one.
- Music and footage that need credit are credited.

You can measure sound but not hear it. Say so, and give the user two or three times worth listening to: the loudest part, a music change and a cut you weren't sure about.

## 4. Report

Give one clear answer first: **ready**, **ready after small fixes** or **not ready**. Then one table, worst first:

| Time | Problem | Fix |
|---|---|---|
| 2:14 | "Recieve" on the title card | Correct the graphic |

Leave out LOOK items you checked and found fine. Say what you couldn't check, for example no transcript or no manifest.

Then offer to fix them, with the right skill: `rough-cut` for takes and pauses, `audio-design` for sound, `full-edit` for zooms and captions, `graphics-remix` or `video-toolbox` for graphics, `eye-contact` for eyes, or the editor skill when the project is in an editor. After fixes, check the new export again into a new folder (`qc-2`), including parts that passed before.

If the video belongs to a Content OS idea with a review item on its production checklist, tick it with `set_idea_checklist_item` only when the user accepts the video as ready.
