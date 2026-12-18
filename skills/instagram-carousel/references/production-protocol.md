# Carousel production protocol

## IMAGEGEN ISOLATION CONTRACT — mandatory, highest priority

**When full-image generation is selected, nine carousel images means nine separate ImageGen invocations.** Hybrid production renders each final slide independently and generates only the needed text-free visual assets. For the full-ImageGen route, each call must request **one and only one** finished, full-frame **approved-ratio portrait educational infographic poster** on **one topic**. `n` must be omitted or equal to 1. Never submit a prompt containing the entire storyboard, several slide topics, a nine-panel plan or the list of future slides.

**The most important prevention is input isolation, not merely a negative instruction.** For hybrid asset generation, request one text-free asset with only its topic and composition, never a deck. For full-image generation, follow these rules before EVERY call:
1. Select exactly ONE approved slide. The tool-visible prompt must include ONLY that slide's approved headline, exact copy, calculations and one-slide visual treatment. Do not include the full deck, even as background/context or examples. Do not pass a multi-slide prompt as context.
2. Begin the prompt literally with: **"Create ONE standalone approved-ratio portrait Instagram educational infographic poster, full bleed. This image contains ONE poster about [CURRENT TOPIC ONLY]."** Replace the bracketed phrase with the single current topic.
3. Include the unified style in a short, stable form: `literal approved palette, typography and signature motif, generous safe margins, @heyshubhamchugh`.
4. Add: **"One continuous poster canvas. Do not create a grid of posters, collage, storyboard, contact sheet, thumbnails, previews, triptych, or multiple frames. No pagination, slide numbers or progress dots."** Ordinary 2–3 infographic metric cards *within the one poster* are allowed.
5. Do NOT use descriptions like "3×3 Instagram carousel", "complete carousel", "across nine slides", "panel 1", "slide 2", "a series of posters" or "consistent with the other eight images" in the ImageGen prompt. Those phrases previously produced wrong 3×3 contact sheets.
6. **Make the call alone, await the image, inspect the actual output, then proceed.** Never dispatch ImageGen calls concurrently, never batch outputs, and never try to make missing images by cropping a generated collage.
7. If an image is a multi-poster collage or contains another slide's topic, reject it. Retry **only that slide**, with a *shorter* isolated prompt emphasizing exactly one poster. Never accidentally repeat a previous multi-topic prompt. After two failed attempts, stop and report the blocking behavior and accepted/pending count.
8. If an already accepted asset is accessible, keep it; do not regenerate cover or completed interior images. If existing image location is not verifiable, mark it unavailable instead of falsely counting it.
9. Deliver a ZIP only after each individual independent PNG has passed inspection. Do not claim completion from a montage/preview.

**Concrete correct call structure (legacy 4:5 palette example only; substitute the approved ratio and visual identity; NOT multiple images):**
```text
Create ONE standalone approved-ratio portrait Instagram educational infographic poster, full bleed.
Topic: REACH VS IMPRESSIONS.
Exact copy:
Reach = Unique accounts that saw your content or ad.
Impressions = Total times your content or ad was shown.
Example: 1,000 accounts see your ad twice on average.
Reach = 1,000. Impressions = 2,000.
Takeaway: More impressions don't always mean more people.
Design: warm cream #F7F0E6, black #151515, cobalt #1155E8,
yellow #FFD21A. Two comparison cards with people and eye icons.
@heyshubhamchugh. One continuous poster, approved-ratio portrait.
No poster grid, collage, contact sheet, page counter or pagination.
```
Do not append descriptions of other topics or slides to this example.

## STRICT SINGLE-IMAGE PRODUCTION PROTOCOL (permanent default)

When direct image generation is explicitly requested after THIS storyboard has user approval, **generate exactly ONE standalone image per ImageGen call**. Never request multiple outputs, an entire deck, a batch, a grid, a collage, or a contact sheet. All other instructions in this skill defer to this restriction.

