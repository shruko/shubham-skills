# Content lifecycle, performance review and re-use

Use the private tracker as the single source of truth for operational records. **Do not treat chat-generated or delivered artwork as published.**

## What each tracker is for
- Content Ideas: idea status and research link; one stable content ID.
- `work/projects/<id>-<slug>/storyboard-<version>.md`: exact slide sequence, text and visual design approved by user BEFORE ImageGen.
- Content Versions: one row for each distinct created/revised draft, with status, parent version, storyboards, approval and optional published URL.
- Published Content: confirmed platform posts and actual results, not drafts.
- Experiments: what changed between tested variants and observed outcome.

## Lifecycle
`idea -> researching -> storyboard-awaiting-approval -> approved -> generating -> generated-unpublished -> scheduled -> published -> reviewed`.
Optional: `revised-unpublished`, `archived` or `cancelled`.
- Save an approved storyboard in the private project workspace only after approval; preserve its version.
- Update version registry when actual generated image files exist. Store paths or external asset links when verified; do not invent assets. Don't commit large generated images or third-party media by default.
- Only set `published` after verifying the platform URL and publication date.
- If the user gives post URL without metrics, log URL and leave metric columns empty, not 0.
- If the post exists but is archived, record that state in notes and don't count it as an active new post.

## Review and improvement
- Capture early and later snapshots when actually available (e.g. 48 hours and 7 days, but use the same window when comparing).
- Metrics: reach and non-follower reach, saves, shares, profile visits, follows, qualified comments, leads. Calculate rates using actual denominators only; compare posts with similar audiences and time windows.
- Diagnose specific issue: low reach -> improve topic/cover clarity and test distribution; reach but few saves -> improve reference value; saves but few follows -> strengthen audience connection; many follows but few relevant leads -> improve business audience fit.
- Use real numbers; never invent benchmarks, algorithm guarantees or shadowban explanations.

## Revisions and repost decisions
1. First decide: leave live, make a Story follow-up, deepen into Part 2, repurpose into Reel, or create a clearly revised new carousel.
2. Reuse research and individual ideas; avoid almost-identical slide copy and artwork being published repeatedly.
3. If performance warrants a test, record the test hypothesis BEFORE redesigning; prefer one major variable per test (cover hook OR audience angle OR example OR CTA). Keep the baseline and variant IDs.
4. A published Instagram carousel cannot be assumed editable to swap its already published images. Plan changes as a new publication when required; do not instruct replacing individual slides on a live post.
5. Consider reusing strong topics in a fresh format/context. Reposting the same slides is not a guaranteed reach tactic.
6. Don't equate view count with relevant business value. Review shares/saves and qualified follows/leads as appropriate.

## Example (illustrative only)
If you revise a carousel cover, keep the same content ID and record the new version. If you turn the topic into a standalone Reel, use a new ID and link it to the same research.

Never fabricate Instagram data.

## Carousel-specific feedback
Compare similar audiences and time windows using saves/reach, shares/reach, non-follower reach/reach, follows/views × 1000 (label denominator), profile visits, qualified comments/DMs and actually attributable link taps/signups. Record format, hook pair, topic, creative mode and CTA alongside hypothesis. Do not infer swipe retention without slide-level data. Test one variable at a time. Editorial score and creator-reported examples are not virality forecasts.
