# HyperFrames effects and motion graphics

Start from the job the viewer needs done. A camera move directs attention, a callout explains an action, and a chart or reveal delivers proof. Use one dominant motion beat at a time. Keep ordinary cuts and caption changes quiet. Land readable text before the next idea arrives. Compare two treatments on a representative shot when the direction is open.

## Choose from the existing library

Browse **Hyper Effects** for a move on one shot and **Motions Lab** for direction across a sequence. Point to the example and name what to borrow, such as its title entrance, its camera movement or how long it holds on the result. Use the **Catalog** to find an editable block or component, or check the [house effects showcase](../effect-index.md#local-animated-showcase) for a familiar treatment.

| Moment in the edit | Start here |
| --- | --- |
| A product action the viewer needs to follow | Use the real screen recording and mark the exact click with `screen-walkthrough` or a restrained crop. Hold on the result. |
| A talking-head hook where the words matter | Try `presenter-title` for one short phrase. It needs a synchronized foreground cutout. |
| A result the viewer should remember | Build `glass-chart` from measured values, or use `marker` to guide the eye to the original screenshot. |

For a brief, name the spoken line or source action, the job of the effect, and what must stay visible. For example, compare a clean crop and a phone frame on the same moment the DM arrives. Use the same real recording in both and give the result time to read.

## Choose how to build it

| Task | HyperFrames approach |
| --- | --- |
| Trim, crop, reframe, fade, speed change or volume | Start with the desktop clip controls or supported timeline edits. Check the source offset and inspect both sides of the edit. |
| Captions, titles, UI cards, lower thirds, diagrams and transitions | Search the registry by visual intent with `npx hyperframes catalog --query "<effect in English>" --json`. Use `npx hyperframes add <name>` to bring the chosen item into the project as editable source. Mount a block as a subcomposition or integrate a component's markup, styles and motion into the scene. Check the catalog item's dependencies and license when reusing it. |
| Brand-specific animation or a live-footage treatment | Build a seekable HTML/CSS/GSAP scene. For camera moves, transform the selected shot within a clipped frame. For behind-subject effects, stack the synchronized plate, graphic and matte. For grades, grain and blur applied to footage, use the HyperFrames media-treatment workflow and retain the original source. |
| Animation that needs a drawing or 3D runtime | Use a seekable SVG, Canvas, Lottie or WebGL implementation as appropriate. Verify several out-of-order frame seeks and make sure the effect plays within the project at delivery size. |

Use the [catalog routing](../effect-index.md) for the house looks. Adapt the visual to the selected shot and canvas, preserving the motion that makes the effect recognizable. Put reusable colors, wording, numbers, media and key positions in variables or clear named controls. Keep media, fonts, custom scene files and timing with the project. Promote a recurring look into the skill after it has passed review on real footage.

For product demos, look up `settings-toggle-flow` for settings, `cursor-zoom-follow` for an active control, and `lt-clean-bar` for a simple lower third. Check the installed version's recipe before wiring it in.

## Creative quality gate

Before adding effects, choose a visual direction appropriate to the actual video (high-energy explainer, premium tech, editorial story, documentary proof, tutorial or minimal long-form). Map each major spoken beat to its visual job; prefer actual demonstrations and evidence over decorative graphics. Compare a representative hook or explanation in two treatments when the direction is open. Use intentional typography, composition, color, depth, timing, easing and sound rather than stacking generic effects. Do not force a visual change onto every sentence.

Prefer native editable registry components or project-local authored HTML/CSS/GSAP; use SVG, Canvas or 3D only where the visual job benefits. Keep a distinction between a catalog recipe, an implemented component and a component verified on real footage. Promote components only after playback and manual-correction checks; record useful visual reference, configurable controls, source timing, dependencies, and vertical/landscape suitability. Never claim a procedural element is visually editable unless checked in the actual editor. Preserve stable IDs and existing desktop overrides.

## Author editable layers

- Anchor the effect to the frame that matters. Record the source clip and cue, what enters, when it lands, how long it holds and where it clears. For multiple actions, give each action its own source event. Snap cut points and action cues to the project frame grid.
- Write timed clips in HTML with stable IDs, `data-start`, `data-duration` and dedicated lanes. Use CSS `z-index` for stack order. Use source trims through `data-media-start`. Keep a sampled patch, matte or duplicate plate in sync with its original video and keep duplicate picture layers muted.
- Give each custom animated composition one paused GSAP timeline registered by its composition ID. Use local composition time and explicit starting states. Animate a child of a timed clip for entrances and exits. Reserve timers, unseeded randomness and independent media playback for workflows outside the video render.
- Drive effect motion with transforms, opacity or the appropriate canvas or shader parameters. Use a quick settle for callouts, a controlled ease for camera movement, and clean exits before the next cut. For UI graphics, hold on the resolved state long enough to read it. Make each sound cue an editable clip at the visible action.
- Preserve the real camera framing and real product UI. Keep graphics clear of the face, cursor, platform controls and important UI labels. Inspect alpha edges, blur and textured overlays over both light and dark footage.

## Verify the effect in context

Check the first visible frame, the fastest motion, its settled read, the last visible frame and both sides of neighboring cuts. Snapshot the busiest overlap with the actual caption and crop. Play with sound to check action sync, and seek backward or reopen the project to verify repeatability. Recheck effects that end at a cut or use a second video layer after any trim. For a requested export, check the same states in the decoded file.

[HyperFrames animation contract](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes/SKILL.md) · [Registry workflow](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes-registry/SKILL.md)

## Choose the direction from the footage

| Format | Editorial and motion direction |
| --- | --- |
| Creator Reels and Shorts | Open on a consequence or striking proof. Move on the spoken turn and keep the payoff visible long enough to read. |
| Premium technology | Start with a credible product interaction. Let type, deliberate pacing and small state changes frame the real interface. |
| Business explainers | Structure each graphic around one relationship. Use sourced numbers, stable units and transitions that clarify movement between states. |
| Founder storytelling | Keep the performance and natural pauses. Add evidence such as a real screen capture, note or quote at the moment it changes the story. |
| Documentary and case studies | Establish time, place and provenance. Use restrained typography, tonal consistency and sound that carries across scene boundaries. |
| Software tutorials | Preserve cursor continuity. Zoom toward the control only when needed, and keep the facecam clear of the demonstrated interaction. |
| Courses | Show the model, then the worked example. Use stable text hierarchy, sufficient reading time and distinct practice beats. |
| Long-form YouTube | Vary scene density across sections. Reserve stronger motion for changes in stakes, chapter resets and proof reveals. |

Draw from Vibha-inspired timing, card staging and presenter layering when they clarify the idea. Search the official registry for relevant shapes and choreography before authoring a bespoke effect. Candidate references include `type-match-cut`, `browser-device-stage`, `marker-highlight`, `grade-split-reveal` and `animated-bar-chart`. Keep demonstrations tied to actual proof and sustained words tied to the source clock. Match audio cues to visible state changes. Review dialogue with music and ambience, then verify level and sync on export when requested.
