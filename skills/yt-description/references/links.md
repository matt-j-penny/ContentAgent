# Link registry

Every URL in a description comes from the live skeleton pull (the channel's most recent descriptions), the creator's About You profile, or the creator's link registry. Never type a URL from memory and never guess a repo path: a dead link in the top block is the most visible possible mistake.

## Where the registry lives

`contentagent/links.md` in the working directory, in either mode. Create it the first time a description needs a link that isn't in the skeleton, using the shape below, and grow it after every video. Ask before replacing anything already in it.

```markdown
# Links

## Fixed: in every description
| Slot | What | URL |
|------|------|-----|
| 1 (first) | The offer, the only CTA | https://... |
| Follow block | Instagram | https://... |

## Tools already used on the channel
| Tool | URL | Appeared in |
|------|-----|-------------|

## Referral links: only when the video actually uses that product
| Product | URL |
|---------|-----|
```

The slot-1 line is rewritten for every video to name what that video's viewer actually wants from the offer (the specific thing from this video), with the same URL underneath. Look at the skeleton for how the newest one reads.

Never in a description: anything the creator's About You profile says they don't sell or don't want promoted (for example an "apply" link or a call-booking link).

## Referral links

Only in a video that genuinely walks through the product; dropped into an unrelated video they read as spam. When two or more appear, group them under one block with a plain `(referral links)` note.

## A tool that isn't in the registry

The script names something new (a repo, an app, a model). Then:

1. Search for the official source: the GitHub repo or the product's own domain. Not a blog post, a listicle or a mirror.
2. Open it and confirm it's the thing actually shown in the video.
3. Put it in the draft with the URL visible, and flag it in chat as new: `new link: <Tool> → <url> (verify)`.
4. After the creator confirms, add a row to the registry so the next video reuses it.

If the search doesn't give a confident answer, leave the block out of the draft and say which tool needs a link. An empty slot is fixable in ten seconds; a wrong URL ships to every subscriber.