### Prompts for individual image calls
- Treat each call as a **standalone approved-ratio Instagram educational poster**, not a "carousel" or a "slide 2 of 12" in the actual image prompt. The deck name, total number of slides and the surrounding series must NOT be included in image-generation language.
- Use positive specification: "ONE complete portrait composition that fills the canvas, with one headline, one main diagram and one takeaway." Add a short negative instruction: "No multiple pages, collage, contact sheet, tiled grid, or miniature posters."
- Supply ONLY the exact approved copy for the CURRENT image; do not paste the whole storyboard or request summary of other slides. Avoid huge text blocks; a concise headline, a few bullets and one clear diagram generally work best.
- Preserve approved visual system; when possible attach the same approved cover/style anchor, optionally a reviewed interior slide. Use an authentic reference image for any face depiction. No fabricated substitute portrait.
- Never ask ImageGen to make a preview of many slides. Previews may be assembled for inspection only *after* independent final images already exist; previews are not deliverables.

### Two-image pilot and sequential continuation
1. The approved cover plus ONE independently generated interior image form the two-image pilot; if an approved cover already exists, **reuse it** instead of re-generating.
2. Examine the pilot for true standalone composition, approved aspect ratio, text accuracy, legibility, identity, common palette and styling. A repeated slide type can use a different *layout* while keeping common art direction.
3. If pilot passes, proceed one image per call for each remaining planned slide. Never batch or manufacture another cover unless necessary.
4. After each call, inspect its output, record `accepted` or `rejected` and correct only that one image as needed. Preserve completed, accepted assets rather than restarting the set.
5. **Failure budget:** if the same image produces collage/multi-page or wrong layout twice, STOP producing that image and any remaining deck slides; revise the wording to a single-post prompt, diagnose input references and tool behavior, and report clearly. Don't waste unlimited retries or silently switch the approved method; report the blocker and use a supported alternative consistent with the approved design.
6. Do not mark the full carousel `generated-unpublished` until **all** separately generated images are verified and ordered. A failed call cannot be counted as an output.

### State and resume
- Use `work/projects/<content-id>-<slug>/production-<version>.md` (see `references/templates/production-log.md`) to track each individual planned slide: `pending`, `generating`, `accepted`, `rejected`, `blocked`. Include actual verified image location, prompt version, QA notes and retry count. Do not invent paths or claim an image is persisted when it is not.
- Resume from the **first pending/rejected image**, leaving already accepted ones untouched. Keep the user's storyboard approval; no additional approval for technical retries that retain agreed copy/design.
- Do not confuse a failed generation with a lack of approval. The user need not repeat the production rules each time.

## Research-library integration

In the development checkout, read `docs/strategy.md` and search the private research workspace and `the private Content Ideas tab` for the topic's canonical note and idea ID. Use `docs/research.md` if the reference or topic needs inspection or its claims need verification. Reuse correct findings, not the original creator's phrasing or design. Update the idea status as the asset progresses and log actual published outcomes in `the private Published Content tab` when provided. Preserve this skill's existing rules: one audience/payoff/CTA, independent high-quality slides, no visible pagination.

## Default language and script (mandatory)

For all user-facing content for @heyshubhamchugh (carousel headlines/body/captions, Reel and YouTube titles/scripts, covers, hooks, on-screen copy, video editing captions/subtitles, CTAs and descriptions), default to **English or natural Hinglish written entirely in Roman/Latin script**. Do **not** output Hindi in Devanagari or mix scripts unless Shubham explicitly requests Hindi script for that deliverable. Spoken dialogue can sound like natural Hindi/Hinglish, but write its transcript in Roman letters. Keep phrasing simple, colloquial, readable on phones and faithful to the actual spoken words. Examples: `AI ne editing kar di`, `Meta Ads ki 5 galtiyan`, `Swipe karke dekho →` — never Devanagari by default. Preserve exact spelling for proper names, official brand names, screenshots and user-provided direct quotations; do not alter existing external UI imagery just to enforce this rule.

## Think BEFORE designing

The goal is to make a genuinely useful post that a person who has never seen @heyshubhamchugh can understand, swipe, save, or share. This may improve the chance of reaching non-followers; never promise reach or pretend Instagram publishes a guaranteed ranking formula.

1. **Pick exactly one target audience** (for example beginner creators, small Instagram sellers, founders or students) and one concrete problem, desire or question. Avoid combining different audiences on one carousel.
2. **Choose one outcome and one primary viewer action.** Decide whether the carousel should primarily earn saves, shares, comments with a relevant keyword, profile visits or another meaningful action. Do not pile on multiple equal CTAs.
3. **Research before writing.** Verify tool names, features, prices, availability, claims and screenshots against current reliable sources when relevant. Distinguish free plans from trials. No invented data, exaggerated earnings, or fabricated reviews.
4. **Answer six audience questions:** Why would a stranger stop? Why would they swipe? What will they learn on each slide? Why would they save this? Who might they share it with? What should they do at the end?
5. **Test the premise.** If the payoff can be conveyed more clearly in one static post, do not pad it into a carousel. A carousel earns its format through a comparison, story, sequence, worked example, tool set, framework or progressive reveal.

