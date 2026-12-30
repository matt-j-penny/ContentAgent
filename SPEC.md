# ContentAgent spec

A public, installable set of content-creation skills for YouTube and Instagram creators. Content OS is the default; users who decline to connect can work from local files. vidIQ is optional but improves research and analysis.

## Where it runs

Any AI app on the user's own machine that supports skills and MCP: Claude Desktop, Claude Code, ChatGPT desktop, Codex, Cursor and similar.

- Skills use the open Agent Skills format (a folder per skill with a `SKILL.md`), so one copy works across tools.
- An `AGENTS.md` at the root points tools without skill support at the same instructions.
- Each skill must work with only the Content OS MCP connected or in standalone mode after the user declines connection. vidIQ and image generation are used when present and skipped when not.

## Connections

| Connection | Required | How the user connects | Used for |
|---|---|---|---|
| Content OS MCP | Default; optional if declined | API key from the Content OS API page (`cos_…`), added as a bearer token to `https://the-content-os.com/api/mcp` | Profile, style, boards, ideas, scripts, analytics, links |
| vidIQ MCP | No | Sign in to their own vidIQ account | Competitor and niche data, keyword and outlier research, benchmarks |
| Image generation | No | Any image-generation MCP or API key the user already has | Thumbnails, carousel slides, repurposed assets |
| Deepgram | For `video-breakdown` and the editing skills | Their own API key in `DEEPGRAM_API_KEY` | Word-timed transcripts for breakdowns, cuts, captions and chapters |
| Inworld TTS | No | Their own API key in `INWORLD_API_KEY` | The built-in voiceover in `faceless-video`; any other TTS or a recording also works |
| Apify | No | Apify MCP or API key | Downloading Reels and TikToks when yt-dlp is blocked |
| Web search | No | Whatever the host tool provides | Research and fact checks |

## Install and updates

- Users clone the repo to `~/.contentagent` and run `scripts/install.sh`, which links each skill folder into the app's skills folder. A `git pull` updates every skill in place.
- Every skill runs `scripts/update.sh` first (see `knowledge/before-you-start.md`). It pulls at most once a week, tracked by `.last-update-check`, relinks skills, and prints what changed.
- Skills reach shared knowledge through symlinks in `skills/<name>/references/`, so each skill folder is complete on its own once copied with links followed (`cp -RL`, `zip`).

## Data rules

- **Stored in Content OS:** About You profile, style profile, content ideas and their board position, finished scripts, packaging (titles and thumbnails).
- **Kept local and thrown away after use (ephemeral):** research notes, competitor scans, outlines, drafts and analysis working data. When the host tool has file access these go in a local `contentagent-work/` folder that is safe to delete; otherwise they stay in the conversation.
- Only the finished script is saved to a content idea. Research and outlines are never written to Content OS.

## Shared context

Every skill that reads or writes Content OS follows [`knowledge/content-os.md`](knowledge/content-os.md): the boards, what each status means and who moves ideas between them, what each idea field is for and which skill writes it, and the HTML formats the app understands.

In connected mode, skills load two records from Content OS; in standalone mode they use local equivalents:

1. **About You:** business, offer, audience, niche, competitors, platforms. If it's missing, offer `setup` or use available context.
2. **Style profile:** voice, tone, vocabulary, sentence rhythm, hooks they use, phrases to avoid, formatting habits. If it's missing, writing skills offer to run `style` first, or continue with a neutral voice.

## Skills

### setup
First-run onboarding.
- Checks the Content OS connection and which platforms are connected; tells the user how to add vidIQ or image generation if missing.
- Interviews the user to build the About You profile and saves it to Content OS.
- Hands off to `style`.

### content-director
Builds the content strategy and plan: what to post, when, and why, grounded in the user's business and audience. No goal-setting.
- Reads About You, the long- and short-form boards, recent performance and saved inspiration.
- Produces a strategy (content pillars, mix of long and short form, cadence) and a rolling plan.
- Creates, moves and reorders ideas on the Content OS boards directly.
- Routes work to the other skills ("research this", "outline this", "package this").

### researcher
Researches topics, competitors and niche trends.
- Topic ideas, competitor channels and accounts, outlier videos and posts, audience questions, facts and sources for a script.
- Uses vidIQ when connected; otherwise web search and public YouTube/Instagram data.
- Output is ephemeral. It can save a new idea to the board or a reference to Inspiration when the user asks.

### outliner
Turns a topic and research into a strong outline before any script is written.
- Long form: hook/intro, promise, sections with beats, payoff, CTA.
- Short form: hook, open loop, value beats, payoff, CTA.
- Asks the user for their own stories, examples and opinions to include.
- Can map the outline to Content OS storyboard sections and video segments.

