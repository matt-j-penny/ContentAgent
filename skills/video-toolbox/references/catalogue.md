# Video tool catalogue

Checked 30 December 2026. "Agent-ready" means it ships a skill, plugin or MCP server.

### Editing and cleanup

**Auto-Editor** — github.com/WyattBlue/auto-editor · Unlicense · `pip install auto-editor`
Best at: removing silence/dead air automatically by audio loudness or motion; exports straight to MP4 or to Premiere/Resolve/Final Cut timelines (XML) so cuts stay editable.
Use when: you just want pauses gone fast. Not when: you need bad takes or repeated lines removed (it can't read words) — use `rough-cut`.

**PySceneDetect** — github.com/Breakthrough/PySceneDetect · BSD-3 · `pip install scenedetect[opencv]`
Best at: finding every hard cut and fade in a video, outputting timecodes/CSV, splitting into shot files, saving a thumbnail per shot.
Use when: breaking down a reference video's pacing, extracting shots for B-roll, or prepping per-shot analysis (pairs well with `graphics-remix` and `youtube-editing-style`).

**LosslessCut** — github.com/mifi/lossless-cut · GPL-2.0 · desktop app (brew `--cask losslesscut`)
Best at: hand-trimming and merging huge files instantly with no re-encode, stream/track picking, chapter markers.
Use when: the user wants a GUI for quick trims. An agent should use `ffmpeg -c copy` instead (same idea, scriptable). Cuts snap to keyframes.

**vid.stab** — github.com/georgmartius/vid.stab · GPL-ish · built into most ffmpeg builds
Best at: two-pass stabilization of handheld footage (`vidstabdetect` then `vidstabtransform`).
Use when: shaky phone/handheld clips. Check `ffmpeg -filters | grep vidstab` first. Crops/zooms the edges.

**color-matcher** — github.com/hahnec/color-matcher · GPL-3.0 · `pip install color-matcher`
Best at: transferring the color of a reference image onto frames (histogram matching, MKL, Reinhard methods).
Use when: two cameras/shots don't match, or to match a reference look. Works on images, so for video run it on a frame and bake a LUT, or process frames. Not a creative grader.

**rembg** — github.com/danielgatis/rembg · MIT · `pip install "rembg[cli]"`
Best at: one-command AI background removal for images (u2net, BiRefNet, isnet models); batch folders.
Use when: cutouts of people/products for graphics, thumbnails, or per-frame mattes. Per-frame video mattes can flicker; for a person in a video use the `rotoscope` skill.

**RIFE** — github.com/hzwer/ECCV2022-RIFE · MIT · Python + PyTorch, GPU helps
Best at: real-time frame interpolation — 2×/4×+ frame rates, smooth slow motion from normal footage.
Use when: smoothing slow-mo or upconverting 24/30 → 60fps. Artifacts on fast motion and occlusions. Repo is research code (last push 2025); practical wrappers like rife-ncnn-vulkan run easier on a Mac.

**Real-ESRGAN** — github.com/xinntao/Real-ESRGAN · BSD-3 · Python or the portable `realesrgan-ncnn-vulkan` binary
Best at: 4× upscaling and cleaning low-res/compressed images and video frames; anime model available.
Use when: upscaling old clips, screenshots or AI images for 4K. Not maintained since 2024 but stable. Can over-smooth faces and text.

**FFmpeg** — github.com/FFmpeg/FFmpeg · LGPL/GPL · `brew install ffmpeg`
Best at: everything underneath — convert, cut, concat, scale, overlay, burn subtitles, loudnorm, silence/scene detection, encode. Every other pipeline here ends in it.
Use when: always the default before adding any tool.

**yt-dlp** — github.com/yt-dlp/yt-dlp · Unlicense · `brew install yt-dlp`
Best at: downloading video/audio/subtitles/metadata from YouTube and ~1,800 sites, format selection, section downloads (`--download-sections`).
Use when: grabbing reference or source footage. Respect copyright: reference/analysis is fine, republishing others' footage isn't.

**OBS Studio** — github.com/obsproject/obs-studio · GPL-2.0 · desktop app
Best at: screen + camera recording and live streaming with scenes and sources.
Use when: the user needs to record a screen demo or tutorial. Human-operated; not something an agent drives.

**OpenScreen** — github.com/getopenscreen/openscreen · MIT · desktop app, or `npx skills add getopenscreen/openscreen --skill openscreen-demo` · agent-ready
Best at: recording a screen or window with webcam overlay, auto-zoom that follows the cursor, captions and MP4/GIF export; also has a command line.
Use when: the user needs to record a demo or walkthrough and has no recorder. For syncing and cutting an existing screen + webcam recording use the `screen-recording` skill. Project format still changes between versions.

**RobustVideoMatting** — github.com/PeterL1n/RobustVideoMatting · GPL-3.0 · PyTorch
Best at: cutting a person out of video with steady edges from frame to frame.
Use when: text or graphics go behind the speaker. Use the `rotoscope` skill, which runs it.

**gaze-correction-cam** — github.com/WangWilly/gaze-correction-cam · BSD-3 · Python
Best at: moving a speaker's eyes so they look at the camera, locally.
Use when: the user read from a script. It is built for a live webcam, so recorded video needs a small script around it. Test five seconds first.

### Motion graphics and animation

**Remotion** — github.com/remotion-dev/remotion · Remotion license (free for individuals/small teams, paid company license) · `npx create-video@latest`
Best at: React-coded videos with props/data, Studio preview, captions, maps, server/Lambda rendering at scale. ContentAgent's `full-edit` can use it.
Use when: data-driven or templated videos, reusable branded compositions, or anything already in the Remotion stack. Check the license for companies over 3 people.

**HyperFrames** — github.com/heygen-com/hyperframes · Apache-2.0 · `npx skills add heygen-com/hyperframes`
Best at: plain HTML + GSAP compositions rendered to video, built for agents; ~450 ready-made blocks (transitions, titles, captions, charts, maps); lint/preview/render CLI. ContentAgent's `graphics-remix` uses it. Its `reverse-any-video` skill rebuilds a video frame for frame as an editable project (HyperFrames Pro, paid).
Use when: agent-written motion graphics, overlays and explainers without a React build. Usually the first choice for new motion graphics. Agent-ready.

**Manim** — github.com/ManimCommunity/manim · MIT · `pip install manim` (needs LaTeX for equations)
Best at: precise math animation — equations, graphs, geometric transforms (3Blue1Brown look).
Use when: math, physics, algorithms, data structures. Not for brand/marketing motion graphics.

**Theatre.js** — github.com/theatre-js/theatre · Apache-2.0 · npm
Best at: a visual keyframe timeline/editor on top of web animation and Three.js.
Use when: a human wants to tweak timing by hand in a GUI. Inactive since 2024; prefer GSAP for agent work.

**Lottie (lottie-web)** — github.com/airbnb/lottie-web · MIT · npm
Best at: playing After Effects animations (exported as JSON via Bodymovin) on web/mobile.
Use when: the user has AE/LottieFiles animations to drop into a HyperFrames/Remotion composition (Remotion has `@remotion/lottie`). Not a creation tool.

**OpenToonz** — github.com/opentoonz/opentoonz · BSD-ish · desktop app
Best at: full traditional 2D animation (Studio Ghibli used its predecessor) — drawing, xsheets, compositing.
Use when: a human animator draws by hand. Not agent-drivable; for agent cartoons use ClaudeAnimationBase.

**GSAP** — github.com/greensock/GSAP · free standard license (now 100% free incl. plugins) · npm
Best at: timelines, eases, stagger, SplitText, MorphSVG, ScrollTrigger — the animation engine inside HyperFrames and most Opus code films.
Use when: any HTML/SVG motion. Add GSAP Skills so the agent uses it properly.

**GSAP Skills** — github.com/greensock/gsap-skills · MIT · `npx skills add https://github.com/greensock/gsap-skills` · agent-ready
Best at: teaching the agent correct GSAP: timelines, plugins, SplitText, MorphSVG, performance.
Use when: any GSAP or HyperFrames animation. Worth keeping installed.

**LottieFiles Motion Design Skill** — github.com/LottieFiles/motion-design-skill · MIT · `npx skills add LottieFiles/motion-design-skill` · agent-ready
Best at: timing, easing, overlap and choreography principles that work with any animation library.
Use when: movement feels stiff or robotic. A helper, not a renderer.

**Motion Canvas** — github.com/motion-canvas/motion-canvas · MIT · npm
Best at: step-by-step vector explainers in TypeScript, synced to a voiceover, with a live preview editor.
Use when: explaining code, algorithms or a physics idea. Use Manim for heavy maths.

**WebGL Fluid Simulation** — github.com/PavelDoGreat/WebGL-Fluid-Simulation · MIT · browser code
Best at: coloured ink and smoke that reacts to movement.
Use when: a fluid text reveal, transition or background. It is a live demo, so rendering to video needs a capture step.

**Rhubarb Lip Sync** — github.com/DanielSWolf/rhubarb-lip-sync · MIT · command-line download
Best at: turning a voice recording into timed mouth shapes for a 2D character.
Use when: a mascot or cartoon talks. It gives timings, not artwork: the character needs its own mouth drawings.

**ComfyUI** — github.com/Comfy-Org/ComfyUI · GPL-3.0 · local app, GPU needed
Best at: node-graph workflows for local AI image/video generation (Flux, Wan, Hunyuan, etc.), ControlNet, upscaling.
Use when: the user has a capable GPU and wants local generation with fine control. On a Mac without a strong GPU, a hosted generator is more practical.

### Claude video skills, style packs and prompt collections

**Remotion Skills** — github.com/remotion-dev/skills · `npx skills add remotion-dev/skills` · agent-ready
Best at: official Remotion know-how — create, markup, studio, render, maps, captions, docs lookup, upgrade.
Use when: building anything in Remotion.

**video-shotcraft** — github.com/Vincentwei1021/video-shotcraft · Apache-2.0 · `npx skills add Vincentwei1021/video-shotcraft` · agent-ready
Best at: product promo films from your real pages/screenshots in Remotion: 124 shot recipe cards / 150 shots, storyboard, beat-synced cut, sound design, per-frame checks; editable in its Motion Workbench; JianYing export. Sibling `video-talkcraft` locks motion to a narration.
Use when: SaaS/app/product promos and launch videos. Best-in-list for this.

**lemo-opuscar** — github.com/lemomo-ai/lemo-opuscar · code MIT, style guides CC BY-NC, films you make are yours including commercial ones · `claude plugin marketplace add lemomo-ai/lemo-opuscar` · agent-ready
Best at: 99 named film styles (watercolor, metro map, chalkboard, LiDAR survey, documentary/evidence styles from real data), each a style prompt + demo film; director/technique guides; storyboard option; save your own styles. Picture, music (sample libraries) and TTS narration all in code.
Use when: a narrative or explainer film where the look matters and you want a proven style. Tuned for Opus 5.5.

**mg-styles-15** — github.com/Vincentwei1021/mg-styles-15 · MIT · copy a prompt from `prompts/`
Best at: 15 motion-design styles (line boil, isometric, flat vector, 3D render, shape morph, sticker explainer, HUD, collage, glassmorphism, Bauhaus, synthwave, pixel, liquid, variety captions 9:16) with full prompts, source and a review rubric.
Use when: you need a reference prompt + source for a specific MG look, or a review rubric for a second pass.

**huashu-motion** — github.com/alchaincyf/huashu-motion · MIT · `npx skills add alchaincyf/huashu-motion` · agent-ready (Chinese README)
Best at: commercial launch films: reads the product, offers 3 directions, composes its own score (ABC notation + instrument samples, locally), SFX on every landing, and a browser editor where you click a frame to request a change to just that element.
Use when: launch/promo films where iterative click-to-fix revisions matter. Works with cheaper models too.

**animate** — github.com/cth9191/animate · MIT · Claude Code skill · agent-ready
Best at: short single-file procedural canvas videos with check-ins (story → look frames → storyboard → build) and measured delivery checks; 7 styles (cut paper, crosshatch, riso, sketchbook, math, pixel, isometric) or one matched from your references; beat-mapped music; shape-morph transitions.
Use when: short explainers/histories/stories where you want approval gates before rendering, or a custom style learned from references.

**Cinetic** — github.com/Leonxlnx/cinetic · MIT · `npx skills add Leonxlnx/cinetic --skill cinetic-studio` · agent-ready
Best at: launch films, feature demos and explainers with linked scenes and strong transitions; writes the script, cuts to music and checks the export.
Use when: a polished multi-scene piece. Sounds it links to keep their own licences.

**motionmaxxing** — github.com/Tejashmakwana/motionmaxxing · Apache-2.0 · clone into the skills folder · agent-ready
Best at: lifting camera movement, timing and physics in launch films and kinetic type, then measuring the result.
Use when: a film looks flat and quality matters more than time. It runs several passes, so renders are slow.

**OpenFilm** — github.com/openfilm/openfilm · MIT · `npx skills add openfilm/openfilm` or desktop app · agent-ready
Best at: building a film from ready-made shots, text, transitions, music and sound, with editors to change anything.
Use when: the user wants to edit alongside the agent. Check the licence and credit of each library item before publishing.

**huashu-art-motion** — github.com/alchaincyf/huashu-art-motion · MIT · `npx skills add alchaincyf/huashu-art-motion` · agent-ready (instructions mostly in Chinese)
Best at: 36 fine-art styles (Van Gogh, Matisse, East Asian painting) and 9 explainer formats.
Use when: the look should feel painted. For product films use huashu-motion.

**anidoodle** — github.com/alexgreensh/anidoodle · Apache-2.0 · `/plugin marketplace add alexgreensh/anidoodle` · agent-ready
Best at: hand-drawn looks (32 styles such as ballpoint, chalkboard and crayon), shown being drawn stroke by stroke, plus scored films.
Use when: a sketchy or doodled explainer.

**REA Video** — github.com/JuneYaooo/rea-video · Apache-2.0 · `claude plugin marketplace add JuneYaooo/rea-video` · agent-ready
Best at: breaking any video down shot by shot (filmed, AI or coded; timing, framing, camera, fonts) and saying how to remake it.
Use when: studying a reference video. To rebuild its graphics as templates in the creator's style use `graphics-remix`. Take ideas, don't copy.

**pixelfx** — github.com/patch-gg/pixelfx · MIT · npm/clone · agent-ready
Best at: 244 code pixel-art effects (fire, explosions, magic, weather, UI, transitions, critters), recolorable, sprite-sheet export, plus a skill to make new ones.
Use when: retro/game-style videos, gamified overlays, pixel transitions.

**motion-prompt** — github.com/showheyohtaki/motion-prompt · MIT · gallery: showheyohtaki.github.io/motion-prompt
Best at: 192 named moves (motion-graphics moves, camera moves/transitions, UI components, landing-page effects, photo looks) each with a moving sample and an example prompt; multilingual.
Use when: you need the right term to ask for a move.

**video-editor-skills** — github.com/appariciojunior/video-editor-skills · CC BY-NC 4.0 (no commercial use) · skills only, no code
Best at: first-pass YouTube/vlog edits in DaVinci Resolve Studio: transcript cuts, vlog pacing, B-roll by action, music/SFX + ducking, captions, Remotion brand overlays, Resolve API pitfalls, export settings.
Use when: the user edits in Resolve Studio. Read it for method; don't ship it in commercial work.

**vibe-knowledge-film** — github.com/HeyChengC/vibe-knowledge-film · MIT code, analysed examples copyrighted · Chinese
Best at: Douyin viral "knowledge" shorts in two styles ("Nocturne" for deep science, "Fable" for behaviour/psychology): subtitles, shot list, Canvas engine, auto SFX, 30s sample before the full film.
Use when: short educational explainers in that look. Needs Python + Playwright + Chrome + ffmpeg.

**story-studio** — github.com/konlu/story-studio · CC BY-NC-SA 4.0 (no commercial use) · Chinese
Best at: history/biography narration shorts: topic + hook library (370+ references), script, Doubao TTS or your own MP3, local timestamp alignment, 3 consistent image styles, editable JianYing Pro draft.
Use when: studying the pipeline. For English/commercial work use `faceless-video`.

**Higgsfield Skills** — github.com/higgsfield-ai/skills · MIT · `npx skills add higgsfield-ai/skills` · agent-ready, uses Higgsfield credits
Best at: AI generation across 30+ models (Veo, Kling, Seedance, Nano Banana, GPT Image), Soul ID face-consistent characters, product photoshoots, brand kits, Marketing Studio ads, faceless explainers, YouTube thumbnails, virality scoring.
Use when: the shot needs real-looking footage or images code can't draw.

**awesome-opus5-5-videos** — github.com/yihui-dev/awesome-opus5-5-videos · MIT
Best at: 703 prompts behind viral Opus 5.5 code videos (motion graphics, explainers, 3D, games), each tagged by tech (Canvas, SVG+GSAP, GLSL, Three.js) with live remakes on Skillry.
Use when: looking for a proven prompt to adapt. Search `data/videos.json` by tech or category.

**awesome-claude-5-5-videos** — github.com/athemeroy/awesome-claude-5-5-videos · CC-BY-4.0
Best at: 424 source-linked Claude 5.5 video cases across Opus/Sonnet/Haiku/Fable, with research findings (e.g. ads lean motion-graphics/UI, games lean 3D) and production paths.
Use when: deciding which model/approach suits a video type, or finding workflow evidence.

**opus-video-prompts** — github.com/joeseesun/opus-video-prompts · no license (view only) · Chinese
Best at: 18 full copy-ready prompts and 54 cases across 9 tech routes (Canvas, p5, Three.js, Remotion, Manim, Blender), plus writing tips. Notes code is weak at photoreal people — pair with a video model for that.
Use when: quick-start prompts, especially one-liners that produce launch films.

**pdoom-video** — github.com/mexicat/pdoom-video · MIT
Best at: a reference build of a lyric music video: Demucs stems + CTC/Whisper forced alignment for word timings, beat/downbeat analysis, Three.js renderer with bloom/grain, scenes snapped to the beat grid, deterministic export.
Use when: building any lyric video or music-synced piece — copy its analysis pipeline.

**PDoomVideo** — github.com/JohnHeibel/PDoomVideo · no license (view only)
Best at: a p5.js + p5.brush painted music video, with Opus's own STORYBOARD.md and ANIMATION_GUIDE.md used to brief parallel subagents.
Use when: studying multi-agent scene production. No license, so don't reuse the code; use ClaudeAnimationBase instead.

**ClaudeAnimationBase** — github.com/JohnHeibel/ClaudeAnimationBase · MIT
Best at: hand-painted cartoon character animation in p5.js + p5.brush: Clawd character, 31 acted emotions, an animation guide (storyboard first, contact-sheet self-checks, transitions always).
Use when: character-driven cartoon shorts. Watercolor fills are slow without a GPU — ask for flat fills on a laptop.

### Audio, voice and captions

**WhisperX** — github.com/m-bain/whisperX · BSD-2 · `pip install whisperx`
Best at: Whisper + forced alignment for accurate word timestamps, plus speaker diarization (pyannote, needs a Hugging Face token).
Use when: local, offline word-timed transcripts with speaker labels. ContentAgent's `transcribe` uses Deepgram by default.

**Subtitle Edit** — github.com/SubtitleEdit/subtitleedit · MIT · desktop app (Windows-first; runs on Mac via Mono/newer builds)
Best at: hand-editing, syncing, converting and spell-checking SRT/ASS/VTT files.
Use when: a human needs to fix subtitle timing by eye. Agents edit SRT directly.

**ACE-Step 1.5** — github.com/ace-step/ACE-Step-1.5 (now under ACE-Music) · MIT · runs on Apple Silicon
Best at: original instrumental music made on the user's own machine.
Use when: background music without a subscription. The first download is about 5 GB. Check the model's own licence before commercial use.

**MMAudio** — github.com/hkchengrex/MMAudio · code MIT, model weights CC BY-NC (no commercial use) · Python
Best at: sound effects that match what is on screen.
Use when: personal or test projects. Not for monetised or client videos: use a licensed library or ElevenLabs.

**Demucs** — github.com/facebookresearch/demucs · MIT · `pip install demucs`
Best at: splitting music into vocals/drums/bass/other stems with high quality (htdemucs).
Use when: removing music under a voice, isolating vocals for lyric alignment, or remixing. Archived, so no more fixes, but still widely used.

**librosa** — github.com/librosa/librosa · ISC · `pip install librosa`
Best at: beat/tempo tracking, onsets, loudness envelopes, spectral features.
Use when: cutting or animating to music beats; generating a beat grid JSON for a composition.

**Qwen3-TTS** — github.com/QwenLM/Qwen3-TTS · Apache-2.0 · Python, GPU preferred
Best at: expressive, streaming TTS with free-form voice design from a text description and voice cloning; strong Chinese/English.
Use when: local high-quality voiceovers or a designed voice without an API.

**CosyVoice** — github.com/QwenAudio/CosyVoice · Apache-2.0 · Python, GPU preferred
Best at: multilingual zero-shot voice cloning and cross-lingual voiceovers with training/deployment tooling.
Use when: voiceovers in many languages or dubbing your own voice into another language locally.

**edge-tts** — github.com/rany2/edge-tts · LGPL-3.0 · `pip install edge-tts`
Best at: free, instant Microsoft neural voices (hundreds, many languages) with word-boundary subtitle output.
Use when: quick drafts, scratch VO, or timed captions for free. Online service; not for premium final narration.

**Kokoro** — github.com/hexgrad/kokoro · Apache-2.0 · `pip install kokoro`
Best at: an 82M-parameter TTS that sounds natural and runs fast on CPU/Mac.
Use when: free, offline voiceovers of good quality. No cloning.

**Chatterbox** — github.com/resemble-ai/chatterbox · MIT · `pip install chatterbox-tts`
Best at: state-of-the-art open TTS with zero-shot voice cloning from a short clip and an emotion/exaggeration control; watermarked output.
Use when: best free local narration or cloning the user's own voice (with consent).

**faster-whisper** — github.com/SYSTRAN/faster-whisper · MIT · `pip install faster-whisper`
Best at: ~4× faster Whisper with less memory (CTranslate2), word timestamps, VAD.
Use when: local transcription without an API key.

**ElevenLabs Skills** — github.com/elevenlabs/skills · MIT · `npx skills add elevenlabs/skills` · agent-ready, paid API
Best at: official guidance for TTS, speech-to-text, sound effects, music, voice changer, voice isolator, dubbing, voice agents.
Use when: premium voiceover, SFX or music via API.

**Audacity** — github.com/audacity/audacity · GPL · desktop app
Best at: manual audio cleanup — noise reduction, EQ, compression, multitrack mixing.
Use when: a human is cleaning audio by ear. Agents should use ffmpeg filters / `level-audio`.

### 3D and scene tools

**Blender** — github.com/blender/blender · GPL · desktop app with Python API
Best at: modeling, rigging, animation, physics, Cycles/EEVEE rendering, compositing; scriptable headless (`blender -b -P script.py`).
Use when: photoreal or stylized 3D product shots, logos, scenes. mg-styles-15's 3D film used it.

**Blender MCP** — github.com/ahujasid/mcp-for-blender · GPL-3.0 · `uvx mcp-for-blender setup` · agent-ready
Best at: letting Claude build, light and animate scenes inside a running Blender, plus asset pulls (Poly Haven, Sketchfab, Hyper3D).
Use when: agent-driven 3D. Installer edits MCP configs (keeps backups).

**MPFB2** — github.com/makehumancommunity/mpfb2 · GPL · Blender extension
Best at: generating rigged, customizable human characters inside Blender.
Use when: you need a person in a 3D scene to animate.

**FreeMoCap** — github.com/freemocap/freemocap · AGPL-3.0 · `pip install freemocap`
Best at: markerless motion capture from regular webcams (multi-camera for 3D), exports to Blender.
Use when: animating a character with real human movement. Needs the user to record themselves.

**Three.js** — github.com/mrdoob/three.js · MIT · npm
Best at: WebGL 3D in the browser — the 3D engine behind most code-rendered films (pdoom-video, many Opus demos).
Use when: 3D inside a HyperFrames/Remotion/Canvas composition (`@remotion/three` exists).

**Anime.js** — github.com/juliangarnier/anime · MIT · npm
Best at: lightweight CSS/SVG/DOM animation with timelines, stagger, SVG morph/draw.
Use when: a smaller alternative to GSAP. In HyperFrames, stay with GSAP.

**mo.js** — github.com/mojs/mojs · MIT · npm
Best at: bursts, shape swirls and eased "pop" effects for UI flourishes.
Use when: celebration bursts, click/impact accents in a motion graphic.

**Motion (Framer Motion)** — github.com/motiondivision/motion · MIT · npm
Best at: declarative React/JS animation with springs, layout animations, gestures.
Use when: animating React UI for screen recordings or web. In Remotion, prefer Remotion's own `spring`/`interpolate` (frame-driven, deterministic).

**Two.js** — github.com/jonobr1/two.js · MIT · npm
Best at: one 2D drawing API that renders to SVG, Canvas or WebGL.
Use when: procedural 2D shapes/vector animation without picking a renderer up front.

**React Three Rapier** — github.com/pmndrs/react-three-rapier · MIT · npm
Best at: real physics in a 3D scene: falling, colliding, stacking, dominoes.
Use when: things need to drop, bounce or knock each other over. Needs React Three Fiber.

**React Postprocessing** — github.com/pmndrs/react-postprocessing · MIT · npm
Best at: glow, depth of field, film grain, glitch and lens effects on a 3D scene.
Use when: a Three.js scene looks plain. For a scene without React use github.com/pmndrs/postprocessing.

**three.quarks** — github.com/Alchemist0823/three.quarks · MIT · npm
Best at: particle effects: fire, embers, fireworks, portals, blowing leaves.
Use when: a Three.js scene needs particles. Has a visual editor.

**Spark** — github.com/sparkjsdev/spark · MIT · npm
Best at: showing 3D Gaussian splats (photo-real captured scenes) in Three.js and flying a camera through them.
Use when: the user has a splat file or a tool that makes one. It displays splats; it doesn't turn a photo into one by itself.

**img2threejs** — github.com/img2threejs/img2threejs · Apache-2.0 · installer in its README · agent-ready
Best at: rebuilding the object in one photo as an editable, animatable Three.js model.
Use when: one prop or product needs to be 3D. The optional Hyper3D and Tripo routes cost credits.

**Teardown** — github.com/elvarofficial/teardown · MIT · `npx skills add elvarofficial/teardown -g -a claude-code` · agent-ready
Best at: working 3D machines (engines, locks, watches) that come apart, as a web page or a video.
Use when: showing how a mechanism works.

**Anatomy Reveal** — github.com/annnguyentt/anatomy-reveal-skill · MIT · clone into the skills folder · agent-ready
Best at: a short film of any object exploding into its parts and snapping back, from a photo or a name.
Use when: showing what is inside a product. Use Teardown when it has to run.
