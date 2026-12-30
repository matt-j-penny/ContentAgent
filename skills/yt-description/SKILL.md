---
name: yt-description
description: "Writes the full YouTube description for a finished long-form video in the creator's own channel format. Pulls the latest published descriptions off the channel with yt-dlp and uses them as the live skeleton, reads what the creator actually said from a transcript of the final export (or the saved script), builds real chapter timestamps from that transcript, decides which links belong based on what was named on camera, and hands back copy-paste-ready text. Use when the user asks to write a YouTube description, yt description, description copy, video description, timestamps or chapters for a description, or 'the description for this video'."
metadata:
  version: 1.0.0
  last_updated: 2026-12-13
---

# YouTube description

A finished long-form video needs a description that matches every other one on the channel. The format isn't invented here: it's pulled live from the last videos the creator published, so the description tracks the channel instead of drifting from it. Long-form only; Shorts don't use this format.

Follow [references/before-you-start.md](references/before-you-start.md) for Content OS or standalone mode. Read the About You profile (`get_agent_profile`, or `profile/about.md`) for the channel, offer, platforms and voice before writing.

```
latest published descriptions (yt-dlp)   →  skeleton
transcript of the final export           →  what was said + chapter times
links registry + what was named on camera →  link blocks
                         ↓
            filled description → chat + saved copy
```

## Step 0: Identify the video

The creator names it: a Content OS idea, a title fragment, a file, or "the video I just finished". Resolve it to:

- **The idea**: the matching Content OS idea (`list_content_ideas`, `get_content_idea`), or `contentagent/ideas/<slug>/` in standalone mode. Two matches: ask which. None: carry on without one and say so at the end.
- **The final export**: the file that will actually be uploaded. Ask for its path if it isn't obvious. If there's no export yet, the chapters can't be timed; offer to write everything else and leave `⏰ TIMESTAMPS` for later.

## Step 1: Pull the skeleton

```bash
<SKILL_DIR>/scripts/fetch_skeleton.sh --count 2 \
  --channel https://www.youtube.com/@<handle>/videos \
  --out <working folder>/skeleton
```

Reads the newest two long-form uploads off the creator's channel (the handle from About You; ask once if it's missing and offer to save it there). `skeleton-1.txt` is the format: copy its block order, emoji, spacing and register. `skeleton-2.txt` is only there to tell a fixed block (in both) from a one-off (in one).

The pulled skeleton always wins. A typical shape, only so you know what kind of blocks to expect:

1. One line naming what this video's viewer gets from the offer, then the offer URL
2. Optional free-resource block
3. One block per tool or repo used in the video: name, short note, URL
4. Optional grouped referral block (only when the video walks through those products)
5. The channel's fixed like/subscribe line, verbatim from the skeleton
6. `TIMESTAMPS`, then chapters
7. Follow block: one line per platform
8. Summary: 4 to 6 paragraphs
9. What I cover: about 8 bullets
10. Optional disclaimer line (only when the topic needs one)
11. Closing offer paragraph

**Empty channel** (no long-form uploads, so no `skeleton-*.txt`): use the shape above, take URLs from the registry and About You, and say in the handoff that the shape is the example, not a pulled skeleton.

## Step 2: Transcribe the final export

The description describes what the creator said, not what the plan was, and chapters must line up with the file that ships, not an editing timeline. So transcribe the **final export** with `rough-cut`'s transcription steps (word-level, Deepgram by default) into `final-transcript.json` in the working folder. That one transcript gives both the words and the times.

If there's no export, use the saved script instead (Content OS `script_idea`, or the script file in the idea folder). That's the plan, not what was said: keep claims general enough to survive the difference, and say in the handoff that the copy came from the script.

## Step 3: Build the chapters

Pick the chapter boundaries yourself from the transcript: you know where the video turns. For each, write the **words the creator says as the chapter opens** (5 to 10 of them, not the chapter title), one per line, into `phrases.txt`, then:

```bash
python3 <SKILL_DIR>/scripts/find_times.py --transcript final-transcript.json --phrases phrases.txt
```

Each line comes back with a time, a match score and what matched. **A score below 0.6 is not a usable timestamp**: pick a different opening phrase from the same beat and re-run.

Start each phrase on the beat's actual first words, throat-clearing included ("All right guys, so I'm going to…", not "So I'm going to…"), or the chapter lands a few seconds late. Then **round each time down 2 to 3 seconds**, so the chapter opens a beat early rather than clipping the first word. The first chapter is always `0:00`, whatever matched.

Rules YouTube enforces (break one and the whole chapter list silently doesn't show):

- the first chapter is `0:00`
- at least 3 chapters
- every chapter at least 10 seconds long
- ascending order
- `M:SS`, or `H:MM:SS` past an hour

Titles read like the channel's: short, title case, concrete (`Intro`, `The Software Stack`, `Live Demo: <what's demoed>`, `Final Thoughts`). If there's a stretch where the creator pitches the offer, give it its own chapter; people skip to it.

## Step 4: Decide the links

Read [references/links.md](references/links.md) and the creator's registry, `contentagent/links.md`. Then list every tool, repo, product or app the creator **named on camera**. Each one either:

- is in the registry or the skeleton: use that exact URL;
- is a referral product the video actually walks through: referral block;
- is new: resolve it to its official source, put it in the draft and flag it as new and unverified. Never invent a URL;
- was mentioned in passing and isn't part of the video: no link. Three or four link blocks is the shape; ten is clutter.

Slot 1 is always the offer line, rewritten for this video's payoff. The offer from About You is the only call to action unless the skeleton shows otherwise.

With Content OS connected and an idea resolved, offer once to make tracked short links for the offer and new tool links with `create_tracked_link` (pass `content_idea_id`), so the analyst can tie clicks to this video. Use them only if the creator says yes.

## Step 5: Write it

Fill the skeleton, in the creator's voice from their style profile:

- **Offer line**: name the concrete thing from this video a viewer would want from the offer, not a benefit claim.
- **Summary**: 4 to 6 paragraphs, first person, plain words, real numbers, no hype adjectives. Open with the outcome or the claim the video proves, then how it works in the order the video shows it. Say plainly how the offer relates to this video (what's inside versus what the video shows for free). Close on the point actually made on camera.
- **What I cover**: about 8 bullets, one per real beat, specific enough to be searchable. Use the words someone would type.
- **Closing paragraph**: the same shape as the skeleton's.

Hard limits: no em dashes (colons and commas instead), under 5,000 characters in total, and the first ~150 characters matter most, since that's all that shows before "more".

## Step 6: Deliver

Content OS has no description field, so save the description locally: `contentagent/ideas/<slug>/description.md` when there's an idea folder, otherwise `contentagent/descriptions/<video-slug>_<YYYY-MM-DD>.md`. Don't overwrite an earlier one; add `-2`.

Then print the raw description in chat inside one fenced code block so it copies in one grab. Above it only a one-line note; below it only the flags that need the creator's eyes:

- any link marked new and unverified
- any chapter that scored low or was moved by hand
- whether the copy came from the final export's transcript or the saved script
- whether the format came from a pulled skeleton or the example shape

After the creator confirms new links, add them to `contentagent/links.md`.

## Rules

- **The skeleton is pulled, never remembered.** Every run starts with `fetch_skeleton.sh`.
- **Timestamps come from the final export.** Never from an editing transcript or the script.
- **No invented URLs.** Skeleton, About You, registry, or resolved and flagged.
- **Describe what was said.** If the script and the video disagree, the video wins.
- **No em dashes.**