### carousel-generator
Create reusable carousel templates, render slides and captions, and optionally make video slides from supplied clips. Supports connected and standalone workflows; rendering requires Node.js and Playwright, and video requires ffmpeg.

### script-writer
Writes the script from an approved outline, in the user's style.
- Long-form and short-form modes. Builds on the existing `shortform-script` and `youtube-intro` skills and the `script-check` agent.
- Short-form hooks draw on the Vault's hooks (`list_vault_hooks`) as patterns.
- Asks the user questions where the outline needs their input instead of inventing it.
- Saves the finished script to the content idea in Content OS.

### style
Builds and maintains the user's style profile.
- Analyses their existing content (YouTube transcripts, Instagram captions, past scripts) and drafts a profile.
- Runs a short interview to fill gaps and confirm it.
- Saves to Content OS; can be updated any time ("I never say 'guys'").

### packager
Plans the title and thumbnail together, since they have to work as a pair.
- Reads the idea or script, generates several packaging concepts (title plus thumbnail idea), and ranks them.
- Calls `titles` and `thumbnails` for each concept and saves the chosen options to the idea's packaging in Content OS.

### titles
Writes and scores titles.
- Uses a knowledge file on what makes a good title (curiosity, clarity, specificity, length, title/thumbnail complementarity, niche patterns from vidIQ outliers).
- Reads the Vault's proven titles (`list_vault_titles`) and hooks (`list_vault_hooks`) as patterns, plus the user's saved title inspiration.
- YouTube titles and Instagram on-screen hooks/captions.

### thumbnails
Designs thumbnail concepts and, if image generation is connected, produces them.
- Uses a knowledge file on what makes a good thumbnail (one focal point, faces and emotion, contrast, minimal text, readable at small size, not repeating the title).
- Outputs a concept brief, and an image when a generator is available. Saves to packaging.

### analyst
Explains how a video is performing and why.
- Compares a video to the user's other videos published in a similar time window: views, view velocity, CTR, impressions, retention and average view percentage, watch time, subscribers gained, and tracked-link clicks.
- Looks for the likely cause (packaging vs. retention vs. topic vs. timing) and suggests fixes.
- Instagram: per-post views, reach, saves, shares and comments where available.

