# ContentAgent

Content-creation skills for YouTube and Instagram creators, using Content OS by default, with a standalone local mode: research, outlines, scripts, YouTube titles and thumbnails, video editing, motion graphics and more, in your own style.

See [SPEC.md](SPEC.md) for how it fits together.

## Getting started

Works in any AI app on your own computer that supports skills and MCP servers, such as Claude Desktop, Claude Code, ChatGPT desktop, Codex or Cursor.

The quickest way: copy the install prompt from the **Tools** page in Content OS and paste it into your AI app. It will follow the steps below for you.

### 1. Choose how to work

Content OS is the default. To connect it, follow steps 2 and 3 below. If you prefer not to connect, install the skills in step 4, run setup, and decline the connection when asked. Standalone mode saves your profiles and work in a local `contentagent/` folder (or your chosen location). In apps without file access, work stays in the conversation.

### 2. Get your Content OS API key

In Content OS, open **AI & Connections** and create an API key. It starts with `cos_` and is only shown once.

### 3. Connect Content OS

Add the Content OS MCP server, sending your key as a bearer token:

- **URL:** `https://the-content-os.com/api/mcp`
- **Header:** `Authorization: Bearer cos_…`

Claude Code:

```bash
claude mcp add --transport http content-os https://the-content-os.com/api/mcp --header "Authorization: Bearer cos_…"
```

Claude Desktop and other apps that take a JSON `mcpServers` config:

```json
"content-os": {
  "command": "npx",
  "args": ["-y", "mcp-remote", "https://the-content-os.com/api/mcp", "--header", "Authorization: Bearer cos_…"]
}
```

### 4. Install the skills

Clone this repo to `~/.contentagent` and link the skills into your app. Installed this way, ContentAgent checks for updates once a week and pulls them itself.

```bash
git clone https://github.com/matt-j-penny/ContentAgent.git ~/.contentagent
```

```bash
sh ~/.contentagent/scripts/install.sh
```

That links every skill into `~/.claude/skills/` (Claude Code). For another app, pass its skills folder: `sh ~/.contentagent/scripts/install.sh <folder>`.

- **Claude Desktop:** zip each folder in `~/.contentagent/skills/` and upload it under Settings → Capabilities → Skills (`cd ~/.contentagent/skills && for d in */; do zip -qr "${d%/}.zip" "$d"; done`). Uploaded skills can't update themselves; re-upload after `git -C ~/.contentagent pull`.
- **Apps without skills:** point them at `~/.contentagent/AGENTS.md`.

### 5. Optional connections

- **vidIQ:** add the vidIQ MCP server and sign in with your own account. Improves research and analysis.
- **Image generation:** connect any image-generation MCP or API you already use. Needed for thumbnails and carousel images.
- **Video breakdowns:** install `ffmpeg` and `yt-dlp` (`brew install ffmpeg yt-dlp` on a Mac) and set `DEEPGRAM_API_KEY` to your own Deepgram key. Needs an app that can run commands, such as Claude Code, Codex or Cursor.

### 6. Run setup

Restart your app, then say **"run ContentAgent setup"**. It checks your connections, then asks about your business and audience and builds your style profile.

## Skills

New here? Start with the [guide](docs/README.md). Click any skill to see what it is, how to use it and how it works.

### Core skills

These take you from an idea to a finished video.

| Skill | What it does |
|---|---|
| [`setup`](docs/2-core-skills/setup.md) | Checks connections and builds your About You profile |
| [`style`](docs/2-core-skills/style.md) | Builds your style profile from your content and a short interview |
| [`yt-video-research`](docs/2-core-skills/yt-video-research.md) | Find video ideas and outliers, research a topic, or study a competitor |
| [`instagram-research`](docs/2-core-skills/instagram-research.md) | Research and rank public Instagram competitor posts |
| [`content-interview`](docs/2-core-skills/content-interview.md) | Interviews you about an idea and turns it into an outline |
| [`script-writer`](docs/2-core-skills/script-writer.md) | Writes and fact-checks long- and short-form scripts in your voice |
| [`youtube-titles`](docs/2-core-skills/youtube-titles.md) | Writes and scores YouTube titles, each with a thumbnail direction |
| [`youtube-thumbnails`](docs/2-core-skills/youtube-thumbnails.md) | YouTube thumbnail concepts and images that pair with the title |
| [`video-manifest`](docs/2-core-skills/video-manifest.md) | Capture an editing style from project files, video and interviews |
| [`full-edit`](docs/2-core-skills/full-edit.md) | Raw footage to finished video: rough cut, levelled audio, motion graphics, zooms and captions |
| [`rough-cut`](docs/2-core-skills/rough-cut.md) | Transcribe with word timings, and cut out silences and bad takes |
| [`storyboard`](docs/2-core-skills/storyboard.md) | Review storyboard for motion graphics, checked against your Video Manifest |
| [`video-toolbox`](docs/2-core-skills/video-toolbox.md) | Describe a graphic or video job; it picks the best of about 80 free tools and makes it in your style |
| [`graphics-remix`](docs/2-core-skills/graphics-remix.md) | Study or recreate the motion graphics in any video, save them as templates, or edit your footage in that style |
| [`tutorial-editor`](docs/2-core-skills/tutorial-editor.md) | Plan, capture or edit a tutorial or screen-share with available tools |
| [`quality-control`](docs/2-core-skills/quality-control.md) | Check a finished video before you publish it, and list what to fix |