## Build a swipe-worthy narrative

- **Second slide:** independently re-hook with a complementary problem, example or insight. Never use only a table of contents.

- **Exactly one FIRST slide:** immediately name the topic, audience-relevant payoff and a credible curiosity gap. The topic must be identifiable in under two seconds. Use a strong spoken-language hook, not a generic 'Top tools' title. Do not hide the content category.
- **Make swiping unmistakable:** place a readable high-contrast cue on the opening slide, e.g. `Swipe →`, `Swipe for the 6 tools →` or `Swipe karke dekho →`. On middle slides, optional small consistent `Swipe →` cues can reinforce the action when useful. A cue alone is not a hook: each slide must create a substantive reason to continue.
- **Middle slides:** a fresh, useful idea on each slide. Use a specific demonstration, before/after, comparison, screenshot, mistake/fix, mini-checklist or real example. Use short transitions and open loops only when honest; never withhold an essential answer artificially.
- **Exactly one LAST slide:** deliver the takeaway and **one clear CTA** connected to the promise. Examples: `Comment CLIP for the verified tool links` (only when automation/link delivery is actually set up), `Save this checklist for your next ad`, or `Share this with a creator who edits long videos`. No 'swipe next' cue on the last slide.
- Default around 6 slides, but adapt to substance. Do not force every deck into a fixed number. Educational slides should stand independently where practical; sequential tutorials and stories can depend on order. Avoid 'as explained on slide 3' and 'next is tool 4' inside artwork. If a sequence genuinely depends on order, use meaningful stage labels rather than slide numbers.

## Absolute rules: NO visible pagination

- Never draw **dots**, progress bars, carousel-position indicators or a mini pagination UI. Instagram provides its own navigation.
- Never show page/slide numbers or counters on the artwork: no `1/8`, `3 of 8`, `Slide 4`, numbered corner tags or top-right numbering. These are unnecessary and make slides harder to reorder.
- A count that describes actual content is allowed (e.g. `6 free clipping tools`); it is **not** permission to number the slides themselves.
- Internal slide array positions and filenames such as `slide-01.png` are okay for exporting and ordering: they must never be rendered as visible page numbers.

## Content style and visual rules

- Write in clear English or natural, explanatory Roman-script Hinglish (no Devanagari by default), with one concrete takeaway per slide. No robotic hooks, unexplained jargon, generic motivation, filler or clickbait unrelated to the payoff.
- Keep headlines short and readable at phone size; pair them with brief specific body copy, not walls of text.
- Prefer real product UI/screenshots, clean diagrams and credible examples; for creator clipping topics, use recognizable creator references only when accurate and appropriate, not as endorsements.
- If using Shubham's portrait, **preserve the actual face and identity**, glasses, beard and proportions. Do not substitute a random person. Follow the approved Founder Fieldnotes identity or explicitly approved alternative.
- Generate and inspect each slide at full independent approved export resolution. Never generate one giant collage and crop it into low-quality slides.
- Preserve consistent margins, type, logo placement and hierarchy; allow each slide's illustration/layout to vary with the information.
- Avoid overlaying text on crucial screenshots, clipping Roman-script text, or putting essential copy at the very edges.

## Search-first captions and descriptions — no hashtags by default

For Instagram carousel/Reel/post captions, YouTube descriptions, Shorts descriptions, Facebook descriptions, and related social copy:
- **Do not generate hashtags or hashtag blocks by default.** No trailing `#SEO #DigitalMarketing` lists. Only add hashtags if the user explicitly requests them for that specific deliverable.
- Instead, identify the relevant **search phrases people actually use** for the subject and audience. Put the primary phrase naturally in the opening 1–2 lines, and weave 2–5 closely related terms into useful sentences where relevant. For example: "Digital marketing for beginners", "SEO basics", "Google Ads", "Meta Ads" and "content marketing" belong in explanatory sentences, not keyword dumps.
- Prioritize clear human-readable value, natural English/Roman Hinglish, accurate terminology and one strong relevant CTA. Never stuff repetitive keywords or append an artificial list labeled "SEO keywords".
- Match each platform and actual asset: Instagram captions should lead with a strong hook + concise teaching + one CTA; YouTube descriptions should start with the precise video topic/search intent, then summarize what viewers learn and include only real resource links/chapters when provided; Facebook copy should read naturally rather than copy-pasting hashtags.
- Don't invent search volumes, trending terms, ranking guarantees or unsupported claims. Treat suggested terms as topical relevance unless research supports stronger assertions.
- Preserve proper names; avoid Devanagari unless explicitly requested.

