# Local template library

The full library lives in [`assets/library/`](../assets/library/) inside this skill. Use it directly from the checkout or installed copy. The catalog, source decks, design notes, runtimes, gallery screenshots, and maintenance scripts are local.

## Select and adapt

1. Match a new deck against the local [catalog](../assets/library/index.json). Use occasion and audience first, then density, tone, and light or dark scheme. Look through a relevant screenshot or content layout. `blue-professional` is a starting point for a conventional B2B pitch. An existing course design takes precedence over the catalog.
2. Read the chosen folder's `design.md` and `template.html`. Copy the HTML and sibling assets needed by the player into the destination. Extend the selected layout system for new slide purposes. Replace demo copy, numbers, brands, and charts with the deck's real material.
3. For `cartesian`, `coral`, and `retro-windows`, copy the bundled [Chart.js runtime and license](../assets/library/runtime/chart.js/) alongside the exported deck and adjust the script path if the original directory structure changes. Some templates request Google Fonts and use fallback fonts when the service is unreachable. For exact offline typography, package the selected fonts and their licenses with the deck, update the CSS, and verify it offline.
4. Include the [template license](../assets/library/LICENSE) when redistributing copied templates or substantial portions. Preview the actual project copy so relative asset paths are tested.

## Maintain the catalog

Keep each layout in its own folder with `template.json`, `design.md`, `template.html`, and any assets it needs. Run `node assets/library/scripts/build-index.mjs` from the skill directory after a metadata change. A new or revised layout should be previewed with realistic content and have a representative screenshot when it materially helps selection.

The starting snapshot is [Zara Zhang's beautiful-html-templates at e5e204fb](https://github.com/zarazhangrui/beautiful-html-templates/tree/e5e204fb1f3b06290846e7dcd7aceddabeceec8c), MIT licensed. The original agent instructions are preserved as [reference](../assets/library/AGENTS.reference.md). This skill's workflow governs deck authoring. Three template HTML files use the local [Chart.js 4.4.7](https://github.com/chartjs/Chart.js/tree/v4.4.7) bundle, which carries its own MIT license.
