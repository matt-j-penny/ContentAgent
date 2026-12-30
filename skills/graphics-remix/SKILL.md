---
name: graphics-remix
description: >
  Learn from the motion graphics in any video, from a link or a file on the computer. Explain how a
  graphic works, recreate one graphic, turn every graphic into reusable HyperFrames templates with a
  style guide, or edit the user's own footage with graphics in the same style. Use when the user points
  at a video and wants its graphics studied, recreated, extracted, saved as templates or matched, for
  example "recreate this graphic", "how was this graphic made", "make templates from the graphics in
  this video" or "edit my video with graphics like this one". Templates can be saved to a HyperFrames
  library or the creator's Video Manifest template bank.
metadata:
  version: 2.0.0
  last_updated: 2026-12-30
---

# Graphics remix

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode.

The full pipeline runs: source video, then find the graphics, then templates and a style guide, then save them to the library. If the user gave a new video, it continues: edit the new video with graphics in that style.

```
SKILL = the folder containing this SKILL.md     (scripts live in $SKILL/scripts)
S     = uv run -q $SKILL/scripts/snatch.py      (download, scan, dense frames)
T     = uv run -q $SKILL/scripts/tpl.py         (template contract, instancing, library)
TR    = uv run -q $SKILL/scripts/transcribe.py  (Deepgram word timestamps)
CFG   = ~/.config/graphics-remix/config.json    (older installs: ~/.config/mograph-remix/config.json)
RUN   = ./graphics-remix/<source-video-id>/     (in the current working directory)
```

## 0. Setup gate

An **explain** job skips this step and needs only ffmpeg and uv, plus yt-dlp for a link.

Read `CFG`. If only the older path exists, use that. If neither exists, or the user asks to change setup, follow `references/setup.md` before doing anything else. That step checks the tools and finds the template library, asking only if it cannot tell which one to use. If `CFG` exists and `library.mode` is `library`, run `$T lib-check`; if it is `manifest`, check that its `manifest.json` still exists. If it fails, or the config has the old `library.path` shape, tell the user why and re-run setup's library steps (3–5).

## 1. Work out the job

- **Source** (required): a link or a local video file. If it is missing, ask for it. Use footage the user supplies or can access.
- **Range**: the user may limit the scan, for example "only the first 2 minutes". Pass it on as `--until`.
- **New video** (optional): a local file path or a URL, the footage to edit.

Then pick the job:

| Job | When | Do |
|---|---|---|
| **Explain** | They want to know how a graphic works | Sections 1–4 of `references/extract.md`, then answer from `analysis.md`. Build nothing |
| **One graphic** | They point at one graphic or a moment | Section 2 for that graphic only. With a timecode, skip the sparse scan. Save it only if they want to reuse it. For their own version, fill it with their content and brand |
| **Extract** | They want the graphics or the style | Sections 2–3, then 5 |
| **Remix** | They also gave a new video | Sections 2–5 |

If HyperFrames can't run, build with another motion tool the user has connected, or deliver the analysis and say what is missing. Don't claim a template was built.

## 2. Extract the graphics

Follow `references/extract.md`. It produces:
- `RUN/segments.json`
- per-graphic `RUN/segments/<id>/analysis.md`
- one template per graphic in `RUN/templates/<name>/`, each written to `references/template-contract.md` and verified.

## 3. Style guide and saving

1. Write `RUN/STYLE.md` with the source's graphic language:
   - **Palette**: hex values with roles, such as background, ink, accent, chip and card.
   - **Type**: each font with its role, weight and size range, and how the fonts pair (for example "bold serif headline + handwritten accent").
   - **Shape language**: radii, shadows, strokes, textures and recurring backgrounds (for example "cream background + soft grey swoosh").
   - **Motion language**:
     - entrance types and their durations and eases
     - word-by-word or letter reveals
     - stagger values
     - exit style
     - whether graphics sit behind the subject
   - **Layout habits**: where overlays sit, how much of the frame they use, and full-screen versus overlay.
   - **Pacing**: graphics per minute over the scanned range, average on-screen time, and the ratio of overlay to full-screen graphics.
   - **Template index**: paste the output of `$T catalog RUN/templates`, which lists each template's `useWhen` moments, description and limits from its `template.json`.

   The edit step uses this file to build *new* graphics that feel like the source, so be concrete.
2. Save the templates according to `CFG.library.mode`:
   - **`library`**: for each template, run:
     ```bash
     $T lib-add RUN/templates/<name> --meta '<json>'
     ```
     Fill the meta as follows:
     - `id`: `<name>-<source-video-id>`
     - `name`: `"MG: <Readable Name>"`
     - `desc`: one sentence ending "Recreated from <title> — <channel>."
     - `features`: a list of 3–5 short tags

     The duration, overlay or standalone mode, and when-to-use come from the template's `template.json`.

     Running it again with the same id replaces the old entry. `lib-add` refuses to save if `lib-check` would fail. It writes the template to `CFG.library.templates`, adds the entry to every gallery in `CFG.library.galleries`, and updates `templates.json` when it exists.

     After the last `lib-add`, verify the save. For each gallery with a `url`, open it in the browser and use `find` to confirm every new template name is on the page. Scroll to one card and screenshot it to check that the preview plays. If a name is missing, fix it before telling the user the templates are saved.
   - **`manifest`**: for each template, run:
     ```bash
     $T bank-add RUN/templates/<name> <CFG.library.manifest> --meta '{"id": "<name>-<source-video-id>", "name": "<Readable Name>", "source": "<url or file name>"}'
     ```
     Add `category`, `layouts` (`full`, `split`, …, matching the manifest's layout library) and `profiles` when they're clear from the source. The duration, variables and when-to-use come from `template.json`. Running it again with the same id replaces that extracted template; it never replaces a starter or creator template. Then run `video-manifest`'s `manifest.py render` on the manifest folder and open `manifest.html` to check the new templates preview in the bank.

     If the source's style should shape the creator's own graphics, offer to merge `STYLE.md` into the manifest's `motionGraphics` (and brand fonts or colours only if the user asks). Skip any path listed in `_locked`, show the changes first, and write them only after the user agrees.
   - **`session`**: leave the templates in `RUN/templates/` and save nothing else.

For an **extract** job, finish here and go to section 5.

## 4. Remix: edit the new video

Follow `references/edit.md`: get the footage, transcribe it, plan the graphics, wait for the user to approve the plan, build, verify, then preview. Render only after an explicit yes.

## 5. Finish

Write `RUN/INDEX.md`. It lists:
- the source title and its URL or file name
- the templates in a table with id, source timecode (a `&t=` link for YouTube), kind, variables, path, check status and library id
- for a remix, the edit project path and render path.

Tell the user, in at most four lines:
- how many graphics were found
- where the templates went: the templates folder and each gallery (with its URL), the Video Manifest's template bank, or "this session only"
- for a remix, how to preview the edit (`cd RUN/edit && npx hyperframes preview`)
- what is left to do, such as placeholder photos to swap in.

`RUN/source.mp4` and `RUN/scan/frames/` are large. Offer to delete them, but never delete them without asking.

## Rules

- Recreate the **design**, never the source's content. Do not copy logos, faces, footage or photos. Placeholders go in `assets/`, exposed as variables.
- Recreate faithfully and do not reinterpret: layout, type, colour and motion timing should match the reference frames.
- Never render a template or the edit without the user saying so. Previews and snapshots are fine.