## CTA decision — growth-first, topic-dependent (mandatory)

For personal-brand organic carousels, evaluate CTA candidates in this default strategic priority order: (1) Share/send to a relevant person, (2) Save, (3) Follow for a specific future benefit, (4) Meaningful discussion comment, (5) Keyword comment for a genuinely available resource, (6) Profile/resource visit or relevant conversion, (7) Like. This is our editorial priority, NOT an official Instagram ranking order or a guarantee of reach. Sends per reach is a useful distribution signal; never promise virality or invent ranking weights. Reference: https://www.socialmediatoday.com/news/instagram-shares-algorithm-insights-2025/738034/

Choose exactly ONE primary CTA before writing the storyboard. Evaluate whether a specific recipient would benefit from receiving the post. Prefer Share for comparisons, useful warnings, mistakes, relatable insights, business ideas and transferable founder lessons. Prefer Save when the strongest value is future reference (cheat sheets, formulas, checklists, tutorials). Prefer Follow when there is a credible recurring content promise. Use discussion comments only for genuine questions; keyword comments only when the resource exists and delivery is configured. Use profile visits only when the destination is relevant. Do not force sharing or use engagement bait.

In every storyboard state the chosen CTA, why it fits the topic, the intended recipient or future use, and the exact closing slide and caption wording. Design the entire narrative to earn that action, not merely ask for it at the end. Match the caption to the same single CTA. For sharing, name a relevant recipient and benefit: "Ye us dost ko bhejo jo ads chalane ki planning kar raha hai." Avoid generic "share with everyone", stacked CTAs or tagging pressure. Measure shares/reach and non-follower reach/reach for share-first experiments; saves/reach for reference posts; follows/views or follows/reach for follow objectives. Compare similar posts in comparable time windows; no fabricated analytics. This section overrides earlier generic CTA selection rules.

## Rendering method and independent final artwork (mandatory)

- **Hybrid editorial rendering is mandatory for final carousels unless the user explicitly approves approximate typography for that asset.** Use ImageGen only for artwork when needed and real fonts for text via a capable HTML/CSS/SVG or native renderer. Pure deterministic design is permitted when appropriate. Full ImageGen is concept-only unless the user explicitly approves approximate typography for that asset; never silently switch approved art direction.
- **Generate one actual independent slide per request/output.** Do not ask ImageGen for a contact sheet/grid/collage of slides. Never crop a single multi-slide generated collage into deliverable slides. If a result contains more than one slide, reject it and regenerate the individual slide.
- Match the chosen Instagram aspect ratio (prefer organic 3:4 where compatible, otherwise 4:5); produce and inspect a full-resolution asset for each slide. Crop/resize only as needed for export AFTER image generation, without substituting designed content.
- For covers using Shubham's portrait, use his supplied or saved reference image and preserve facial identity; if a reference is inaccessible, do not use a fabricated lookalike. Ask for a photo or make a text-first cover.
- Use the approved aesthetic (optionally creative workstation/cafe photography when appropriate) and consistent type, spacing and palette while keeping layouts individually tailored.
- Keep copy concise and inspect every final slide for exact text; correct defective type separately or regenerate only the affected artwork.
- No visible pagination, counters, decorative dots or top-right slide numbers. Instagram supplies pagination.

## Approved production workflow

1. Verify this exact deck's user-approved, versioned storyboard exists; otherwise **STOP at the planning gate above**.
2. Reuse an already approved cover if it exists; otherwise produce the authorized standalone cover candidates using the selected method. Verify the selected cover as the first pilot image.
3. Produce the first interior image independently as the second pilot image, QA both, then render each remaining approved-ratio poster separately. If using ImageGen, isolate each asset or full-poster call. Never create collage/grid images or put the whole deck in a generation prompt.
4. Inspect each finished output against the locked exact slide text: facts, spelling, mobile readability, layout, consistent visual identity and one final CTA. Recreate only defective slides.
5. Export individual PNGs and optional ZIP; packaging/resizing and deterministic final composition are allowed; verify actual export dimensions and fonts.
6. Register as generated-unpublished, not published; await real URL and actual metrics for status/experiment tracking.