### Additional skills

Extras for when you need them. They are installed too.

| Skill | What it does |
|---|---|
| [`content-director`](docs/3-additional-skills/content-director.md) | Strategy, plan and board priorities; routes work to the other skills |
| [`yt-description`](docs/3-additional-skills/yt-description.md) | Writes a long-form YouTube description in your channel's format, with real chapters |
| [`analyst`](docs/3-additional-skills/analyst.md) | How a video did against your normal, and why |
| [`audio-design`](docs/3-additional-skills/audio-design.md) | Even out the voice, and mix in your music and sound effects |
| [`b-roll`](docs/3-additional-skills/b-roll.md) | Find free stock footage, then insert it or your own clips over your video |
| [`eye-contact`](docs/3-additional-skills/eye-contact.md) | Make the speaker look into the camera when they were reading or looking beside it |
| [`rotoscope`](docs/3-additional-skills/rotoscope.md) | Cut the speaker out so text and graphics can sit behind them |
| [`faceless-video`](docs/3-additional-skills/faceless-video.md) | One topic to a finished faceless video: script, voiceover, AI images, Ken Burns and captions |
| [`youtube-editing-style`](docs/3-additional-skills/youtube-editing-style.md) | Analyse the editing style of a long-form or short video |
| [`face-tracking`](docs/3-additional-skills/face-tracking.md) | Find face positions for a face-following crop |
| [`gaze-analysis`](docs/3-additional-skills/gaze-analysis.md) | Propose camera/screen layouts from corroborated cues |
| [`editor-connection`](docs/3-additional-skills/editor-connection.md) | Discover and use available video-editor connections |
| [`capcut-editor`](docs/3-additional-skills/capcut-editor.md) | Connect to CapCut: rough-cut drafts, graphics, text, audio, zooms and export |
| [`premiere-pro`](docs/3-additional-skills/premiere-pro.md) | Connect to Premiere Pro: cuts, captions, graphics, zooms, markers and export |
| [`davinci-resolve`](docs/3-additional-skills/davinci-resolve.md) | Connect to DaVinci Resolve: projects, timelines, graphics, captions and renders |
| [`repurpose`](docs/3-additional-skills/repurpose.md) | Long form into shorts, videos into carousels |
| [`short-clip`](docs/3-additional-skills/short-clip.md) | Reframe a selected interval as a vertical clip |
| [`carousel-generator`](docs/3-additional-skills/carousel-generator.md) | Create reusable carousel designs and optional video slides |
| [`video-breakdown`](docs/3-additional-skills/video-breakdown.md) | Beat-by-beat breakdown of a short-form video |

Every skill checks for a new ContentAgent version once a week before it starts.

Standalone mode includes a snapshot of the shared title and short-form hook Vault. Thumbnail examples may be supplied by the user or researched; a shared thumbnail URL library is not included. Analytics require an available source or user-supplied data.

Carousel rendering needs Node.js, Playwright and its Chromium browser; video slides also need ffmpeg. Image generation is optional. See the carousel-generator skill for installation and usage.

Video-manifest and editing workflows use local files. Video analysis and rough cutting need ffmpeg; video transcription uses Deepgram by default. The manifest can be used without a video or API key through an interview. See each skill for supported inputs and dependencies.

`capcut-editor` needs `uv`, ffmpeg and the CapCut desktop app. It writes draft files while CapCut is closed (macOS; Windows is untested) and can drive the open editor on macOS. It was validated on CapCut 8.9.0, so run its `doctor` check on other versions.

Free stock search in `b-roll` needs a free API key from Pixabay, Pexels or Unsplash. Video creation dependencies vary by skill. Local clips, B-roll, audio mixes and faceless videos need ffmpeg. Screen recording, AI generation and third-party editors require compatible tools to be available in the host.

Captions (in `full-edit`) render with Pillow and ffmpeg and bundle the OFL-licensed Inter font. `full-edit` builds graphics with the Video Manifest template bank, `graphics-remix`, HyperFrames or Remotion, and composites them with ffmpeg, or hands them to your connected editor. `faceless-video` needs an image generator the host can use and, for the built-in voiceover, `INWORLD_API_KEY`. `graphics-remix` needs yt-dlp, uv and Node.js (HyperFrames). `yt-description` needs yt-dlp.

`premiere-pro` installs the [Premiere Pro Bridge](https://github.com/matt-j-penny/premiere-pro-bridge) (Node.js 20.19 or later, Premiere Pro 2020 or later). `davinci-resolve` installs the open-source [davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) server at a pinned version (Python 3 and git) and works best with Resolve Studio. Both work with any MCP client. `eye-contact` needs `uv` and ffmpeg, runs on your computer, and downloads MediaPipe and its face model (Apache 2.0) on first use. `quality-control` needs ffmpeg, and a Deepgram key for its speech checks.

`rotoscope` needs ffmpeg and PyTorch, and downloads the GPL-3.0 RobustVideoMatting model on first use. Face tracking uses OpenCV and the bundled YuNet model. Camera/screen analysis optionally uses MediaPipe and a separately supplied Face Landmarker model; head orientation alone cannot reliably establish eye gaze.
