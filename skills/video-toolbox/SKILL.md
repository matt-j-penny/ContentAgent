---
name: video-toolbox
description: Pick the best open-source repo, tool or skill for a video job from a catalogue of about 80, install it if needed, and make the result in the creator's style. Use when the user describes a motion graphic, animation, title, 3D shot, effect or explainer without saying which tool to use, asks which tool or repo is best for a video, voice, music or caption job, or wants a free or open-source option.
---

# Video toolbox

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. If a local video manifest exists, resolve the matching profile and use its style, colours, fonts and placement rules. The manifest beats any repo's default look.

If the user only asked which tool to use, stop after **Choose**. If they asked for the graphic or the finished result, carry on through **Install** and **Make**.

## Choose

1. **Name the job in one line**: what goes in, what comes out, the look, length and shape. For a graphic, say whether it fills the screen or sits over footage, which needs a transparent background.
2. **Check ContentAgent first** (table below). If a skill already does the job, use it.
3. **Check what's installed**: the session's skills, connected MCP servers, and command-line tools.
4. **Find candidates** in the quick table, then read their entries in [references/catalogue.md](references/catalogue.md).
5. **Pick one**, plus a partner only when the job needs both, such as a Three.js scene with React Postprocessing, or any animation timed to music with librosa. Tell the user the pick and why in a line or two, any cost or licence limit, and the runner-up. If nothing fits, use HyperFrames for graphics and ffmpeg for editing.

## Install

Install only the chosen tool, only with the user's go-ahead, and only from the repo listed. Read its install script before running it. Install a repo's skill the way its README says; add a library to a fresh project. If the catalogue is more than a month old, check the repo still exists and hasn't been archived.

## Make

Follow the chosen repo's own instructions for structure and rendering, with the manifest's style on top. Render one key frame first and look at it before rendering the rest. Use a transparent background when the graphic goes over footage. Watch the result, fix what's wrong, then report the file path, the repo used and anything you couldn't match.

## Already in ContentAgent

| Job | Skill |
|---|---|
| Transcribe with word timings, cut silences and bad takes | `rough-cut` |
| Even out the voice, mix in supplied music and sound effects | `audio-design` |
| Raw footage to finished edit, or captions on a video | `full-edit` |
| Add cutaways | `b-roll` |
| Review graphics before building them | `storyboard` |
| Study, recreate or match the graphics in another video | `graphics-remix` |
| Edit a screen recording and webcam together | `screen-recording` |
| Put text or graphics behind the speaker | `rotoscope` |
| Make the speaker look into the camera | `eye-contact` |
| Check a finished video before publishing | `quality-control` |
| Topic to faceless video | `faceless-video` |

## Quick pick

| Job | First choice | Also consider |
|---|---|---|
| **Editing** | | |
| Cut silence only, fast | Auto-Editor | ffmpeg `silencedetect` |
| Find shot changes | PySceneDetect | ffmpeg scene filter |
| Trim or merge by hand without quality loss | LosslessCut | ffmpeg `-c copy` |
| Steady shaky footage | vid.stab (in ffmpeg) | |
| Match colour across shots | color-matcher | ffmpeg `lut3d` |
| Remove an image background | rembg | |
| Smooth slow motion | RIFE | ffmpeg `minterpolate` |
| Upscale old or low-quality footage | Real-ESRGAN | |
| Record a screen demo | OpenScreen | OBS Studio |
| Fix eye contact | `eye-contact` skill | gaze-correction-cam (live webcam) |
| Download reference footage | yt-dlp | |
| Edit in DaVinci Resolve | `davinci-resolve` skill | video-editor-skills (non-commercial) |
| Fix subtitle timing by hand | Subtitle Edit | |
| **Motion graphics** | | |
| Titles, stats, cards, overlays | HyperFrames | Remotion |
| Pick a film style | lemo-opuscar | mg-styles-15, animate |
| Fine-art or painted look | huashu-art-motion | lemo-opuscar |
| Doodle or hand-drawn look | anidoodle | animate |
| Isometric explainer | lemo-opuscar | mg-styles-15, animate |
| Cartoon character | ClaudeAnimationBase | OpenToonz (by hand) |
| Make a character talk | Rhubarb Lip Sync | |
| Pixel art | pixelfx | |
| Product launch or promo | video-shotcraft | Cinetic, huashu-motion, motionmaxxing |
| Build from ready-made shots and sound | OpenFilm | video-shotcraft |
| Maths explainer | Manim | Motion Canvas |
| Code or concept explainer | Motion Canvas | HyperFrames |
| Fluid or ink effect | WebGL Fluid Simulation | |
| Smoother, more natural movement | LottieFiles Motion Design Skill | GSAP Skills, motionmaxxing |
| Break down a reference video | REA Video | `video-breakdown` skill |
| Prompt ideas | awesome-opus5-5-videos | opus-video-prompts |
| Name a movement you can picture | motion-prompt | |
| Play an After Effects animation | Lottie (lottie-web) | |
| Lyric or music video | pdoom-video | |
| AI-generated footage | Higgsfield Skills | ComfyUI (local, strong GPU) |
| **3D** | | |
| Realistic 3D scene or product shot | Blender with Blender MCP | Three.js |
| 3D chart or browser scene | Three.js | |
| Photo of an object to a 3D model | img2threejs | |
| Show how a machine works | Teardown | Blender MCP |
| Show what's inside an object | Anatomy Reveal | Teardown |
| Fly through a captured real place | Spark | |
| Falling, colliding, stacking | React Three Rapier | Blender MCP |
| Fire, sparks, fireworks | three.quarks | pixelfx (pixel style) |
| Glow, blur, film grain on 3D | React Postprocessing | |
| 3D human / motion capture | MPFB2 / FreeMoCap | |
| **Voice, music and sound** | | |
| Free quick voiceover | edge-tts | Kokoro |
| Best free voiceover or voice clone | Chatterbox | Qwen3-TTS, CosyVoice |
| Paid voice, effects or music | ElevenLabs Skills | |
| Original background music | ACE-Step 1.5 | ElevenLabs Skills |
| Sound effects from the picture | ElevenLabs Skills | MMAudio (non-commercial only) |
| Cut or animate to the beat | librosa | |
| Split vocals from music | Demucs | |
| Clean up audio by hand | Audacity | |
| Offline transcript with speakers | WhisperX | faster-whisper |

## Licence flags

- **No commercial use:** MMAudio's model, video-editor-skills, story-studio. YouTube monetisation, client work and brand deals count as commercial.
- **No licence, look but don't reuse the code:** PDoomVideo, opus-video-prompts.
- **Paid licence for bigger companies:** Remotion.
- **Fine to use, careful if building it into a product (GPL/AGPL):** RobustVideoMatting, Blender, Blender MCP, ComfyUI, color-matcher, LosslessCut, FreeMoCap, some ffmpeg builds.
- **Costs credits:** Higgsfield Skills, ElevenLabs Skills, HyperFrames `reverse-any-video`.

## Learn

When the user gives feedback on a result, keep one line per point in `toolbox-notes.md` next to the video manifest (or in the project folder without one): the repo, what worked and what didn't. Read it before every pick. Record new repos the user mentions there too, in the catalogue's format. Don't edit the catalogue itself, because updates replace it.
