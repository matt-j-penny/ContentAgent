---
name: faceless-video
description: "Turn one topic into a finished faceless video: research, a human-sounding script written for the ear, a voiceover, a word-timed transcript, a timed shot list, style-consistent AI images (each referencing the previous one), Ken Burns motion and word-highlighted captions, rendered to MP4. Use when the user says '/faceless-video', asks for a faceless video, faceless short or AI slideshow video about a topic, or wants a video made from just a topic. Runs all at once by default, or step by step when asked."
metadata:
  version: 1.0.0
  last_updated: 2026-12-13
---

# Faceless video

Topic in, finished MP4 out. Every stage writes into one job folder. `scripts/faceless.py` does the mechanical stages; you write the research, script and shot list.

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Use the creator's About You, style profile and brand when they exist, so the video sounds and looks like theirs.

## Run mode

- **Default: all at once.** Run every stage back to back and stop only at the end or on an error.
- **Step by step:** if the user says "step by step", "one step at a time", "walk me through it" or similar, stop after every stage, show what it produced (see **Show** under each stage) and wait for a go-ahead or changes.

## Requirements

ffmpeg and ffprobe, Python 3 and Pillow (for captions), `DEEPGRAM_API_KEY`, an image generator the host can use (or the user's own images), and a voice: `INWORLD_API_KEY` for the built-in Inworld voiceover, another text-to-speech tool the host has, or the creator's own recording. For `visuals: video`, an image-to-video generator too. Check these once at the start. If something is missing, say what and stop; never ask for keys in chat.

## Settings

The job's `settings.json` holds the settings the script reads. Reuse the creator's last job settings if there is one (`contentagent/faceless-video/*/settings.json`, newest first) and say in one line what's being used, for example "60s · 9:16 · images · fast cuts · Blake". Anything in the current request overrides them for this job. Otherwise ask these in one batch with the defaults shown:

| Key | Options | Default |
|---|---|---|
| `length` | target seconds | 60 |
| `aspect` | `9:16`, `16:9`, `1:1`, `4:5` | `9:16` |
| `visuals` | `images` (stills with Ken Burns) or `video` (each image animated by an image-to-video model) | `images` |
| `cut_speed` | `fast` (~2s a shot), `medium` (~3.5s), `slow` (~5s) | `fast` |
| `voice` | an Inworld voice ID, or the name of the voice in another TTS tool | `Blake` |
| `ken_burns` | zoom strength, 1.0–1.4 | 1.12 |

Advanced (don't ask, mention they exist): `tts_model` (`inworld-tts-2`), `speaking_rate` (1.0).

## Job folder

`contentagent/faceless-video/<topic-slug>/` in the working directory (append `-2`, `-3` if it exists). In standalone mode with an idea folder, use the idea's folder instead. Set `F=<SKILL_DIR>/scripts/faceless.py` and `JOB=<job folder>`.

## Stage 1: Research

Research the topic from your own knowledge; use `researcher` or web search when it's time-sensitive (news, recent releases, live stats) or the facts are niche. Write `research.md`: 8–15 specific, concrete facts (names, numbers, places, dates), with the single most surprising one marked **HOOK**. Drop anything you aren't confident is true.

**Show:** the facts and the chosen hook.

## Stage 2: Script

Follow [references/script-rules.md](references/script-rules.md) exactly, in the creator's voice from their style profile when there is one. Target words = length in seconds × 2.5. Write `script.md`: a `# Title` line, then the spoken script as plain paragraphs. Run the self-check in the rules file before showing it.

**Show:** the full script and its word count against the target.

## Stage 3: Voiceover

```bash
python3 "$F" tts "$JOB"
```

Inworld TTS with the chosen voice, chunked and joined into `voiceover.mp3`. With another TTS tool or the creator's recording, save the result as `$JOB/voiceover.mp3` instead.

**Show:** the duration against the target and the file path, so the user can listen. If it's more than 15% off, offer to trim or extend the script (back to Stage 2) rather than changing the speaking rate.

## Stage 4: Transcribe

```bash
python3 "$F" transcribe "$JOB"
```

Deepgram → `transcript.json` and `words.json`. This is what lets cuts and captions land on the exact word.

**Show:** the word count, duration and the first ten words with their times.

## Stage 5: Shot list

Follow [references/visual-selection.md](references/visual-selection.md) exactly. Read `words.json` and write `shots.json`, then:

```bash
python3 "$F" check "$JOB"
```

It checks every shot starts on a real word, the spacing fits `cut_speed`, and every shot has a prompt. Fix every problem it lists.

**Show:** a table of shot number, start time, anchor word and a short prompt.

## Stage 6: Images

Image style comes from, in order: `image-style.md` in the job folder, `contentagent/faceless-video/image-style.md`, or the default in [references/style-guide.md](references/style-guide.md). A brand or Video Manifest can inform a custom one.

If the user supplied images, save them as `images/NN.png` in shot order, one per shot, and generate only the missing ones. Tell the user what generating will cost first when the tool charges.

Generate the images one shot at a time, in order, with the host's image tool, at the job's aspect ratio. Each prompt is the shot's `prompt` plus the style's Prompt block. From the second shot on, pass the previous image as a style reference when the tool supports references, adding: "Match the visual style, palette and rendering of the reference image; new subject." Save each as `images/NN.png` (`00`, `01`, …). Sequential on purpose: each image holds the style of the one before. In `video` mode, also animate each image with an image-to-video tool using the shot's `motion` (or its prompt) and save `clips/NN.mp4`, at least as long as the shot.

Then **look at every image**. Regenerate any that are off-style, off-topic, contain text, or repeat the previous shot.

**Show:** the images in order, noting any you regenerated and why.

## Stage 7: Render

```bash
python3 "$F" check "$JOB"
python3 "$F" render "$JOB" --out video.mp4
```

Each still gets a Ken Burns move, alternating zoom-in and zoom-out so consecutive shots don't all push the same way; video clips are cropped to the canvas instead. Each shot runs from its word to the next shot's word, and the voiceover plays underneath.

## Stage 8: Captions

Follow `full-edit`'s [captions guide](../full-edit/references/captions.md) on `video.mp4` with `$JOB/words.json`, word-by-word mode, into `video-captioned.mp4`. Use the Video Manifest's short-form caption style if there is one; otherwise the defaults, uppercase, 3 words a line, sitting in the lower third where the images were told to stay quiet. Pass the hook's key word and any numbers as `--keywords`.

## Stage 9: Verify (always)

Grab frames at the start, about a third in, two thirds in and near the end. Check: the image fills the frame with no black bars (including at the zoomed-out end of a Ken Burns move), captions are readable and not covering the subject, the highlighted word matches what's being said, no gaps between images. Then run `quality-control` on the finished file. Fix and re-run the relevant stage. Then give the user the final file path.

If this video came from a Content OS idea, save the finished script with `script-writer`'s rules (`script_idea` only, ask before replacing an existing one). In standalone mode keep everything in the job or idea folder.

## Common mistakes

1. Skipping the self-check against the banned AI patterns. Default AI prose is the main reason these videos feel fake.
2. Shot starts that don't match a word's start time, so cuts land mid-word. Copy `start` from `words.json`.
3. Generic prompts ("a person thinking"). Every image shows what's being said at that moment.
4. Running stages in parallel. Each needs the previous one's output, and images are sequential on purpose.
5. Overwriting a finished render. Render to a new file name.
