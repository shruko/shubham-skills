# HyperFrames captions

Caption every spoken section of an Instagram Reel or YouTube Short, including excerpts from long-form, unless the user explicitly requests a caption-free short. Keep timed text editable in the project and visible in the delivered video. Titles, chapter labels and keyword callouts serve separate roles. Review the exported cut for missing phrases after trims, and clear captions during actual pauses.

Choose caption font family and weight, color, backing and motion from the video's visual direction. Match the established palette and typography where they support readability. Pick a complementary reading face when the display font is too dense for dialogue. Set a consistent treatment within each version and use animation and emphasis selectively. On a cross-platform edit, check both platform previews and use destination-specific placements or versions if their controls or crops interfere.

Review the recognized speech against the take. For Hindi/Hinglish use readable Roman Hinglish unless the brief specifies another writing system. Keep code, product names and numbers as the viewer needs to read them. Break lines on phrase boundaries, keep related words together, and preview the longest cue at phone size. Prefer two lines at most for short-form delivery, and keep critical text away from the platform controls and the presenter's mouth.

| Preset ID | Treatment |
| --- | --- |
| `highlight-pop` | Archivo Black with a short accent pop on the aligned word |
| `soft-pill` | Montserrat on a soft pill with an active word fill |
| `editorial` | Italic Instrument Serif with a printed marker accent |
| `condensed-impact` | Condensed Anton with brief uppercase emphasis |
| `mono-reveal` | Space Mono with forward reveal and word cursor |
| `minimal-premium` | Restrained typography for interviews and long-form |
| `kinetic-type` | Compact phrase entry and optional aligned word scale |
| `keyword-spotlight` | Focused color and backing for the timed keyword |
| `editorial-mixed` | Neutral reading face and italic display accents |
| `dynamic-stack` | Compact two-line phrase blocks and short kinetic entrance |
| `clean-tech` | High-contrast panel with a technical edge accent |
| `cinematic-reveal` | Soft, short directional reveal and wider tracking |
| `marker-emphasis` | Warm marker treatment on the aligned word |
| `glass-style` | Translucent dark glass with a readable stroke and backdrop |

Set `captionPreset` for the edit. `captionStyle` accepts `x`, `y` (normalized position), `scale`, `color` and `accentColor`. A cue can override those fields or select its own `preset`. Use `wordIds` for aligned words and phrase timing when alignment is incomplete. A simple keyword cue can use `treatment: "keyword"` and `keyword`. Preview the exact words, motion and background in the native composition. Compare two looks on the same spoken beat when the direction is open.

For keyword-only emphasis, choose the one displayed word that carries the meaning and link it to the aligned source word. You can still supply `wordIds` for every word. The chosen keyword gets the accent, and styles with a word-by-word reveal can still use the other timings. If its source time is missing, use reviewed phrase timing.

The assembler writes each cue as a real timed text element. Studio exposes cue controls according to the installed editor version. If manual text edits replace the spans, keep the approved wording and use the phrase's timing until the new words are aligned. After moving, trimming or splitting speech, read back cue timing and listen through the nearest joins. Rebuild word timing for changed text rather than reusing IDs by position.