### video-breakdown
Breaks down one short-form video (Reel, TikTok, Short or local file) beat for beat. Built and tested.
- Deepgram nova-3 for word-timed transcript; ffmpeg for scene cuts, flash/fade transitions and frames; the agent views the frames itself. No video model.
- Scripts do the mechanical parts (`prepare.py`: download, transcript, cuts, frames; `timeline.py`: join speech to visual beats and check coverage). The agent describes frames, groups beats, corrects the transcript from captions and writes the structure.
- Output is a local JSON breakdown plus a short summary. Needs a terminal, ffmpeg, yt-dlp and a Deepgram key.
- Used by `researcher` (study outliers), `repurpose` (copy a format) and `analyst` (the user's own shorts).

### repurpose
Turns one piece of content into others.
- Long form into shorts, shorts into carousels (more formats later).
- Each output format has a template describing what a good one looks like.
- Can produce assets: carousel slides and images through any connected image generator.
- New pieces can be added to the short-form board.

## Knowledge files

Shared references the skills read, written once and kept in the repo:

- `knowledge/content-os.md`: how to work with Content OS ideas, statuses, fields and attached records. Written.
- `knowledge/before-you-start.md`: the steps every skill runs first: weekly update check, Content OS connection, reading the profile.
- `knowledge/titles.md`: what makes a good title.
- `knowledge/thumbnails.md`: what makes a good thumbnail.
- `knowledge/hooks.md`: hook patterns for long and short form.
- `knowledge/formats/`: one template per repurposing format (`short-from-long.md`, `carousel.md`).

First versions are written from general best practice; refine them with research on what's working now.

## Build order

1. `setup` and the Content OS changes it depends on (About You, style profile).
2. `style`.
3. `content-director`.
4. `researcher` → `outliner` → `script-writer`.
5. Knowledge files, then `packager`, `titles`, `thumbnails`.
6. `analyst` (after the analytics additions in Content OS).
7. `repurpose`.

## Open questions

- Check each target app's connector settings accepts an `Authorization: Bearer cos_…` header. Desktop apps that run local MCP servers can always use `mcp-remote` or the stdio server; some web connector dialogs only offer OAuth.

## Standalone mode

Follow `knowledge/standalone.md` after the user declines the Content OS connection. Local profiles, ideas, outputs and user inspiration are durable; shared titles and hooks are bundled snapshots. Connected-mode data and operations remain the default. Missing live analytics must be supplied separately or marked unavailable.

## Video editing foundation

`video-manifest` creates a local editing rulebook from project data, video analysis and interviews. It resolves base and format-specific profiles for `rough-cut`, which uses word-timed transcription and an available editor or ffmpeg. `rough-cut` transcribes with Deepgram by default (`references/transcribe.md`) and can stop at the transcript. Editor-specific integrations and broader production workflows require separate implementations and verification.

`capcut-editor` bundles the CapCut bridge. Its file lane (macOS; Windows untested) creates new drafts from a validated keep-list and adds overlays, text, audio, transforms and keyframes to existing drafts. Edits refuse while CapCut is open unless the user has saved and allowed `--close-capcut`, refuse drafts with more than one timeline, and back up the timeline first. Its live lane (macOS) drives the open editor through the accessibility tree, including export. Validated on CapCut 8.9.0; `doctor` checks other versions.

`audio-design` mixes user-supplied music and timed sound effects into a new local video with dialogue-driven ducking. It preserves the source and does not bundle unverified music or sound-effect licences.

`b-roll` searches Pixabay, Pexels and Unsplash with the user's own API keys, then plans and renders full-frame cutaways from those or user-supplied video clips while preserving original audio. It does not claim AI generation or an editable editor timeline.

Additional production skills render source-preserving B-roll and short clips, and mix supplied music and sound effects. Screen-recording and editor-connection discover compatible host tools; their presence alone does not establish a working provider or editor integration.

`full-edit` runs a whole edit from raw footage: `rough-cut`, `audio-design`'s voice levelling, a beat plan, graphics built from the Video Manifest template bank or a motion tool, face-centred punch-in zooms and graphic overlays composited with ffmpeg (`composite.py`), captions (`captions.py`), a contact-sheet check for static stretches, and `quality-control`. It renders a new file, or hands the same pieces to `capcut-editor`, `premiere-pro` or `davinci-resolve` to place in the creator's timeline. `audio-design` measures loudness range and true peak with ffmpeg and evens speech with `speechnorm` before a linear `loudnorm` pass. `captions.py` turns a word-timed transcript into an SRT, burned-in word-highlighted captions or a transparent caption track, styled from the manifest's `captions` and `brand`.

`eye-contact` finds the eyes with MediaPipe, measures each iris from its edge in the picture, and slides it inside the eyelids to where it sits when that eye looks into the lens. Where that is comes from a moment the creator marks as looking at the camera. Blinks, faces it can't find and deliberate looks away pass through, pixels outside the eyes are not altered before encoding, and audio is copied.

`quality-control` measures a finished file (`check.py`: format, loudness, peaks, silence, black, frozen and flash frames, leftover takes from a transcript), then guides a visual and script review against the Video Manifest. It reports and never changes the video.

`premiere-pro` connects through the Premiere Pro Bridge (MCP server and CEP panel, packaging the MIT `premiere-pro-mcp`). `davinci-resolve` installs the MIT `davinci-resolve-mcp` server at a pinned release, creates projects from bundled frame-rate templates (the API cannot set the playback frame rate), and checks renders against the output file.

`faceless-video` takes a topic through research, a script, a voiceover, a Deepgram transcript, a validated shot list and sequential style-referenced images to a Ken Burns render with captions. `graphics-remix` studies the motion graphics in a linked or local video, recreates one or all of them as HyperFrames templates with a style guide, saves them to a HyperFrames library or the Video Manifest's template bank (`tpl.py bank-add`, never replacing creator templates), and can edit new footage in that style. `yt-description` writes a long-form description from the channel's latest descriptions, a transcript of the final export and a local link registry; Content OS has no description field, so it is delivered in chat and saved locally.

`yt-video-research` extends topic research with video and transcript breakdowns and public-comment analysis, using vidIQ when available and other sources otherwise. Save research to the idea only when the user requests it, preserving existing research.

`instagram-research` studies public competitor posts and can rank user-supplied post data by creator/format median with sample-size safeguards. Data collection requires an available source; the skill never changes a feed automatically.

`video-toolbox` picks an open-source tool from a bundled, dated catalogue, preferring ContentAgent's own skills, then uses it to make the result in the creator's style. It installs nothing without the user's go-ahead.

`rotoscope` runs RobustVideoMatting locally to write a person matte and a transparent foreground clip, and can composite a graphic between the person and the background. RobustVideoMatting is GPL-3.0 and is downloaded on first use, not bundled.

`face-tracking` uses the bundled YuNet model locally to provide time-stamped face positions for optional `short-clip` following. `gaze-analysis` produces reviewable camera/screen layout proposals from explicit transcript and cursor cues with calibrated head pose as an optional veto. It does not classify gaze from head orientation alone or edit an existing timeline.
