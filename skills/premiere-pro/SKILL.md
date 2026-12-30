---
name: premiere-pro
description: Connect an AI app to Adobe Premiere Pro and edit the open project. Installs the Premiere Pro bridge (an MCP server plus a Premiere panel), then cuts a rough-cut keep-list into a sequence, imports captions, places graphics and audio, adds markers and exports, checking each change by reading the timeline back. Use when the user wants to edit in Premiere Pro, get a rough cut, captions or graphics into Premiere, connect Claude or ChatGPT to Premiere, or export from Premiere.
metadata:
  version: 1.0.0
  last_updated: 2026-12-30
---

# Premiere Pro

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Read the matching Video Manifest profile when there is one, for canvas, pacing, captions and export targets.

The connection is the [Premiere Pro Bridge](https://github.com/matt-j-penny/premiere-pro-bridge): one-command packaging of the open-source `premiere-pro-mcp` server (MIT). The server writes small script jobs that a panel inside Premiere runs through Premiere's own scripting API, then returns the result. It doesn't edit `.prproj` files directly or control the screen, and it works with any MCP client.

## Connect

First check whether the host already has `premiere-pro` tools. If it does, run `verify_premiere_connection` (read-only, no changes). If that passes, skip setup.

Otherwise, with the user's go-ahead (it installs software, a Premiere panel and AI-app config). Needs Premiere Pro 2020 or later and Node.js 20.19 or later (22 or 24 recommended); ffmpeg is optional and enables `detect_silence`, `trim_clip` and `slip_edit`.

macOS:

```bash
git clone https://github.com/matt-j-penny/premiere-pro-bridge.git ~/.contentagent-tools/premiere-pro-bridge
cd ~/.contentagent-tools/premiere-pro-bridge && ./setup.sh
```

`setup.sh` builds the server, installs the panel, turns on Adobe's CEP debug mode (needed for unsigned panels), registers `premiere-pro` with Claude Code and Claude Desktop (backing up the Desktop config) and runs a health check.

Windows or another MCP client (ChatGPT desktop, Cursor, Codex, VS Code):

```bash
npm ci && npm run build
node dist/index.js --install-cep
node dist/index.js --print-client-config claude   # or cursor | vscode | codex
```

Add the printed config to the client's MCP settings.

Then the user fully quits and reopens Premiere, opens a project, opens **Window → Extensions → MCP for Adobe Premiere Pro** (it should say Running), restarts their AI app, and you run `verify_premiere_connection`. If it fails: `node dist/index.js --doctor` checks the install without reading the project; `--diagnose-cep` checks the panel. To update later: quit Premiere, `git pull`, `./setup.sh`.

The bridge has over 400 tools. Use `get_capabilities` with a `tool_query` (for example "captions", "markers", "export") to find the right one for a task, and use only tools the current session actually lists. Many tools are marked experimental because they use Premiere's undocumented QE API; their receipts say whether the result was verified.

## Before any edit

1. Ask the user to work on a copy of the project the first time, before letting it edit real work.
2. Read the state: `get_project_info`, `get_active_sequence`, `get_timeline_summary`.
3. Before a risky or multi-step change, run `create_sequence_checkpoint`. It clones the sequence as a named checkpoint and leaves the original active.
4. Tell the user what will change. Never delete or overwrite their sequences, media or project file. Save with `save_project` only when they ask.

## Rough cut into a sequence

Make the keep-list with `rough-cut` (word timings, then silences and bad takes out). Then:

1. `import_media` the source and `create_sequence_from_clips` with it, so the sequence matches the footage.
2. `create_sequence_checkpoint`.
3. Remove each cut range **from the end of the video backwards**, so earlier times don't shift: `set_sequence_in_out_points` to the range, then `extract_selection` (removes it and closes the gap on every targeted, unlocked track).
4. Read the timeline back with `get_timeline_summary` and check the total duration matches the keep-list. Spot-check joins with `export_sequence_review_frames`.

## Captions, graphics, audio and markers

- **Captions**: make an SRT with `full-edit`'s [captions guide](../full-edit/references/captions.md), then `create_caption_track` (import). For the styled, word-highlighted look, place the `--overlay-out` caption track at 0:00 above the footage instead.
- **Graphics**: render them with `full-edit`, `graphics-remix` or `video-toolbox` as transparent `.mov` files at the sequence size, `import_media`, then `overwrite_clip` onto an empty video track above the footage at the beat time. `add_title` fills Premiere's stock Essential Graphics titles; `import_mogrt` places a `.mogrt` with its text set and read back.
- **Zooms**: `add_keyframe` on Motion → Scale (and Position, in normalized 0–1 coordinates), using the Video Manifest's `pacing.punchIn` levels.
- **Audio**: supplied music and effects (planned with `audio-design`) on their own audio tracks; `add_audio_keyframes` for fades and ducking. `analyze_loudness` measures a file; it doesn't change it.
- **Markers**: `add_markers_batch` for chapters, review notes or beats.

## Export

Export only when the user asks. `export_sequence` renders the active sequence with a Media Encoder preset whose extension matches the output file. Render to a new file name. Then check the file with `ffprobe` (resolution, frame rate, duration) and run `quality-control` on it.

## Verify

Every tool returns a receipt. Treat `committed_unverified` as unconfirmed: read the timeline back before building on it. If something fails, report what succeeded and what didn't, and point the user to the checkpoint sequence to roll back to.