## Learn from actual results

Check Instagram Account Status/recommendation eligibility if non-follower distribution is unusually low. Compare reach from followers vs non-followers, impressions/views, saves, shares, comments, and profile activity where Insights makes them available. Interpret low reach cautiously; do not infer a shadowban from one post. For the next carousel, change a testable variable (hook, subject, specificity, visual clarity or CTA) rather than guessing an 'algorithm hack'.

## Pre-publish gate

Do not publish or deliver as final unless:
- [ ] A non-follower can identify topic and payoff from the cover.
- [ ] Independent second hook, stranger, thumbnail and distinctiveness tests pass.
- [ ] The cover has a noticeable, readable swipe cue.
- [ ] Each middle slide earns attention and is free of positional references.
- [ ] Exactly one opening slide and exactly one closing/CTA slide.
- [ ] No visible dots, pagination, counters, slide numbers or progress markers anywhere.
- [ ] The closing CTA is one clear action; no last-slide swipe arrow.
- [ ] Claims, tools, screenshots and any offered links are verified.
- [ ] All PNGs are independently high-resolution, readable and visually consistent.
- [ ] The caption reinforces the exact same promised value and CTA.

## Mandatory carousel typography gate (2026-12-04)

- Before any carousel cover or interior, fetch the latest canonical GitHub AGENTS, carousel skill, design director and typography library. An installed snapshot is not sufficient. If canonical access fails, disclose and stop final production rather than silently using stale rules.
- Audition two or three relevant curated pairings using the actual headline; choose and record family, exact weight/style, source, license, local file and intended role. Do not default repeatedly to Anton + Manrope. Lock one pair across the deck unless the user approves a change.
- Use actual licensed font files for every final carousel, including covers. Generate text-free artwork when needed, then composite exact typography with HTML/CSS or another deterministic renderer. Full ImageGen typography is concept-only, unless the user explicitly requests an approximate-font exception for that specific asset; never describe it as exact typography.
- Reuse the existing Content Studio Assets/fonts library (CONTENT_STUDIO_ASSETS override). If missing, acquire only required open-license fonts from official upstream, retain license/source and checksum, cache locally for reuse; no proprietary downloads without verified rights. Do not commit font binaries or add a competing asset library. Use the existing setup_assets.py workflow where supported; otherwise document the exact local acquisition in the project. If fonts or renderer are unavailable, report the blocker rather than silently substituting or delivering an approximate final.
- Before export verify font files, intended weights, glyph coverage (including ₹ and arrows), actual rendered font resolution (browser platform-font inspection or equivalent), no fallback/synthetic styles, no overflow, safe margins and phone-size readability. Record font pair, renderer and QA evidence in the existing production log. Do not mark final if any gate fails. A prompt containing a font name is not evidence of actual font use.

## Creative quality gate — concept before typography (2026-12-04)

Apply the [concept-first cover production and revision gate](../references/shared/design-system/DESIGN-DIRECTOR.md) and read the [confirmed design feedback](../references/shared/design-system/feedback-and-references.md) before each cover and revision. Keep the existing storyboard approval and exact-font gates.

- Establish one topic-specific hero visual and integrated headline composition before font auditions or artwork generation. For suitable founder stories, an oversized physical symbol/word interacting naturally with the creator can be a strong option; vary the metaphor, pose, setting and palette by topic rather than templating the approved ZERO cover.
- Reject a presentation-like result even if technically correct: disconnected text/photo regions, arbitrary bands/boxes, unnecessary dividers, weak hierarchy, awkward portrait crop or lack of a memorable focal idea. Compare actual outputs at thumbnail size, not just prompts.
- If the user rejects the creative direction, document that rejection in the existing production log and evaluate at least three materially different concepts internally before retrying. Do not recycle the rejected door/blueprint or another failed metaphor with merely a font/color change. Technical corrections to approved artwork should instead preserve its strengths.
- Preserve approved hook, no-spoiler promise, crop-safe composition and theme. Do not move to interiors until the cover is selected and the relevant final-production checks pass. User approval of a visual concept does not itself verify exact font files or authorize an approximate-font exception; disclose unresolved verification rather than claiming a completed technical gate.
