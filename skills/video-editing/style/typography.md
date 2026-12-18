# Typography and on-screen text

Choose type by the text’s job, the footage and the delivery size. Compare options in the [style preview](../workflow.md#explore-the-editing-style).

| Job | Starting choice | When to use an alternate |
| --- | --- | --- |
| Spoken captions | Montserrat Bold or Open Sauce One SemiBold/Bold | Try Blacklist on a representative caption when the exact licensed face is installed and the brief benefits from the look. Compare it with the sans-serif at phone size. If it reads clearly through fast speech, it can carry most captions in that video. |
| Short hook or verdict | Montserrat ExtraBold or Open Sauce One ExtraBold | Try Anton or Bebas Neue for a short display line that needs a compact shape. Check wider words, numbers and the wrapped line before committing. |
| Product walkthrough, screen labels and supporting copy | Open Sauce One Medium/SemiBold, Inter, or Montserrat Medium when available | Use a clean sans-serif with clear number shapes. Match the weight to the footage and check that labels stay distinct from the app's own UI. |
| Story title or quote | Playfair Display, or licensed Blacklist if available | Try a serif when it supports the tone. Pair with a readable sans-serif for denser supporting lines. |
| Devanagari | Noto Sans Devanagari Bold when available | Check shaping, vowel marks, conjuncts and mixed Latin text in the actual editor. |

Blacklist by Great Studio is a commercial caption option. Test it when a licensed copy is available. Verify the family and weight in the editor.

For most edits, use one main family and an optional second family for a distinct role. Set hierarchy with size, weight, line breaks and contrast. Keep Roman Hinglish captions upright by default. Preview a fast line, the longest line, and a cue with a brand name and ₹ at phone size. Check the actual timeline or render for glyph substitutions, wrapping, cramped spacing, safe margins and face or UI overlap. Save the chosen family and weight with the project when reproducibility matters.

## Font sources and editor checks

Use the [local asset library](../local-assets.md) for stock fonts. Package selected fonts under `assets/fonts/` and declare their family, weight and style with `@font-face`. Preview the real wording on the busiest shot at phone size and allow enough time for comfortable reading. Use a single expressive accent face with a neutral reading face when the story benefits from that hierarchy. Preserve font licenses with distributed assets.
