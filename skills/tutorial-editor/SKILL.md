---
name: tutorial-editor
description: Plan, record or edit a tutorial, demo or other screen-share video, including an automatic walkthrough edit (sync webcam to screen, picture-in-picture, zooms on clicks, full-screen speaker when talking to camera). Use for software demos, tutorials, screen recordings and webcam-over-screen clips.
---

# Tutorial editor

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Use the current outline and the creator's video-manifest profile where available. Identify the demonstration, target app or display, audio, webcam, aspect ratio and whether the user wants a recording, an edited existing recording, or only a plan. Preserve private windows and notifications; do not start a recording without the user asking for one.

## Record

Use an available host screen-recording tool or the user's installed recorder. Check its actual capabilities and required permissions; do not claim an integration exists when it is unavailable. If the recorder needs interactive display selection, let the user select the intended screen or window. Check microphone and system-audio choices, then record only the requested content. If recording cannot be controlled from the host, provide a concise capture plan and let the user record manually.

## Edit

For proposed camera-versus-screen layouts, use `gaze-analysis` when available. Its head-orientation measurement is only supporting evidence; it does not establish eye gaze.

If the user has Matt's Recordly installed with its `matts-editor` CLI, discover the CLI with `command -v matts-editor`, or use the packaged launcher in the app if present. Inspect `--help` and `app capabilities --json` for the installed version before using commands. Its documented features include opening a recording, previewing, suggesting or applying zooms, captions, project save and export. The exact command schemas come from the running app, and the CLI needs an available editor instance. Do not imply ordinary Recordly installations include this fork's CLI.

## Auto-edit a walkthrough (webcam + screen)

The full pass the user would otherwise do by hand: sync, picture-in-picture, zooms on what's being clicked, and full-screen speaker when they talk to camera. Works in any connected editor that can sync clips, crop/position a PIP and keyframe scale and position (Videro does all of these).

1. **Sync.** Line the screen recording up with the webcam using their shared audio (the editor's sync tool, e.g. Videro `sync_clips`; otherwise cross-correlate the two audio tracks with ffmpeg). Check one clap or hard consonant by eye.
2. **Layout.** Screen full-frame with the webcam as a cropped square PIP in the corner the manifest names (default bottom right), clear of what's being shown on screen.
3. **Zooms.** Find where the screen changes:
   ```bash
   python3 <SKILL_DIR>/scripts/activity.py screen.mp4 --out zooms.json
   ```
   Each suggestion has a time range, a box (0-1 of the frame) and a zoom level. Use it with the transcript ("click here", "this button", "as you can see") and drop suggestions that aren't worth a zoom (notifications, video playing in a window). If the recorder logged cursor or click positions, prefer those. Ease in about 0.5 s, hold while the action happens, ease out before the next one; never zoom over the webcam PIP.
4. **Talking-head moments.** Use `gaze-analysis` to find sections where the speaker addresses the camera and nothing is happening on screen; switch those to the speaker full-screen, cutting on a sentence boundary.
5. **Check.** Watch every zoom and every layout switch; report the timeline changes and anything left for the user to decide.

For another editor, use only the connected tools it actually exposes. Preserve the source and existing project; prefer a new project or copy when editing. Use the current user preferences and video-manifest profile for framing, zoom, captions and audio, then verify timing and output visually. If no compatible editor is available, return a timestamped edit plan with the missing capability explained.
