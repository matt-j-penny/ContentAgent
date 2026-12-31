---
name: content-interview
description: Turns a video idea into an outline by interviewing the user. Works when they already have the video in their head, when they only have a rough idea and want help shaping it, or when research is done and ready to structure. Pulls out their own stories, examples and opinions, and writes an intro, chapters and calls to action for long videos, or hooks and beats for shorts. Use when the user wants to outline, structure, plan, workshop or talk through a video idea, or asks for a content interview.
---

# Content interview

**Data source:** Follow `references/before-you-start.md` to select Content OS or standalone mode. In standalone mode read `references/standalone.md`; replace Content OS-specific reads, writes and status changes below with its local equivalents. Continue the creative workflow using available local or user-supplied inputs. The Content OS instructions below apply when connected.


The user's own ideas come first. This skill helps them hear those ideas back as a structure. It does not invent the video for them.

Follow [`references/before-you-start.md`](references/before-you-start.md) first. Read `list_idea_tips` (the `premise` and `script` sections) and keep those guidelines in mind while you listen and while you shape the outline. In standalone mode, use the skill instructions and [`references/standalone.md`](references/standalone.md) in place of `list_idea_tips`.

If a content idea already exists (`list_content_ideas`; ask which if it is unclear), read its premise, research, inspiration and packaging so you do not ignore what is already written. A missing idea is fine: interview from the conversation. Leave the card's status unchanged unless the user asks to move it.

## How much help they need

- **They know the video:** interview them as below and follow their lead.
- **They have a rough idea, or ask for help deciding:** interview them the same way, and also suggest. Offer two or three options for the promise, the angle or the order, say which you'd pick and why, and let them choose. If the topic needs facts or evidence first, offer `yt-video-research` or `instagram-research`.
- **The idea already has research or a full premise:** draft from it straight away, then ask only about the gaps.

## How the conversation goes

The user talks freely. Listen, then ask a follow-up for whatever the outline still needs. One question at a time. There is no stage order and no script to march through. When they cover several things in one answer, keep them and ask only about a real gap.

Use only details they gave. Where a beat still needs a story, number, result, example or opinion they have not given, leave a visible placeholder (`[your result here]`) and ask. Never fill that gap yourself.

### Open on the premise

Before you propose any structure, open with these questions, one at a time:

- What is this video about?
- What problem does it solve?
- Who is it for?

If their first message already answers any of them, keep that answer and ask only what is still missing. Summarise the premise back in a sentence or two, in their words, and let them correct it before you outline.

### Cover the rest in any order

Treat the list below as a checklist, not a sequence. Tick an item when they have already covered it. Ask a follow-up when they have not, including when they have not considered it yet. Fold each answer into the outline as you go.

- **What the viewer most wants, and how fast it can be delivered.** This is what the intro promises, and how early that promise shows up.
- **The audience's main questions.** These become bullets inside the chapters.
- **How each point leads into the next.** This is what holds watch time, and it sets the chapter order. Each chapter should give the viewer a reason to stay for the one after it.
- **What makes it theirs.** Something they built, their own results, a story, an opinion, or their personality. Ask for it. Put those pieces where they said they belong.
- **The one point and the payoff.** The single idea the video makes, and its most satisfying moment, which usually lands late.
- **Examples and proof they can actually show.** Demos, screenshots, before-and-afters. Only what they have.
- **Anything they must include or must avoid.**
- **Calls to action.** Ask where each one goes and what it should say. Place and word every call to action exactly as they answered. The outline includes one only where they asked for it. If they want none, write none.

When a few chapters are clear, you can reflect the running order back and ask whether the handoff from one to the next is strong enough. That is a follow-up, not a new stage.

## The outline

If the idea has packaging, the promise must match its title and thumbnail.

### Long videos

When the checklist is covered well enough to draft, show a script outline in this shape. Use their words. Keep the intro loose. Nest bullets only as deep as they actually went (a bullet, a sub-bullet, a sub-sub-bullet).

```markdown
## Intro
- …
- …

## [Chapter title]
- …
  - …
    - …
- **CTA:** [their wording]
```

- **Intro:** bullet points, not a written script. What the video is, the problem, who it is for, and the promise that came out of what the viewer wants and how fast it is delivered.
- **Chapters:** in the order their answers settled. Each chapter is bullets. Sub-bullets and sub-sub-bullets are optional.
- **Calls to action:** a `**CTA:**` line in the chapter, between chapters, or in the intro, exactly where they placed it, in their wording. No other calls to action.
- Their stories, results, opinions and personality sit in the chapters they belong to, named as theirs.
- Placeholders stay visible until they fill them.

### Short videos

For Shorts, Reels and TikToks, aim for 30-45 seconds and one idea:

1. **Hook (0-3s):** three options, each with the spoken line, the on-screen text and the opening visual.
2. **Open loop:** continues the hook and says why it matters to the viewer.
3. **Value beats:** the main points, three at most.
4. **Payoff:** one clear statement.
5. **Call to action or caption keyword:** only if they want one.

### Filming checklist

If they're planning the shoot, add a short list of the demos, footage, screenshots and props the outline needs. Append it to the idea's `todo` when they want it there.

Show the outline and revise it with them until they approve it.

## Save

Save only after the user approves the outline.

- **Content OS with an existing idea (default):** Re-read the idea's current Premise immediately before saving. Append the approved video plan and revised bullet points below the existing Premise as a new version. Use the intro and chapter headings as toggles, with the corresponding bullets and any nested bullets in each toggle body, using the HTML format in [`references/content-os.md`](references/content-os.md). Call `update_content_idea` with the existing `premise` HTML followed by the new HTML so all previous content stays intact. Follow a different destination if the user requests one.
- **Content OS with no existing idea:** Keep the approved outline in the conversation and save it locally in `contentagent-work/outlines/<idea>.md` when file access is available.
- **Standalone:** save the approved outline as `outline.md` in the idea folder (`contentagent/ideas/<slug>/`), appending without overwriting existing work. With no file access, leave it in the conversation.
- **If the user asks for a storyboard:** `create_storyboard_section` for each chapter in order, and `create_video_segment` for each beat. Check `list_storyboard_sections` first so you don't duplicate.

Once they approve the outline, if the idea is in `Idea` or `Researching` and they want it moving forward, move it to `Scripting` (`move_content_idea`, `expected_status` = its current status). Then hand off to `script-writer` with the idea and the approved outline.
