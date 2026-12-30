---
name: full-edit
description: "End-to-end edit of raw talking-head or narrated footage: rough cut (silences and bad takes), level the voice, then plan and build motion graphics, punch-in zooms and captions across the whole video in the creator's style, render it, and verify there are no dead stretches. Follows the creator's Video Manifest. Use when the user says '/full-edit', 'edit this video', 'do the full edit', 'raw footage to finished video', or wants graphics and zooms added throughout a talking-head video. Also use it to add captions, highlighted words or an SRT to a video."
metadata:
  version: 1.1.0
  last_updated: 2026-12-30
---

# Full edit

**Only want captions?** Follow [references/captions.md](references/captions.md) and stop there.

Raw clip in, finished video out. Two phases: cut it, then cover it in motion graphics that are actually rendered and placed, not just planned. Brand-matched, fast-moving, never a dead stretch, with enough plain talking-head left that it reads clean rather than noisy.

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Never overwrite source media or an existing edit.

## Requirements

ffmpeg and ffprobe, Python 3, `DEEPGRAM_API_KEY` for transcription (see `rough-cut`), and a way to build motion graphics: the Video Manifest's template bank, `graphics-remix` templates, HyperFrames or Remotion (Node.js), or another motion tool the host actually has. Face-centred zooms use `face-tracking` (OpenCV). If something is missing, say what and how to install it; never ask for API keys in chat.

## Settings come from the Video Manifest

Read `contentagent/video-manifest/manifest.json` (or the one the user names) and resolve the profile for this video with `video-manifest` (for example `shorts` or `youtube`). It supplies everything this skill would otherwise ask:

| Need | Manifest field |
|---|---|
| Canvas | profile `aspect` |
| Cut tightness | `pacing` (`silenceKeptMs`, `retakes`, `breaths`) |
| Graphic density and gaps | `motionGraphics.frequency` (`perMin`, `maxGapSec`), `pacing.maxStaticSec` |
| Look and motion | `brand`, `motionGraphics` (style, motion, vocabulary, triggers, placement, never) |
| Allowed layouts | `layouts.library`, `layouts.safeZones` |
| Zooms | `pacing.punchIn`, `camera.maxDigitalZoom` |
| Captions | `captions` |
| Plain stretches | `pacing.letItBreathe`, `structure` |
| Workflow rules | `workflow` (`order`, `decideAlone`, `mustAsk`, `qa`) |

No manifest: offer `video-manifest` (its interview works without any video). If the user would rather not, ask these in one batch, each with its default, and save the answers as `edit-settings.md` in the job folder so the next edit reuses them: canvas (9:16), brand colours and fonts or a brand file (no invented palette), cut aggressiveness (aggressive 0.3s, moderate 0.4s, light 0.6s gap; moderate), graphic density (dense: 1–2 per 15–20s; moderate: half that; sparse: only the strongest moments), allowed layouts (`full-screen`, `overlay`, `split`; all), and sections to keep plain (none).

The user's current request overrides the manifest for this run only. Once the settings are in hand, run the whole edit without stopping for approval, except where the manifest's `workflow.mustAsk` says to ask.

## Job folder

Make a new folder next to the source, for example `<source name> edit/`, and keep everything there: transcripts, `beats.json`, graphics, plans and renders. If the source belongs to a Content OS idea or a local idea folder, note the job folder path there only if the user asks.

## Phase 1: Rough cut

1. Transcribe the raw source with `rough-cut`'s transcription steps (word-level, Deepgram by default).
2. `rough-cut` with the manifest's pacing or the chosen gap threshold: silences and bad takes out, one combined keep-list, cut once with ffmpeg into `cut.mp4`. If the user wants to finish in Premiere Pro or DaVinci Resolve, build the cut there from the same keep-list with `premiere-pro` or `davinci-resolve` (see **Finishing in an editor** below). If they also want an editable CapCut draft of the cut, `capcut-editor` can create one; the graphics below still go into the rendered file, because the CapCut integration doesn't place overlays yet.
3. Measure the cut with step 1 of `audio-design`'s voice levelling. If its loudness range or level is off the manifest's `audio.dialogue` target, level it into `cut-leveled.mp4` and use that from here on.
4. Transcribe the cut again. Every timestamp from here on is on the edited timeline.

Don't skip or shorten this phase: graphics timed against uncut footage drift as soon as the cuts change.

## Phase 2: Plan the beats

Read the cut's transcript as an arc. Summarise the throughline in one sentence, then go sentence by sentence and mark the moments worth showing. A beat needs a **showable**: a number, name, product, claim, before/after, list, or a real shift in energy (a punchline, a reaction, a reveal). A sentence with no showable rarely earns one. Never invent a showable to hit a quota.

Write `beats.json`:

```json
{
  "arc": "one-sentence throughline",
  "beats": [
    {"id": "b01", "start": 0.0, "end": 3.7, "role": "hook", "line": "most people don't know this costs literally $0",
     "reason": "cold open claim that earns the next 20s", "action": "zoom", "keyword": "$0"},
    {"id": "b02", "start": 12.0, "end": 18.4, "role": "evidence", "line": "we cut render time from 40 minutes to 90 seconds",
     "reason": "a concrete stat worth putting on screen", "action": "graphic", "layout": "overlay", "template": "stat-callout", "keyword": "90 seconds"}
  ]
}
```

- `role`: one of `hook`, `promise`, `setup`, `point`, `evidence`, `demo`, `payoff`, `punchline`, `transition`, `aside`. Flag the hook and the punchline; they're usually the two strongest beats.
- `action`: `graphic` (a real showable worth rendering), `zoom` (emphasis, a reaction or a reveal), `caption-emphasis` (a word to highlight in the captions), or `none`.
- `layout` (graphics only): `full-screen` (covers the footage: stat reveal, title card, section break), `overlay` (transparent, over the visible footage: lower-third, callout), or `split` (footage docked to part of the frame while a moving graphic fills the rest).
- `template`: the manifest template bank entry or `graphics-remix` template it uses, chosen by the manifest's `motionGraphics.triggers` and each template's `use`, or `new`.
- `reason` is never blank: it's what lets the plan be checked.

