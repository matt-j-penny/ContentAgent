---
name: subtitles
description: "Add captions or subtitles to a video from a word-timed transcript: burned-in styled captions (word-by-word highlight or whole lines), an SRT file, or captions placed through a connected editor. Follows the creator's Video Manifest caption style. Use when the user asks for captions, subtitles, an SRT, word-by-word or highlighted captions, or 'TikTok-style' text on a video."
metadata:
  version: 1.0.0
  last_updated: 2026-12-13
---

# Subtitles

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Never overwrite source media.

## Before starting

1. **The video.** Captions must be timed to the file being captioned. For a rough-cut or edited video, transcribe the finished cut, not the raw footage, so every timestamp is on the edited timeline.
2. **Word timings.** Use `transcribe` (Deepgram by default). A transcript without per-word timestamps can only make an SRT, not timed word highlights.
3. **Style.** Read `contentagent/video-manifest/manifest.json` (or the manifest the user names), resolve the matching profile with `video-manifest`, and use its `captions` and `brand` sections. If `captions.enabled` is false for this profile, confirm the user wants captions anyway. With no manifest, use the defaults below and say so.
4. **Where they go.** Burned into a new MP4 (default), an SRT file for upload or an editor, or native text in a connected editor through `editor-connection`. The CapCut integration does not add text yet, so for CapCut use the SRT or a burned-in render.

## Build the style file

Write a JSON file with only the keys that differ from the defaults. Map the manifest's tokens to real values (`"accent"` becomes the hex code from `brand.colors`).

| Key | Default | From the manifest |
|---|---|---|
| `mode` | `word` | `word` when `captions.style` says word-by-word or active-word highlight; `line` for whole lines |
| `maxWords` / `maxLines` | 3 / 2 | `captions.maxWords` / `captions.maxLines` |
| `sizePctOfHeight` | 5.5 | `captions.sizePctOfHeight` |
| `yPct` | 72 | `captions.position.yPct` (vertical centre of the caption) |
| `color` / `highlight` | `#FFFFFF` / `#FFD400` | `captions.color` / `captions.highlight` |
| `stroke` | `#000000` | `null` when `captions.stroke` is `none` |
| `box` | `null` | a hex colour for a solid box behind the line |
| `uppercase` | `false` | `brand.typography.caption.case` is `upper` |
| `fontFile` | bundled Inter Bold | a local font file for `brand.typography.caption.family`, if the user has it |

Keep captions inside the profile's `layouts.safeZones` and clear of the speaker's face; move `yPct` if a graphic or picture-in-picture sits there.

## Render

`<SKILL_DIR>` is this skill's folder. Needs Python 3, Pillow, ffmpeg and ffprobe.

```bash
python3 <SKILL_DIR>/scripts/captions.py transcript.json --video cut.mp4 --out cut-captioned.mp4 \
  --style captions-style.json --keywords "90 seconds,\$0" --srt cut.srt
```

- `transcript.json` is a Deepgram response or `{"words":[{"text","start","end"}]}`.
- `--keywords` always shows those words in the highlight colour. Use the punch words, numbers and names, such as the `keyword` fields from a `full-edit` beat plan, not every noun.
- `--corrections` takes `{"auto": {"chatgpt": "ChatGPT"}, "flag": ["word"]}`: `auto` fixes misheard brand and product names silently, one word per key; `flag` prints words to check in context. Keep a `caption-corrections.json` next to the manifest and reuse it.
- `--until 15` captions only the first 15 seconds, for a quick preview.
- Use `--srt` alone (no `--video`) to make only a subtitle file.

Outputs must not already exist. The audio is copied unchanged.

## Check

Grab frames at a few word starts and at least one pause (`ffmpeg -ss <t> -i out.mp4 -frames:v 1 check.png`) and look at them: words match what's said, the highlighted word is the one being spoken, nothing covers the face or sits in a platform safe zone, numbers and names are spelled right. Fix the transcript or style and render to a new file.

## Common mistakes

1. Captioning an edited video with timings from the raw footage. Transcribe the cut.
2. Highlighting every important-sounding word. One or two keywords per line at most.
3. Leaving misheard brand names in. Add them to the corrections file.
4. Captions under a lower-third or picture-in-picture. Move `yPct` for that video.
