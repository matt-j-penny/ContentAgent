---
name: davinci-resolve
description: Connect an AI app to DaVinci Resolve and edit there. Installs the Resolve MCP server, builds a project at the right frame rate, turns a rough-cut keep-list into a timeline, adds graphics, audio and markers, and renders a delivery file checked with ffprobe. Use when the user wants to edit in DaVinci Resolve, get a rough cut or graphics into Resolve, connect Claude or ChatGPT to Resolve, or render from Resolve.
metadata:
  version: 1.0.0
  last_updated: 2026-12-30
---

# DaVinci Resolve

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Read the matching Video Manifest profile when there is one, for frame rate, canvas, loudness and export targets.

The connection is the open-source [davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) server (MIT), which drives Resolve through Blackmagic's own scripting API. It works with any MCP client. External scripting is a Resolve **Studio** feature; the free edition needs the server's in-app bridge script, which the server uses automatically when external scripting is unavailable.

## Connect

First check whether the host already has `davinci-resolve` tools. If it does, ask Resolve for its version; if that works, skip setup. A tool list alone isn't proof of a working connection.

Otherwise, with the user's go-ahead (it installs software and edits AI-app config files):

```bash
bash <SKILL_DIR>/scripts/setup-resolve.sh
```

It clones the server at a pinned, tested version into `~/.contentagent-tools/davinci-resolve-mcp`, builds its Python environment, registers it with Claude Code and Claude Desktop when they're installed (backing up the Desktop config first), and prints the config to paste into any other MCP client. Runs on macOS, Linux and Windows (from Git Bash); not WSL2. The user then restarts their AI app and opens Resolve.

If the tools report a connection error:

1. Check Resolve is running with a project open, and that Preferences → System → General → External scripting is **Local** (the default).
2. Some machines refuse `localhost` but accept the machine's own network IP. Set `RESOLVE_SCRIPT_HOST` to that IP in the server's `env` (`ipconfig getifaddr en0` on macOS), then restart the AI app.
3. The server's own diagnostics have reported false failures. Before quitting and reopening Resolve, test the raw API with the server's Python (`<install>/venv/bin/python`, with the `RESOLVE_SCRIPT_API`, `RESOLVE_SCRIPT_LIB` and `PYTHONPATH` values from its config): `import DaVinciResolveScript as dvr; print(dvr.scriptapp("Resolve").GetProjectManager().GetProjectListInCurrentFolder())`. If that works, the connection is fine.

## Set up a project at the right frame rate

Resolve's API can't set the **playback** frame rate, and a new project plays at 24 fps. A 30 fps timeline in a default project plays back at 24 and the audio comes out chopped. So never start a video project with a plain create:

1. `ffprobe` the source for frame rate, resolution and rotation.
2. Import the matching template from `<SKILL_DIR>/assets/templates/` with `project_manager` → `safe_project_import` and a new project name, then load it: `1080p30.drp` (30 fps) or `1080p2997.drp` (29.97). At exactly 24 fps a normal new project is fine.
3. For any other rate, make a template: `python3 <SKILL_DIR>/scripts/mint-template.py <SKILL_DIR>/assets/templates/1080p30.drp <fps> <out.drp>` (Python 3.14+, or `pip install zstandard`).
4. Read back both `timelineFrameRate` and `timelinePlaybackFrameRate` before building anything. Resolution can be set through the API afterwards.

Never import over or rename an existing project; use a new project name.

## Build the rough-cut timeline

Make the keep-list with `rough-cut` (word timings, then silences and bad takes out) and save it as `cuts.json` next to the transcript before touching Resolve, so the plan survives on its own. Then:

1. `media_storage` → `import_to_pool` with the source file. Keep the clip id it returns.
2. `media_pool` → `create_timeline_from_clips` with a new timeline name and `clip_infos`: one `{clip_id, start_frame, end_frame, record_frame}` per keep range. `start_frame` and `end_frame` are positions in the source (seconds × fps, rounded); `record_frame` is where the range lands on the timeline, the total length of the ranges before it.
3. Read the timeline back with `timeline` and compare the clip count and total length with the keep-list. The server's own notes disagree on whether the end frame is included, so if every clip is one frame short or overlaps the next, adjust `end_frame` by one and rebuild on a new timeline.
4. `project_manager` → `save`.

Each range is its own trimmable clip. Cut points are rounded from word timings, so check the joins by eye and ear and nudge any that clip a word.

## Add to the edit

Read the timeline first and tell the user what will change. Add, don't rebuild: if the user has already worked on a timeline, never replace it; make a new timeline or add tracks.

- **Graphics**: render them with `full-edit`, `graphics-remix` or `video-toolbox` as transparent `.mov` files (ProRes 4444 or QuickTime Animation) at the timeline's size, import them, and place them on a video track above the footage at their beat times.
- **Captions**: make an SRT with `full-edit`'s [captions guide](../full-edit/references/captions.md) and import it as a subtitle track, or, for the styled look, place the `--overlay-out` caption track at the timeline start above the footage.
- **Audio**: music and sound effects the user supplied, through `audio-design` for the plan, on their own audio tracks. Check levels on the export.
- **Markers**: chapter points, review notes or beat markers from a plan.

Use only operations the connected server actually exposes. Some Resolve objects answer `hasattr` for any name; call the method and check the result instead.

## Render

Render only when the user asks. Read [references/export.md](references/export.md) before scripting a render: `VideoQuality` is a menu index, not a bitrate, and `MultiPassEncode` is the real quality setting. Use `SelectAllFrames`, match the timeline's resolution and frame rate, and render to a new file name. Multi-pass renders look frozen for minutes; poll `GetRenderJobStatus` instead of watching the file size.

Then check the file, not the settings: `ffprobe` for resolution, frame rate, duration and bitrate, then run `quality-control` on it.

## Verify

After each change, read the timeline back (clips, tracks, markers) and grab a frame or two to check placement. If a call fails, report what succeeded and what didn't; don't loop on restarting Resolve.
