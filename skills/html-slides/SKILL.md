---
name: html-slides
description: Create, revise, and preview browser-based HTML slide decks for courses, workshops, and sales or investor pitches. Use for standalone HTML presentations or slides inside an existing web lesson player. Follow the native presentation workflow when the requested deliverable is PowerPoint or Google Slides.
---

## User-specific defaults

Use the current user’s own brand, language, audience, project configuration and goals. Named Shubham, WinkSend or SEO Course examples are optional profiles; apply them only when explicitly relevant to the user’s request. Never assume personal identity or private workspace access.

# HTML Slides

Build browser presentations that suit how the audience will use them. Follow the existing project and design when the brief names a deck, lesson player, template, or established brand.

## Choose the workflow

- **Existing course or web deck.** Read the project's `AGENTS.md`, any linked authoring guide, and the relevant layouts first. Reuse its scene components, presenter controls, style tokens, and content model. Add a layout when the lesson needs a visual structure the current layouts cannot express.
- **New standalone HTML deck.** Use the supplied brand, design, or reference first. Otherwise choose a suitable design from the [local template library](references/templates.md). Bundle the deck and the assets it needs in the project or output directory.
- **Course or workshop.** Read [course decks](references/course-decks.md) for lesson structure, notes, and practice.
- **Pitch.** Read [pitch decks](references/pitch-decks.md) for audience-specific story, proof, and ask.

## Build and verify

1. Identify the audience, the outcome, and whether the deck will be presented live, recorded, or read on its own. Use the supplied brief and existing design. Compare a cover and one representative content slide when design exploration is requested or a choice matters to the brief.
2. Outline slides by purpose. Choose the visual that explains each idea, such as a connected process, a worked example, a labeled screenshot, a fair comparison, or a sourced chart. Keep the top-level message readable while presenting. Use notes for speaker cues and links for supporting material.
3. Preserve the existing keyboard and presenter behavior. For a standalone deck, take the selected template's player as the starting point. Verify forward and backward navigation and its first and last states. When adding step reveals, make them manual and restore the correct state when navigating back.
4. Open the working deck in a browser. Inspect the cover, densest slide, important reveal or chart, and final slide at the intended viewport. For OBS work, check 1920×1080 and the actual capture area. Verify readable labels, assets, links, and every interaction you changed. Inspect the delivered copy with network access disabled if offline use is required.
5. Deliver the HTML entry point and any required sibling files. Keep per-deck copy, media, and experiments in their project. The skill's [local catalog](assets/library/index.json) and [origin and license notes](references/templates.md) travel with the installed skill.

## SEO Course 2027

Read [course-production](https://github.com/shruko/shubham-skills/blob/main/skills/course-production/SKILL.md) and its curriculum reference for lesson objectives, evidence requirements and live tracking. Use HTML visuals, not legacy NotebookLM or PPT instructions.
