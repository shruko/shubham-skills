# Visual design director

Shared visual rules for personal-brand Instagram carousels, Reel covers, YouTube thumbnails and standalone video graphics. Follow the specialist skill's platform dimensions, approval gates, and renderer-specific requirements. This guide supersedes older ImageGen-only requirements and generic appearance instructions for static social artwork, not the approved storyboard, existing brand identity, or HyperFrames implementation.

## Creative direction before production
- Identify one audience, promise, emotion, focal point and real reason to continue. List what the cover must NOT reveal (including props, labels, logos, rankings, answers and the final result).
- Evaluate at least three genuinely different metaphors internally (subject interacting with an object, meaningful environment, evidence-led editorial, typographic or scale contrast). For a new carousel, retain the existing FIVE presented cover concepts and user approval/selection gates. Don't substitute internal scoring for user approval.
- State exact hook, subject role and natural pose, composition, palette, type pairing, source assets, renderer, and motif carried into interior slides. A strong cover is not simply a photo below a big headline.
- Choose one hero visual, a deliberate reading order, clear space around headline, a restrained handle and a platform-appropriate CTA. Avoid unrelated decorations. Do not invent claims, screenshots or social proof.
- Keep a carousel's chosen cover as the theme anchor. Founder Fieldnotes remains the default brand mode; cream/cobalt/yellow is an approved-series option. Do not force every topic into miniature 3D worlds.

## Style selection
| Mode | Best for | Layout / art direction |
|---|---|---|
| Founder Fieldnotes | Founder insights, lessons | Asymmetric annotated notebook, thin rules, editorial serif or strong sans |
| Business editorial | Business opportunities, covers | Oversized flat type and one original photo or prop |
| Evidence Lab | Software tutorials, results, comparisons | Verified screenshot, caption, restrained evidence labels |
| Minimal statement | Strong opinion, concise concept | Typography, generous negative space, one graphic |
| Creative collage | Curiosity hooks, story covers | Intentional cutouts, tactile paper, shadows consistent with light |
| Bento comparison | Tool collections | Align a few purposeful panels; avoid card overload |
| Hybrid 3D editorial | Technical metaphors, workflows | One refined realistic object or miniature scene, flat typesetting |
| Diagram-led | Processes, roadmap, cheat sheets | Clean vector diagrams, precise labels, meaningful arrows |

These are compositional modes, not rigid templates. Reuse brand signals while varying structure for content. Do not copy another creator's recognizable artwork or claim an unreviewed reference is approved.

## Typography and layout
Read [Typography](typography.md) for curated type pairings, local font use, and actual-size proofing. Lock the chosen pair, sizes, weights, leading and tracking before the pilot.
- For 1080px-wide carousel canvas, starting points: 100px safe text margins, 6 columns, 24–32px gutters, spacing increments 8/16/24/32/48/64/96px. Preserve platform-specific crop requirements for other formats. Never shrink all text to solve an overloaded slide.
- One dominant headline, one readable supporting level, consistent text alignment, enough whitespace, selective accent. Avoid heavy bevels, all-caps paragraphs, faux italics, arbitrary tilted text, thick borders and repeating glossy boxes. Use rules, alignment and scale instead.
- Keep actual text, icons, handles, numbers, CTA and data separate from generated art by default. Real vector icons or licensed official assets; verified screenshots only. Use simple, accurate labels for illustrative UI.

## Rendering strategy — no manual editing required
1. Plan approved copy and art direction, then choose the least complex method that delivers strong creative quality. For direct production default to hybrid: generate text-free illustrations or reference-based artwork only as needed, use original photos or diagrams where better, typeset with actual fonts using HTML/CSS/SVG or an available deterministic renderer, and export independent PNGs. HTML/CSS + Chromium/Playwright is a recommended portable route, not a claim that a new renderer is already installed. Reuse existing capable renderers instead of adding tooling for its own sake.
2. For a cinematic cover, text and image must be composed together from the planning stage (intentional space, overlap, crop, scale and visual rhythm). Don't simply stick a title above a generic portrait. For carousels, only if the user explicitly approves approximate typography for that asset, full ImageGen is permitted with exact approved copy, explicit font-style instructions and strict review. Never describe AI-drawn letters as real font rendering. Correct typography separately if necessary.
3. Pure deterministic design is preferred for dense notes, tables, comparisons, formulas and text-led diagrams. Do not add AI illustrations just to use AI. Use one visual generation call for one isolated asset or poster, never a multi-poster sheet. Maintain existing manual prompt-pack option when the user wants copy-ready prompts; do not make the user manually edit anything to receive a direct-production deliverable.
4. Deliver ready-to-publish independent PNGs and requested source/ZIP/caption. Verify dimensions, crop, actual font loading, overflow and sequence. If the renderer or original asset is unavailable, state the exact blocker and use a supported method only if it can pass QA; do not claim export or require a design editor as the default.
5. Preserve approved images and revise only failed elements. Record actual renderer, design pair and approved style in project notes; do not introduce new tracking systems.

## Portrait coherence (hard gate)
- Use a real supplied or saved identity reference for any cover likeness; do not invent a substitute. Prefer original photography/cutouts when possible. Match head yaw/pitch/roll with neck and shoulders; one coherent camera perspective, scale, posture, light direction, skin color, depth and contact shadows. Evaluate the whole subject rather than the face alone.
- For a reference-based pose edit, plan head, torso and gesture together. Avoid pasted frontal face on rotated torso, disconnected neck, disproportionate head, unnatural joints, duplicated limbs or distorted grip. Check hands/prop contact and occlusion. Compare against the reference; if the pose cannot be made coherent, simplify the action or return to a real photo, not a face-swap approximation.
- Creative variation means meaningful action, expressive role or visual metaphor, not compulsory exaggerated poses. Preserve natural identity without beautification or reshaping.

