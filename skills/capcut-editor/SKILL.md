---
name: capcut-editor
description: Connect to the CapCut desktop app. Create a new editable CapCut draft from a rough-cut keep-list, add overlays, text, audio, transforms and keyframes to an existing draft, and (on macOS) drive the open editor live to seek, split, trim, check the timeline and export. Use when the user wants to edit in CapCut, get a rough cut or graphics into a CapCut draft, or export from CapCut.
metadata:
  version: 2.0.0
  last_updated: 2026-12-30
---

# CapCut editor

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. The bridge works on the creator's local CapCut drafts; nothing is published or saved into Content OS.

CapCut has no API, so the bridge works two ways:

- **File lane** (macOS and Windows): reads and writes CapCut's draft JSON directly. It creates new drafts from a keep-list and adds to existing ones. CapCut must be closed while it writes, because CapCut rewrites its draft list on quit and would overwrite the change.
- **Live lane** (macOS only): finds CapCut's controls in the accessibility tree and clicks them in the open editor, with no restart. These are undocumented internal test hooks, so re-check them with `dump` after a CapCut update.

Requirements: CapCut desktop, `uv`, Python 3.10+, `ffmpeg` and `ffprobe`. `uv run` installs the macOS accessibility dependencies itself. The live lane needs Accessibility permission for the terminal or app running the agent. The draft format was validated on CapCut 8.9.0 on macOS; Windows support is untested on real hardware.

`<SKILL_DIR>` is this skill's installed folder, for example `~/.contentagent/skills/capcut-editor`. Run every command as:

```bash
uv run <SKILL_DIR>/scripts/capcut-bridge.py <command> ...
```

Run it with no arguments for the full command list.

## First time on a machine

Make and save one short draft in CapCut, quit it, then run `doctor`. It checks ffmpeg, the drafts folder, the draft file format and write access, writes `capcut-doctor-report.txt`, and prints the fix for anything that fails (`CAPCUT_DRAFTS`, `CAPCUT_EXE`, `CAPCUT_DRAFT_FILE`, `CAPCUT_FORCE_QUIT`). `doctor --live` also round-trips a test draft through CapCut and asks the user to confirm what CapCut shows; run it only with the user present. If drafts aren't JSON, that CapCut version encrypts them and the file lane can't work with it.

## Create a draft from a rough cut

Use `rough-cut` to build the keep-list, following the matching Video Manifest profile if there is one. From the project folder create:

```
projects/<job>/raw/<source-file>
projects/<job>/transcript/cuts.json
```

`cuts.json` holds `fps` and ordered, non-overlapping keep `segments` (`start`, `end`, `clip`); see [references/input-contract.md](references/input-contract.md). One source clip per draft; the canvas matches the source. Set `CONTENTAGENT_PROJECT_ROOT` only when the project folder isn't the current directory.

```bash
uv run <SKILL_DIR>/scripts/capcut-bridge.py replay <job> --name <new-draft-name> --check
uv run <SKILL_DIR>/scripts/capcut-bridge.py replay <job> --name <new-draft-name>
```

`--check` validates without touching CapCut. Creating refuses while CapCut is open and refuses an existing draft name. The source is hardlinked (or copied) into the draft's `Resources/` folder, because CapCut's macOS sandbox can only read `~/Movies`.

## Add to an existing draft

| Command | What it adds or changes |
|---|---|
| `add-overlay <draft> <file> --at <s> [--layer N] [--dur <s>] [--src <s>] [--mute]` | A video or image on an overlay track. Use a transparent `.mov` for graphics that sit over the footage. |
| `add-text <draft> "<text>" --at <s> [--dur <s>]` | A native CapCut text clip, from the bundled text stubs in `scripts/capcut-templates/`. |
| `add-audio <draft> <file> --at <s>` | Voiceover, music or a sound effect on an audio track. |
| `graphics <draft> <job>` | Every rendered graphic in `projects/<job>/graphics-plan.json` (see the input contract). |
| `transform <draft> --track main\|text\|overlay --index N [--scale --x --y --rotate --opacity]` | Position, size, rotation or opacity of one clip. |
| `keyframe <draft> --track … --index N --at <s> [--scale --x --y --rotate --opacity]` / `clear-keyframes` | Animated punch-ins and moves. |
| `remove <draft> --track … --index N` | Removes one clip. |

Rules for every existing-draft edit:

1. Read the draft first (`state --draft <name>`; it works with CapCut closed too, and `ls` lists the drafts) and tell the user what will change.
2. These edits refuse while CapCut is open. Ask the user to save in CapCut, then pass `--close-capcut`, which closes CapCut, writes, and reopens it. Never pass it without the user's go-ahead: unsaved work in CapCut would be lost.
3. Each edit first copies the draft's timeline to `~/.contentagent-capcut-backups/<draft>/` (`CONTENTAGENT_CAPCUT_BACKUPS` overrides). Tell the user where the backup is. To undo an edit, close CapCut and copy the backup's contents back into the draft folder. A draft with more than one timeline is refused, because the edit would keep only one.
4. Once the user has edited a draft by hand, only **add** to it. Never run `replay` on it again: that rebuilds the draft and wipes their edits.

Graphics, captions and zooms come from other skills: render captions with `full-edit`'s [captions guide](../full-edit/references/captions.md) (`--overlay-out`) and place that transparent track at 0 with `add-overlay`, or use `add-text` for native editable text. Render graphics from `full-edit`, `graphics-remix` or `video-toolbox` as transparent `.mov` files and place them with `add-overlay` or `graphics`. Punch-in zooms are `keyframe` on the main track, using the Video Manifest's `pacing.punchIn` levels.

## Drive the open editor (macOS)

`open <draft>`, `seek <s>`, `select <i>`, `split [s]`, `delete <i>`, `trim-left`, `trim-right`, `undo`, `redo`, `marker`, `zoomfit`, `save`, `play`, `playhead`, `clips`, `state` (a JSON timeline snapshot) and `shot` (a window screenshot for checking the result). `dump`, `click`, `clickxy` and `key` are low-level fallbacks for when a control has moved.

`export [--to <dir>]` drives CapCut's export dialog and checks the file appears. Export only when the user asks. It clears CapCut's post-export share screen automatically; never click through that screen, because it publishes.

## Verify

After any change, open the draft (or use `state` and `shot`) and check the sequence, cut points, audio sync, overlay placement and source media. If a command fails, report what succeeded and what didn't, keep the backup, and don't retry blindly. A working run proves this CapCut version, not every version.