Density: follow `motionGraphics.frequency`. Don't cluster beats within about 2 seconds of each other, leave the plain sections alone, and keep real stretches of plain talking-head. Show the user the plan as one short table (id, time, role, action, what's shown) and carry on.

## Phase 3: Build

### Graphics

Build each `graphic` beat at the canvas size, matched to the brand and the manifest's motion language: quick in and out, nothing static for longer than `pacing.maxStaticSec` (about 4–5 seconds when unset), elements landing on the spoken word (`motionGraphics.sync`).

1. **Reuse first.** Fill a manifest template bank entry (`templates[]`, HTML with `[data-var]` slots) or a `graphics-remix` template with this beat's values. Use `graphics-remix` to recreate a style the user points at. Author a new graphic in the manifest's `motionGraphics.build.preferred` tool (HyperFrames, Remotion, or another available motion tool) only when nothing fits.
2. **Real assets.** When a beat names a tool, product or place, use its real logo or image, found through web search or supplied by the user, not generated. Numbers and stats come only from what is said in the video.
3. **Render by layout:**
   - `full-screen`: an opaque MP4 for the beat's duration.
   - `overlay`: a clip with real transparency (ProRes 4444 `.mov`, QuickTime Animation or PNG-in-MOV), transparent everywhere except the graphic, placed clear of the face and inside `layouts.safeZones`.
   - `split`: render the whole split scene in the motion tool with the matching span of `cut.mp4` as an input, docked into its rect (for example the lower half for a `stacked` layout), as one full-screen clip. Check in the rendered frames that the footage and the graphic line up.
4. Look at a frame from every rendered graphic before placing it: brand colours and fonts right, text readable, nothing cut off.

### Zooms

For each `zoom` beat, find the face on the cut video with `face-tracking` (`detect.py cut.mp4 --start <beat start> --end <beat end> --interval 0.5 --out face-bNN.json`) and use the median `cx`/`cy`. Skip face-centring when there's no face (B-roll, a screen recording) and zoom on the centre. Use a scale from `pacing.punchIn.levels` (115% by default) and never above `camera.maxDigitalZoom`. Don't zoom during a graphic that covers the footage.

### Composite

`<SKILL_DIR>` is this skill's folder. Write `composite.json` in the job folder; paths are relative to it and times are seconds on the edited timeline:

```json
{"video": "cut-leveled.mp4", "maxZoom": 1.5,
 "zooms": [{"start": 0.0, "end": 3.7, "scale": 1.15, "cx": 0.51, "cy": 0.38}],
 "graphics": [{"file": "graphics/b02.mov", "at": 11.9}, {"file": "graphics/b05.mp4", "at": 40.2, "duration": 3.5}]}
```

```bash
python3 <SKILL_DIR>/scripts/composite.py composite.json --out graphics-pass.mp4
```

Zooms ease in and out over `ramp` seconds (default 0.25) and must not overlap. Graphics are layered in list order, keep the video's own audio (a graphic's audio is not used) and must match the canvas aspect. Output must not already exist.

### Finishing in an editor

When the user edits in Premiere Pro or DaVinci Resolve, skip `composite.py` and place the same pieces in their timeline with `premiere-pro` or `davinci-resolve`: each rendered graphic at its `at` time on a track above the footage, each zoom as scale and position keyframes at the face centre, and captions as an SRT or a transparent caption track. Add to the timeline rather than rebuilding it, and read it back after each batch. Phase 4 then runs on the editor's export.

### Captions and sound

- If `captions.enabled` is true for this profile, follow [references/captions.md](references/captions.md) on the composited video, with a fresh transcript of it (or the cut's transcript, which is the same timeline) and pass the beats' `keyword`s to `--keywords`.
- If the manifest calls for music or sound effects and the user has supplied the files, use `audio-design` last. Don't add unlicensed music.

## Phase 4: Verify

Don't report the edit done until this passes.

1. Make contact sheets of the final render every 2 seconds: `ffmpeg -i final.mp4 -vf "fps=1/2,scale=320:-1,tile=5x4" sheet-%02d.png`, and read every sheet.
2. Flag any stretch longer than `motionGraphics.frequency.maxGapSec` (or `pacing.maxStaticSec` for short form) with no graphic, zoom or caption change. Add a beat there if the content has a showable; otherwise leave it and say why.
3. Check the whole video: brand consistent across every graphic, nothing covering the face or sitting in a safe zone, nothing overlapping or cluttered, `split` footage filling its rect exactly, captions in sync, audio in sync and level.
4. Run `quality-control` on the final file. It measures the sound and format and finds leftover takes, black frames and spelling mistakes.
5. Fix and re-render to a new file until it's clean.

Then tell the user the final file path, how many graphics and zooms were placed, anything you couldn't build (missing logos, a template that didn't fit) and any placeholder assets they need to swap in. If the video belongs to a Content OS idea and its production checklist has an editing item, tick it with `set_idea_checklist_item`.

## Common mistakes

1. Skipping the rough cut, or placing graphics from the raw footage's transcript.
2. Every beat becoming a graphic. Keep plain talking-head stretches.
3. `overlay` graphics rendered without transparency: they cover the footage.
4. A `split` scene whose docked footage doesn't match its cutout.
5. Graphics built in a generic look instead of the creator's brand and motion language.
6. Invented stats, or AI-generated logos for real products.
7. Reporting done before the verification pass is clean.
