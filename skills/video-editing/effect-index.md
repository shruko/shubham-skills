# Motion effect catalog

[Effects.json](effects.json) is the stable family and variant catalog. All 39 families and 65 variants have native composition generators. The catalog records specific asset slots, labels, copy limits and live-picture requirements. `hyperframes_motion.py` generates editable HTML and paused GSAP tracks using the compiled source-clock events. The showcase is a synthetic fixture. Production use still needs visual review with the real assets.

| Family | HyperFrames treatment and playback check |
| --- | --- |
| `angled-tunnel` | Repeat the card layers in a perspective scene. Drive the camera on a seekable timeline and keep the text legible as it crosses the center. |
| `button-switch` | Animate a layered pill and thumb or adapt a toggle component. Land the state change and its click together. |
| `camera-push` | Keyframe the active shot's scale and position for `fast` or `slow`. Keep the subject framed and check both sides of the join. |
| `card-orbit` | Orbit editable card layers on a bounded timeline. The `slowdown` variant decelerates toward the hero card. Check depth order through the crossing. |
| `card-spread` | Stage supplied cards with per-card rotation and stagger. Preserve the `numbered`, `stack`, `deal` or `phone` arrangement and check asset order and occlusion. |
| `cinematic-grade` | Apply the `cool` or `warm` treatment to the actual shot using media-treatment. Compare skin, neutral highlights and adjacent shots. |
| `comment-thread` | Reveal editable comment rows in sequence. Match the real comment and reply proof where available. Check the nesting, timing and text at delivery size. |
| `cover-type` | Build the `serif` or `bold` typography as editable layers. Hold the final title and check the first frame, intentional crop and contrast. |
| `data-widgets` | Build each widget from the supplied values. Drive counters, bars and labels from the same timeline. Verify final numbers, units and order. |
| `edit-tracks` | Build a stylized timeline with separate lanes, clips and a playhead. Sync the playhead and highlighted clip to the demonstrated edit. |
| `face-frame` | Use fixed brackets, source-provided tracking, a numbered arc or a phone inset for the selected variant. Bind tracked positions to the source crop and check drift on fast turns. |
| `falling-keys` | Stage individual key caps and keyframe their fall and landing. Keep the demonstrated shortcut in the right order and legible on the hold. |
| `flip-clock` | Build a clipped split flap for each changing digit. Preserve `clock` or `digit` layout and check the final reading and midpoint seam. |
| `freeze-callout` | Use a frame from the selected source instant as an editable still with a separate callout. Check continuity and the intended dialogue through the freeze. |
| `glass-chart` | Layer the live plate, translucent panel and timed chart. Use verified data and a synchronized treated layer if the glass needs optical blur. Check the panel on bright and dark frames, including the chart's final value. |
| `grade-reveal` | Align original and treated versions to the same source frame. Drive the divider or mask on the reveal cue and check sync and tone on both sides. |
| `headline-card` | Use an editable headline and panel with a short entry and a reading hold. Verify factual copy and legibility at the target size. |
| `keyword-match` | Keep the keyword anchored across each passage change. Put the synchronized presenter matte in front and inspect the exact frames on both sides of every change. |
| `led-type` | Animate characters inside an LED grid with an editable text source, placing it behind the supplied matte if used. Verify dot clarity, letter spacing and matte edges. |
| `logo-connection` | Keep the original logos editable and animate the connecting line between their anchors. Inspect line endpoints and logo clearance. |
| `marker` | Draw a timed SVG path for `circle`, `underline`, `handwritten` or `strike`. Attach it to the target and confirm it traces the intended words or UI. |
| `notification-stack` | Stagger editable cards into a stack. Leave the active notification readable and confirm stacking and dismissal order. |
| `paper-label` | Style the text and paper edge separately. Animate the label as a group and check readability through any texture or skew. |
| `picture-layout` | Lay out the supplied images for `headline`, `split` or `card-drop`. Check each crop, headline clearance and picture order. |
| `presenter-title` | Match the `drop`, `pop`, `spotlight`, `collage` or `pastel` treatment using independent presenter, type and decoration layers. Check title clearance across subject movement. |
| `print-portrait` | Prepare the `dots` or `paper` artwork from the supplied portrait and reveal it on an editable layer. Check identity, texture and flicker at output resolution. |
| `profile-grid` | Animate an editable grid of the supplied profiles. Keep names matched to their images and verify reveal order. |
| `proof-wall` | Use actual screenshots or headlines in the `profile` or `headlines` layout. Bring the proof item forward and hold it long enough to read. |
| `ranking-board` | Keep rows and logos on separate editable layers. Put each logo in its earned tier on the spoken verdict cue. Check board state before and after the reveal. |
| `receipt-print` | Reveal editable receipt lines through a clipped opening. Check the last line, currency and total after the feed stops. |
| `removal-dialog` | Animate an editable `progress` dialog or `app-cards` state. Match each progress or removal step to the actual action and finish with a readable completion state. |
| `resize-box` | Keyframe the selection bounds and handles around the target. Keep the handles aligned with the box at every size. |
| `screen-walkthrough` | Use the real capture and one named box or cursor cue per target. Keep the target readable and verify that each click or highlight lands on the right control. |
| `settings-switches` | Stage a panel with one editable row per setting and one `events.switches` cue per row. Check panel corners, row spacing, thumb shape and the readable final states. |
| `side-focus` | Shift or mask the live frame to direct attention to one side. Preserve the important action and keep adjacent cuts visually continuous. |
| `step-list` | Use independent rows in the `paper`, `pills` or `glass` style. Advance on the spoken steps and verify the active step and final order. |
| `verdict-stamp` | Land an editable stamp on the verdict cue. Keep the personalized decision readable on the settle frame. |
| `video-frame` | Keep the frame or filmstrip separate from the live video. Use `social` or `filmstrip` framing and verify media crops, sync and safe margins. |
| `waveform-trim` | Use a waveform from the real source when making a timing claim. Keyframe the trim handles and verify that the cut lines match the spoken example. |

## Preset playback checks

Use the checks in the table and the shared [motion review](style/motion.md#verify-the-effect-in-context). The recipe's `live` flag identifies effects that need the picture underneath. Review those on the matching shot with captions and sound enabled. Test any reference against the same entrance, hold and exit states. Keep palette and layout variations in the same family when they share the same motion or compositing job.

## Local animated showcase

Run `edit_gallery.py` from the skill's `scripts/` folder with Python. With no destination, it creates the native portrait project under `Editing/Showcase/portrait`; `--landscape` targets `Showcase/landscape`. `--sample` is a short verification cut. Open the folder with the [managed HyperFrames launcher](editors/hyperframes.md#open-and-verify-the-saved-project). Source labels and full fixtures are generated locally, including the fourteen caption looks. Use a fresh destination for a rebuild.

Implementation verification means the component emits native markup and is mounted in an editable project. Browser snapshot or video render verification is recorded separately for the effect, aspect ratio and asset combination tested. Use the [validation instructions](setup.md#check-and-prepare) for each production cut.
