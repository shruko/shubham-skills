# Instagram carousel visual design — editorial rendering after approval


## Original face-led, topic-driven cover quality gate (mandatory)

Treat the cover as the opening scene of this specific story, not a template. Use Shubham's authentic supplied or saved face reference unless explicitly waived for this deck. Preserve identity and natural proportions. Integrate the creator into a meaningful role, action or relationship with a focal object, setting, evidence or visual contrast that communicates the topic. Choose the creative treatment to suit the subject: a cinematic scene, practical demonstration, editorial portrait with meaningful props, annotated evidence, comparison, visual metaphor or playful exaggerated scale may all work. Surrealism, craziness and unconventional imagery are optional, never mandatory. Do not default to a stock desk, portrait beside text, pointing at a checklist, floating logos, or a course-ad layout. Do not reveal any answer items, tool names, logos or rankings on the cover; establish the benefit and a genuine reason to swipe.

For each proposed cover concept specify exact hook, optional short payoff line, creator role/pose/expression, dominant focal object or scene, composition, topic-specific motif, palette and typography, and how the motif translates into the interior educational slides. Keep one dominant focal point, concise legible headline, restrained handle and visible swipe cue. Protect key text and face within central crop-safe placement, with at least 100px safe margins for critical text on a 1080px-wide canvas; inspect actual preview crops. Follow the approved language and dimensions. Do not invent claims or imply guaranteed results.

Before accepting a rendered cover, compare it against the selected concept and exact approved copy, face reference, topic relevance, focal hierarchy, mobile readability, crop safety, and theme continuity. Reject a generic substitute even if technically attractive; do not proceed to interiors until the user selects a conforming cover. The approved cover's actual palette, typography and motif become the deck-wide theme. This quality gate takes precedence over conflicting older cover guidance; preserve the existing five-concept planning and approval/selection gates.

## Precondition

Read [shared design director](shared/design-system/DESIGN-DIRECTOR.md) and [typography library](shared/design-system/typography.md). Use hybrid by default for direct production; full ImageGen prompt packs remain supported. Read `../SKILL.md` and `content/projects/templates/storyboard.md`. **Do not generate cover, preview, mockup, trial image or final slide before the user approves the entire storyboard and visual system.** This design file is a reference, not authorization to generate.

## Default after storyboard approval: manual one-poster prompt pack

Produce **exactly N fully self-contained copy-paste prompts for N approved images** before any image generation, unless the user explicitly requests direct generation. Each prompt repeats the full palette, exact on-image text, one topic, layout, literal approved dimensions and no-collage/no-pagination rules. Never write "same design as previous" because each prompt must work in a separate fresh chat. Label prompt order only outside its copyable text. Cover alone uses a user-provided/saved authentic face reference; infographic-only prompts must say no portrait. Check all N prompts against the storyboard, calculations and single final CTA. Once images are manually generated, audit uploaded images together and request precise edits only where needed.


## Approved cover is the deck-wide theme anchor (mandatory)

After the user selects the final cover, extract and lock its actual dominant background family, primary and secondary colors (literal hex tokens, estimated if necessary), accent colors, text contrast, typography, texture and signature visual motif. Show the resulting theme briefly before interior production. Every interior slide and its independent prompt must use that selected cover-derived theme, not silently revert to the default cream palette or another preset. Dark cinematic covers require matching dark-toned educational interiors with readable contrast; light covers require matching light-toned interiors. Translate photography into simpler diagrams and cards while retaining the same color family, mood and graphic treatment. Do not copy the cover composition or add portraits to interiors by default. Use the approved cover as the style reference when available; repeat literal theme tokens in every standalone prompt for manual use. If the cover changes, recheck all interior art against the new theme and revise mismatched slides with user approval. QA the full swipe sequence for cohesion and readability. This rule takes precedence over generic default palettes and any earlier permission for cover/interior background mismatch.

## Scroll-stopping opening artwork (mandatory)

The opening image is a creative editorial hook, not an ordinary infographic or paid-ad banner. Integrate Shubham's authentic saved or supplied face into a topic-specific visual story. Preserve identity, glasses, beard, hair and natural proportions; vary pose, expression, costume, role, environment, perspective and scale. Choose the treatment that fits the topic; cinematic storytelling, miniature worlds, oversized objects, surreal scenes and visual contrasts are optional. For example, a platform comparison can use a referee between rival corners or a decision-maker between two giant doors. Do not repeat these examples mechanically across topics.

Present five different concepts with exact short hook and visual direction during planning. After storyboard approval and explicit sample authorization, generate two or three selected candidates independently, inspect each, and obtain the user's final cover choice before generating interiors or finalizing the prompt pack. Only the chosen cover belongs to the final deck. Use one standalone portrait canvas per sample. Preserve mobile readability, recognizable topic, safe margins, handle and subtle swipe cue; avoid promotional button styling, generic portrait cutouts and oversized logos. A cinematic cover may differ from clean educational interiors while retaining brand typography and accents. Creative outside, educational inside.

## Unified visual system