## Anti-generic / anti-AI aesthetics
Prefer natural lighting, tactile materials, clean editorial type, purposeful asymmetry and realistic scale. Avoid generic robots, glowing conveyor factories, unnecessary neon outlines, plastic finish, random sparkles, fake handwriting, overly saturated gradients, gratuitous 3D lettering, repeating badges and identical rounded panels. One intentional effect is fine if it helps the idea. A technically clean but bland cover also fails art direction.

## QA and revision
Inspect actual final PNGs (not just prompts) at native size and phone-preview size, and in the intended profile crop. Hard fails override any score: wrong copy/facts/tool names, wrong visible content numbering, missing/duplicate slide, clipping/overflow, poor contrast, mismatched identity/pose, fabricated evidence, spoilers, wrong dimensions or multiple posters in one image. Fix, recheck, preserve accepted work. Do not claim an automated visual check was run if it was not.
Subjective review rubric: concept 20, typography/readability 20, hierarchy/composition 15, attention at thumbnail size 15, portrait/visual coherence 10, curiosity without spoilers 10, brand consistency 5, technical accuracy 5. Aim for 90/100 internally, not a measured audience score or a guarantee of engagement; apply the existing editorial rubric independently. Do not assign artificial precision to uncertain visual judgment.
See [feedback and reference practice](feedback-and-references.md) for concrete lessons.

## Mandatory carousel typography gate (2026-12-04)

- Before any carousel cover or interior, fetch the latest canonical GitHub AGENTS, carousel skill, design director and typography library. An installed snapshot is not sufficient. If canonical access fails, disclose and stop final production rather than silently using stale rules.
- Audition two or three relevant curated pairings using the actual headline; choose and record family, exact weight/style, source, license, local file and intended role. Do not default repeatedly to Anton + Manrope. Lock one pair across the deck unless the user approves a change.
- Use actual licensed font files for every final carousel, including covers. Generate text-free artwork when needed, then composite exact typography with HTML/CSS or another deterministic renderer. Full ImageGen typography is concept-only, unless the user explicitly requests an approximate-font exception for that specific asset; never describe it as exact typography.
- Reuse the existing Content Studio Assets/fonts library (CONTENT_STUDIO_ASSETS override). If missing, acquire only required open-license fonts from official upstream, retain license/source and checksum, cache locally for reuse; no proprietary downloads without verified rights. Do not commit font binaries or add a competing asset library. Use the existing setup_assets.py workflow where supported; otherwise document the exact local acquisition in the project. If fonts or renderer are unavailable, report the blocker rather than silently substituting or delivering an approximate final.
- Before export verify font files, intended weights, glyph coverage (including ₹ and arrows), actual rendered font resolution (browser platform-font inspection or equivalent), no fallback/synthetic styles, no overflow, safe margins and phone-size readability. Record font pair, renderer and QA evidence in the existing production log. Do not mark final if any gate fails. A prompt containing a font name is not evidence of actual font use.

## Concept-first cover production and revision gate (2026-12-04)

Creative quality and technical typography are independent mandatory gates; neither compensates for the other. Plan the hero visual and text composition together before selecting fonts or generating artwork. A technically correct but dull layout is not a successful cover.

- For founder/business hooks, consider a premium editorial photograph with one oversized topic-specific symbolic object or physical word (e.g. a cobalt ZERO sculpture for starting from zero). Treat this as one optional art direction, not a mandatory template. A meaningful prop, realistic scale contrast, tactile finish, natural contact shadows, restrained accents and a clear headline can communicate the premise without revealing the answer.
- Reserve purposeful space for text during artwork generation; preserve the scene's light, depth, visual rhythm and interaction when adding real typography. Do not flatten the image or unnecessarily crop the subject to fit a rigid text area. If the composition fails, revise the artwork/layout together rather than changing only the font.
- On creative rejection, record the rejected concept and visible failure in the existing project production log. Distinguish a technical defect from a rejected art direction. For the latter, evaluate at least three fresh metaphors internally and select a genuinely different scene/hero object/pose/layout before retrying; do not repeat a rejected metaphor with cosmetic changes. Keep approved copy, ratio, brand constraints and no-spoiler promise.
- Reject presentation-slide aesthetics on covers: disconnected text block and photo, generic flat header/footer bands, redundant rules, arbitrary colored rectangles, weak scale contrast, and a collection of competing props. These are not blanket bans on clean typography, editorial rules or functional highlights; reject them when they weaken the composition.
- Inspect at phone thumbnail size and actual profile crop: topic legible in two seconds, one dominant focal hierarchy, natural portrait/prop integration, intentional text-image relationship, distinctive visual idea, adequate safe margins, restrained branding and swipe cue, no spoilers. Compare revision with the last stronger version; do not deliver a downgrade merely because the fonts are real.
- Preserve exact-font requirements for final production. An approved AI-rendered creative reference may establish visual direction, but its font names cannot be verified from appearance alone. If exact-font composition cannot preserve approved creative quality, disclose the conflict and retain it as a concept/reference unless the user explicitly authorizes that specific approximate-font final. Do not claim typography verification or automatic audience performance.
