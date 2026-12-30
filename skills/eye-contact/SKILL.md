---
name: eye-contact
description: Make a speaker look into the camera when they were reading a script or looking beside the lens, for the whole video or chosen parts, entirely on the user's computer. Use when the user read a script below or beside the camera, says they weren't looking at the camera, or asks for eye contact or gaze correction.
metadata:
  version: 1.0.0
  last_updated: 2026-12-30
---

# Eye contact

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. Only correct the user's own footage, or footage of someone who agreed to it. Never overwrite the source.

The script finds each eye with MediaPipe, measures where the iris sits, and slides it to where it would be if that eye looked into the lens. Everything else in the frame, the sound and the length stay the same. It keeps 10-bit colour and phone rotation. The footage never leaves the computer.

Needs `uv`, ffmpeg and ffprobe. The first run installs MediaPipe (Apache 2.0) and downloads its 4 MB face model, so tell the user first.

## Before starting

1. The video. Use the finished cut when there is one, so no time goes on footage that will be removed.
2. **Which parts to correct.** Ask, or find them: run the script without `--out` to measure how far the eyes are off the lens. Leave parts alone where the speaker is meant to look away, such as at a screen, a prop or another person.
3. **A moment where they do look into the lens**, one second or longer, for example the first line or the sign-off. This teaches the script what looking at the camera means for that face and camera position. The script won't make a video without it. If there is no such moment, ask the user to record a few seconds in the same setup. `--no-reference` uses an average face instead, which can be about 10 degrees off, so only use it with the user's OK and check the stills closely.

## Run

`<SKILL_DIR>` is this skill's folder.

Measure first, without making a video:

```bash
uv run <SKILL_DIR>/scripts/eye_contact.py talk.mp4 --ranges 0:05-0:32 --reference 0:00-0:03
```

`looking_away_degrees` is the typical distance from the lens, and only means much with `--reference`. Under about 3 needs no correction. From 3 to 15 usually corrects well. Above about 18, or when the eyelids are clearly lowered, warn the user that it may look sleepy or fake.

Then correct about five seconds and look at the stills before doing the rest:

```bash
uv run <SKILL_DIR>/scripts/eye_contact.py talk.mp4 --ranges 0:05-0:10 --reference 0:00-0:03 \
  --out test.mp4 --compare stills
```

Each picture in `stills` shows the eyes before (top) and after (bottom). Show the user, and run the full ranges once they're happy.

| Option | Use |
|---|---|
| `--ranges` | Parts to correct, separated by commas. Leave out for the whole video |
| `--strength` | 0.9 by default. Lower it, for example to 0.7, if the stare looks fixed |
| `--max-angle` | 22 by default. Eyes further away than this are treated as a deliberate look away |
| `--fade` | Seconds to ease in and out of each range, 0.2 by default |

Start and end ranges on a cut, a blink or a pause when possible.

## Check

Watch the result at full size, and look at frames with blinks, head turns, glasses, hair or hands near the eyes. Check that both eyes point the same way, nothing flickers and the eyelids look natural. Report the parts corrected, `no_face` and `left_alone` frames (both are passed through unchanged), and anything that still looks wrong. If a part looks fake, leave it uncorrected or cover it with B-roll.

It corrects one face, the main one in the frame. Glasses with strong reflections, faces turned well to the side and very small faces give weaker results.
