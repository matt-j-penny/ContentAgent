---
name: level-audio
description: "Even out a video's voice or narration when some parts are too loud and others too quiet, or bring a whole file up or down to a consistent level. Checks first whether the problem is overall loudness or uneven loudness within the file, measures loudness range and true peak with ffmpeg, evens out loud/quiet swings with speechnorm, then applies a final safe-level gain. Use when the user says the voice 'goes up and down', wants the volume 'evened out' or 'leveled', or asks to 'normalize the audio'."
metadata:
  version: 1.0.0
  last_updated: 2026-12-13
---

# Level audio

You are doing a leveling pass on talking-head or narration audio: even out parts that are noticeably louder or quieter than the rest, and land the whole track at a safe, consistent level. This is corrective, not creative. Every change is measured before and after.

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Needs ffmpeg. Never overwrite the source file.

## Before starting

1. The video or audio file.
2. What "normalize" means here. **Overall loudness** (the whole file is too quiet or too loud) is fixed by one gain shift. **Uneven loudness** (some lines louder than others) needs dynamics processing first. Ask if the request doesn't make it clear.
3. The target. Use the matching Video Manifest profile's `audio.dialogue.lufs` and `audio.dialogue.truePeak` when there is one (`contentagent/video-manifest/manifest.json`, resolved with `video-manifest`). Otherwise -16 LUFS integrated and -1.5 dBTP true peak, a reasonable level for online video. Broadcast delivery is usually -23 LUFS; ask if this is for broadcast.

## Why plain loudnorm often doesn't fix it

`loudnorm` with `linear=true` applies one constant gain to the whole file. It fixes the overall level and prevents clipping, but a loud sentence and a quiet one keep the same gap between them. Its dynamic mode does ride the gain, but it's built for programme loudness, not line-to-line speech consistency.

When the complaint is "some parts are louder, some quieter", use **`speechnorm`**, which lifts quiet speech and pulls loud speech down as it plays. Diagnose with the **loudness range (LRA)** from `ebur128` before picking a filter: clean, consistent narration is usually **3–5 LU**. Anything clearly higher means real swings for `speechnorm` to fix.

## Workflow

### 1. Measure

```bash
ffmpeg -i input.mp4 -af ebur128=peak=true -f null - 2> loudness.log
```

Read the `Summary` block at the end of `loudness.log`: **Integrated loudness (I)**, **Loudness range (LRA)** and **True peak**. LRA above about 5–6 LU, or a true peak at or above 0 dBTP, is what triggers this work. To find *where* the swings are, read the running `M:`/`S:` (momentary/short-term) values and flag stretches well above or below the integrated level.

If LRA is already in range and only the overall level is wrong, skip step 2 and run step 3 without `speechnorm`.

### 2. Even out the swings with speechnorm

Measure what `speechnorm` produces before committing, by chaining it into an analysis-only `loudnorm` pass (use your target `I` and `TP`):

```bash
ffmpeg -i input.mp4 -af "speechnorm=e=4:c=6:p=0.95,loudnorm=I=-16:TP=-1.5:LRA=5:print_format=json" -f null -
```

- `e` (expansion) lifts quiet speech, `c` (compression) pulls loud speech down, `p` is the peak ceiling. `e=4:c=6:p=0.95` is a good start. Push `c` higher for bigger swings, but doubling it again rarely moves LRA much once the filter has converged.
- The JSON's `input_lra` is `speechnorm`'s output. Confirm it's now around 3–5 LU before moving on.

### 3. Apply a final linear gain

Don't let `loudnorm`'s dynamic mode run on top of `speechnorm`: that stacks a second, uncontrolled dynamics pass. Use `linear=true` with the exact `measured_*` values from step 2, so this step is just a gain shift:

```bash
ffmpeg -i input.mp4 \
  -af "speechnorm=e=4:c=6:p=0.95,loudnorm=I=-16:TP=-1.5:LRA=5:linear=true:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:print_format=summary" \
  -c:v copy -c:a aac -b:a 256k \
  output.mp4
```

`-c:v copy`: the video stream is never touched, so don't re-encode it. If `loudnorm` reports it fell back to dynamic mode (the target needs more gain than the true-peak ceiling allows), lower the target slightly or accept the dynamic result and say so.

### 4. Verify

Re-run step 1 on the output. Confirm LRA is roughly 3–5 LU, integrated loudness is within about 1 LU of the target, and true peak is below 0 dBTP with a little headroom. Listen to the loudest and quietest stretches you flagged in step 1. Report before and after numbers and the output path.

## Common mistakes

1. Using `loudnorm` linear mode alone when the complaint is uneven loudness. It fixes the overall level, not the gap between lines.
2. Chaining `speechnorm` into `loudnorm`'s dynamic mode for the final pass. Use `linear=true` with measured values.
3. Judging the fix by integrated loudness alone. Check LRA, the actual "loud bits vs quiet bits" measure.
4. Re-encoding video that wasn't touched.
5. Assuming "normalize" means one specific fix. Confirm which problem it is first.

## Task-specific questions

1. Is the whole file too quiet or loud, or are some parts louder than others?
2. Is there a target loudness for the destination (online video vs broadcast)?
3. Any timestamps the user already flagged as too loud or quiet, worth checking first?
