---
name: youtube-titles
description: Writes and scores YouTube titles, each with a matching thumbnail direction, and saves the best to the idea's packaging in Content OS. Uses the Vault's proven titles as patterns, the user's saved title inspiration and niche outliers. Use when the user asks for YouTube titles or title ideas, to improve or score a title, or to package a video.
---

# YouTube titles

**Data source:** Follow `references/before-you-start.md` to select Content OS or standalone mode. In standalone mode read `references/standalone.md`; replace Content OS-specific reads, writes and status changes below with its local equivalents. Continue the creative workflow using available local or user-supplied inputs. The Content OS instructions below apply when connected.


Writes titles that are clear, wanted and honest, and scores them so the best one is obvious. The title and thumbnail are one unit: each carries half of one idea and neither repeats the other. This skill writes the title half; `youtube-thumbnails` makes the other. Works for long videos and Shorts.

Follow [`references/before-you-start.md`](references/before-you-start.md) first. Read [`references/titles.md`](references/titles.md) every time.

## Inputs

- The idea: `name`, `premise`, `script_idea` if written, and existing packaging (`list_packaging`).
- The thumbnail this title must pair with, if there is one.
- Style profile and About You (audience words, channel tone).
- `list_idea_tips` (the `packaging` section, Title subsection).
- `list_vault_titles`: proven patterns. `X` and `Y` are placeholders.
- `list_inspiration {kind: "youtube_title"}`: titles the user likes. Their taste beats the Vault when they differ.
- Niche conventions: 10-20 recent outlier titles in the niche (vidIQ, competitors' channels or `yt-video-research`), if not already gathered this conversation.

## Write

1. Name what the video truly delivers, in one sentence. Every title must be true to it. If the premise is too vague to say, suggest `content-interview`.
2. Pick 3-4 angles, each a different reason to click: the result, the mistake, the test, the secret, the comparison, the story.
3. Write 10-15 candidates across those angles, using at least 4 different patterns from `titles.md` and the Vault. Adapt patterns to the topic; never copy a Vault or competitor title word for word.
4. Cut anything the video can't deliver, anything over ~70 characters, and near-duplicates.
5. Score the rest with the table in `titles.md` (1-5 each). Check character count and that the hook is in the first five words.

For YouTube Shorts, write 3 titles under 40 characters instead. On-screen hook text and captions belong to `script-writer`.

## Show

The top 5, ranked, as a table: title, characters, pattern, total score, one-line reason, and the thumbnail that would complete it in one line. Then your pick and why.

Let the user mix and edit. If they reject a style ("no questions in titles"), suggest adding it to the style profile.

## Save

- Once the user picks, read `list_packaging`, then save each chosen title as a Packaging option with its thumbnail direction (`add_packaging {content_idea_id, title, description}`, or `update_packaging` on an existing one). Put the recommended option first (`order_index` with `update_packaging`; lower is better). Don't reorder or overwrite the user's own options without asking. Rough lists go in `thumbnail_ideas` (read it first and add to it, don't replace).
- A title the user loves from elsewhere: `save_inspiration {kind: "youtube_title", title, url}` when they ask.

If the script is already written, check its intro still delivers the chosen title, and suggest the fix if it doesn't. Then offer `youtube-thumbnails` for the chosen titles.

Never change the idea's `name` to the packaged title unless the user asks; `name` is the working title.
