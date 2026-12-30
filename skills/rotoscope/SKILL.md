---
name: rotoscope
description: Cut the speaker out of their background with a local AI matte so text, charts or graphics can sit between the person and the background, or the background can be swapped. Use when the user asks for rotoscoping, text behind them, a person matte or alpha, background removal, or "put this behind me".
---

# Rotoscope

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. If a local video manifest exists, use its typography and colours for any text placed behind the speaker. Ask for the video and the time range; matte only that range.

## Engine

Uses [RobustVideoMatting](https://github.com/PeterL1n/RobustVideoMatting) (GPL-3.0: fine for the user's own videos, don't bundle it into a product). It runs locally: Apple Silicon (MPS), CUDA, or slowly on a CPU. Needs ffmpeg. First run, with the user's go-ahead: `pip install torch torchvision` in a venv; `torch.hub` fetches the code and the `mobilenetv3` weights (about 15 MB) on first use.

## Make the matte

`<SKILL_DIR>` is this skill's folder. Cut the range first so the matte is short, and use a new `--out-dir` for each clip (a finished matte in the folder is reused):

```bash
python3 <SKILL_DIR>/scripts/matte.py clip.mp4 --out-dir matte/
```

It writes `alpha.mp4` (white = person) and `foreground.mov` (person with alpha, ProRes 4444). `--downsample` defaults to 0.25 for 4K and 0.375 for 1080p; raise it if hair edges look soft. Four seconds of 4K takes about 25 seconds on Apple Silicon.

## Compose

Layer order is: original footage, then the graphic, then the foreground. In a connected editor put `foreground.mov` on the track above the graphic, aligned to the clip's start. For a flat file:

```bash
python3 <SKILL_DIR>/scripts/matte.py clip.mp4 --out-dir matte/ --behind title.png --composite out.mp4
```

`--behind` takes a video with alpha, or a still (PNG, JPG or WebP) that stays up for the whole clip. It is scaled to the frame, so make it the same shape as the video. Keep the text wider than the person, or it will be hidden behind them.

Check frames where hands move fast, hair is against a busy background, or the person leaves frame: those are where the matte breaks. Report the paths and any frames with a bad edge.
