---
name: video-tool-finder
description: Pick the right open-source tool, library or agent skill for a video job before building it, from a catalogue of about 80 GitHub repos for editing, motion graphics, 3D, voice, music and captions, with what each is best at, its licence and how to install it. Use when the user asks which tool or repo to use, what's best for a job, whether there's a free or open-source option, or describes an effect no installed skill covers.
---

# Video tool finder

Follow [references/before-you-start.md](references/before-you-start.md) to choose Content OS or standalone mode. If a local video manifest exists, its style beats any tool's default look.

## Choose

1. **Name the job in one line**: what goes in, what comes out, and the look.
2. **Check ContentAgent first** (table below). If a skill already does the job, use it and say so.
3. **Check what's installed**: the session's skills, connected MCP servers, and command-line tools.
4. **Find candidates** in the quick table, then read their entries in [references/catalogue.md](references/catalogue.md).
5. **Recommend one to three tools**, each with one line on why, what it costs and any licence limit. Name the runner-up. Say so if plain ffmpeg or an installed skill is enough.
6. **Install only the chosen tool, with the user's go-ahead**, from the repo listed. Read its install script before running it. If the catalogue is more than a month old, check the repo still exists and hasn't been archived.
7. **Make it**: follow that tool's own instructions, render one key frame, look at it, then render the rest.

## Already in ContentAgent

| Job | Skill |
|---|---|
| Transcribe with word timings | `transcribe` |
| Cut silences and bad takes | `rough-cut` |
| Even out the voice | `level-audio` |
| Raw footage to finished edit | `full-edit` |
| Add cutaways | `b-roll` |
| Review graphics before building them | `storyboard` |
| Reuse another video's motion-graphics style | `mograph-remix` |
| Edit a screen recording and webcam together | `screen-recording` |
| Put text or graphics behind the speaker | `rotoscope` |
| Captions | `subtitles` |
| Mix in supplied music and sound effects | `audio-design` |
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
| Fix eye contact | gaze-correction-cam | |
| Download reference footage | yt-dlp | |
| Edit in DaVinci Resolve | `editor-connection` skill | video-editor-skills (non-commercial) |
| Fix subtitle timing by hand | Subtitle Edit | |
| **Motion graphics** | | |
| Titles, stats, cards, overlays | HyperFrames | Remotion |
| Pick a film style | lemo-opuscar | mg-styles-15, animate |
| Fine-art or painted look | huashu-art-motion | lemo-opuscar |
| Doodle or hand-drawn look | anidoodle | animate |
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

When the user mentions a new repo or gives feedback on a pick, offer to add it to the catalogue in the same format.