- One independent approved-ratio portrait image per slide; target final approved 1080 × 1440 or 1080 × 1350 PNG.
- Default identity: Founder Fieldnotes, defined in the shared brand guidelines. Repeat the literal approved palette, font roles and motif in every standalone prompt.
- Bold clear headline; concise high-contrast body; legible at small Instagram preview size.
- Consistent safe margins, handle placement, heading rhythm, accent usage, illustration/icon line weight, and overall editorial tone.
- Controlled variation: use diagram cards, real screenshots, comparisons, and photography when they advance the topic. Avoid repeating an identical grid for every slide OR wildly changing backgrounds/typography between slides.
- Shubham's authentic photo is mandatory on the cover unless explicitly waived by the user; use actual user-supplied/saved face reference only (also for other approved photo-bearing slides). Never fake a lookalike.
- English or Roman-script Hinglish. No Devanagari unless the user expressly asks.
- No visible numbers, position counters, dots, fake progress indicators, or decorative pagination. A content number such as "6 channels" is fine, a slide marker like "03/10" is not.
- Opening slide: obvious topic, payoff, credible curiosity and a visible "Swipe →" cue.
- Closing slide: payoff summary plus exactly ONE primary CTA, not a second swipe cue.
- Check every slide's exact words from approved storyboard: no misspellings, cut-offs, bad line wraps, tiny text or changed claims.

## Prevent repeated multi-poster ImageGen failures

**ONE ImageGen call = ONE image = ONE topic = ONE approved-ratio canvas.** This rule is about the actual generation request, not just how a finished collage is exported. A 3×3 collage must NEVER be used, even if it looks complete. Do not crop it into nine images.

Prompt isolation is required: send ONLY the current standalone poster's exact headline, calculation, takeaway, chosen icon/diagram, handle and common colors. Never send the complete storyboard or a description mentioning eight other slides, a nine-slide set, a grid, multiple panels of different topics, or carousel-wide topics. Do not use the phrase "Instagram carousel" in the actual generation prompt. Use "ONE standalone portrait Instagram infographic poster" instead.

The preferred prompt opening is: "Create ONE standalone approved-ratio portrait Instagram educational infographic poster, full bleed. This image contains ONE poster about [topic]." End with: "One continuous poster canvas. No poster grids, collages, contact sheets, thumbnails, multiple frames, pagination dots, page numbers or progress bars." A split comparison diagram *inside* the one poster is acceptable; separate miniature posters are not.

Generate one output at a time (omit `n` or use `n=1`); inspect visually before any subsequent image-generation call. If the output depicts multiple different educational topics, it fails QA even if all topics belong to the approved deck. Retry with a shorter, topic-isolated prompt and no mention of other slides. Two failed attempts trigger a stop and clear incident report, not a whole-deck regeneration or an unapproved method switch.

## Dedicated one-poster ImageGen prompt contract

For each call: **one approved-ratio standalone Instagram poster only**, filling the whole output. Supply only the present poster's exact approved heading, 3–5 concise details, one main infographic or example, and optional one takeaway. Avoid the words "carousel", "deck", "all slides", "slide 4 of 12" in the model-facing prompt. Do not include other slide contents. No contact sheets, miniature page layouts or image-grid previews.

Create **ONE image per tool invocation**, not a tool batch. Perform cover + first interior as a two-image quality pilot, then continue one call at a time. Check each output before the next. At most two failed attempts on a specific image before diagnosing and reporting a blocker; never loop through many collages.

## Image generation and quality gate

1. Research and lock full storyboard + visual rules; obtain user approval first.
2. Render individual slides via the approved hybrid, deterministic or reviewed full-ImageGen method. Don't generate an overview grid/contact sheet or crop a generated collage into slides.
3. Consistently reuse the approved design anchor/style and portrait reference when necessary. Change layout without changing identity.
4. QA each slide as a full-size image and inspect entire swipe order. Regenerate only a defective individual slide, with the same plan.
5. Use real typography and deterministic composition in hybrid production; verify actual fonts, exact dimensions, and visual QA before packaging.
6. Track approved, generated, delivered and published as distinct states. Never assume the uploaded/published state from generation alone.

## Editorial visual direction v2 (mandatory)
Read [editorial playbook](editorial-playbook.md) and [shared brand guidelines](shared/brand-guidelines.md). Lock creative concept, design mode, typography, signature motif and ratio before approval. Prefer 3:4 1080 × 1440 for organic after verifying compatibility; retain 4:5 1080 × 1350 where necessary. Use the literal approved ratio and dimensions in actual prompts, never 'approved-ratio'. Legacy colors are optional for already approved series. Avoid generic repeated card grids, excessive icons and stock desk scenes. Cover must pass stranger, thumbnail and distinctiveness tests; propose five cover text/art-direction concepts before approval and follow the final cover-selection gate. Second slide independently re-hooks. Left-align instructional text; use Z/F reading patterns as heuristics, not rigid rules. Verify actual crop and overlays. The playbook's suggested safe margins are creator guidance, not official specifications. All existing production isolation and approval rules remain mandatory.
