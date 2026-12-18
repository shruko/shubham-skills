# Source-clock editing workflow

Keep the original files, project transcript cache, [edit plan](edit-plan.example.json), and any requested review outputs in the video project. Compile a new version after changing a keep range. Use the [HyperFrames handoff](editors/hyperframes.md) for new and existing timelines.

## Setup

Use Python 3.12 for the Apple Silicon WhisperX lock, Python 3.12 or newer for the workflow scripts, and FFmpeg/FFprobe with H.264. Use the [HyperFrames setup](setup.md#check-and-prepare) for its desktop app and CLI.

```sh
EDITING="/absolute/path/to/checkout/skills/video-editing"
python3 "$EDITING/scripts/setup_assets.py"
python3 "$EDITING/scripts/studio_setup.py" prepare --whisperx
S="$EDITING/scripts/edit_workflow.py"
```

Use the [local asset setup](local-assets.md) for Windows and for the list of font and sound sources.

Run a short sample with local WhisperX `large-v3` before transcribing a new dialogue recording. The first run downloads and caches the transcription weights and the language-specific alignment model. Use `--offline` after both are cached. Reuse a named `HF_HOME` across runs when working with a project-specific cache. WhisperX uses CPU int8, bundled Pyannote voice detection, and FFmpeg PCM extraction. Inference and alignment run on the machine without a transcription API call. If Hinglish speech repeats or drops phrases, retry the affected windows with the same model and a smaller `--chunk-size`. Check uncertain lines and word boundaries against the audio. If the model is unavailable, report the missing setup and keep the source clips and review notes ready for the local run. Use a different model or a cloud transcript only if the user asks for that alternative.

```sh
python3 "$S" transcribe footage/camera.mp4 transcripts/sample.json --model large-v3 --language hi --duration 15
python3 "$S" transcribe footage/camera.mp4 transcripts/camera.json --model large-v3 --language hi --offline
python3 "$S" import-whisperx footage/camera.mp4 transcripts/whisperx.json transcripts/camera-aligned.json
```

For external WhisperX output from a source excerpt, pass the actual source path and `--offset` for the excerpt start. The importer stores the source SHA-256, timing method, language, immutable recognized phrases and words, and null times for unaligned words. Reuse this cache while the original media matches. A change to display spelling belongs in the plan's caption text. Listen to names, numbers and language switches. Use a reviewed phrase time for a caption with unstable word timing and choose `steady` or `backed` for that phrase.

## Review and compile

Make the [paper edit](workflow.md#paper-edit) from the reviewed transcript. Keep exact spoken lines on the source clock and use those ranges to populate the plan's `keep` entries.

```sh
python3 "$S" suggest footage/camera.mp4 transcripts/camera.json cut-suggestions.json --source camera
python3 "$S" compile planning/edit-plan.json planning/builds/build-v1
```

For an editable handoff, review the source and joins through the editor, the transcript, and the waveform. The `review` command can create a rough MP4 even without preview flags. Use it to generate video only when the brief explicitly requests a rendered review. Apply the [dialogue pacing pass](workflow.md#dialogue-pacing-pass) to gaps inside kept ranges and at joins. Read the source in two passes. Listen to proposed dead-air trims first, including list markers and breathing room. Then compare nearby retakes, false starts and repeats. Listen to a filler together with the following phrase before making a cut. The hints come from silence detection and transcript comparison. Record the reviewed decision and reason, then set `keep` to the intended assembly, including natural pauses. For a new full Reel, play all three openings and compare the source evidence. Keep the body shared only where the selected opening leads naturally into it. Give each beat a purpose, and finish the promise before the CTA.

For a requested rendered review, run `python3 "$S" review edit-plan.json cut-review-v1 --suggestions cut-suggestions.json` and open its `index.html`. Use `--opening-previews` or `--source-proxies` when the request covers those additional files. Click a source marker to hear the evidence and a draft join to see the frames immediately before it. See `storyboard.md` for one row per beat. If cuts change, reread the new timing warnings and check the transition, caption, picture, and sound together.

## Version 1 fields

| Field | What to enter |
| --- | --- |
| `canvas` | Even output `width` and `height`, and the timeline `fps`. |
| `sources` | Stable `id`, local `path`, optional cached `alignment`, `fit` (`contain` or `cover`), and measured dialogue `gainDb`. |
| `keep` | Ordered `id`, `source`, `start`, `end`, and `reason`. Optional `framing` carries normalized `x`, `y`, and `scale`. Source seconds snap to the output frame grid once. Ranges use inclusive starts and exclusive ends. |
| `cuts` | Reviewed source ranges with stable IDs, `decision` (`keep` or `remove`) and `reason`. The compiler compares these decisions with the assembly. |
| `openings` | For `fullReel: true`, provide three named alternatives with their own keep ranges, source `evidence`, and `reason`. `selectedOpening` prepends the chosen ranges to `keep`. Pass `--opening ID` to compare another version. |
| `scenes` | `id`, source `anchor`, `role` (`hook`, `context`, `proof`, `payoff`, `cta`), and `purpose`. Optional title uses a neutral system font or an italic serif for `titleStyle: "editorial"`. Use `titleY` for the lane. |
| `broll` in a scene | Select an `asset`, source `start`, `duration`, and optional scene-relative `offset`. Use `layout` for `fill`, `pip` or `screen`. Record `purpose` and a `callback` reason for intentional reuse. The compiled ledger records file path via asset ID, hash, source interval, timeline interval and purpose. |
| `captionPreset`, `captionStyle` | Optional plan-wide [caption preset and style](style/captions.md). |
| `captions` | `id`, source `anchor`, reviewed Roman Hinglish `text`, optional `y`, `preset` and `treatment`. Enter explicit line breaks for two lines. A cue's `preset` overrides the plan-wide choice. For animation, set `wordIds` to the aligned source word IDs in display order, one per whitespace-separated token. Keep the authored spelling and punctuation in `text`. The compiler emits projected word times when the full mapping fits the cue. For single-word emphasis, use `treatment: "keyword"` and `keyword: {"text":"exact display token","word":"p0001-w001"}`. |
| `effects` | `id`, [`effect` and optional `variant`](effect-index.md), source `anchor`, local `props`, asset slots, and named `events`. Use one source point or an array of source points for an event. |
| `sounds` | `id`, source point `anchor`, audio `asset`, `purpose`, optional `assetStart`, `duration`, `gainDb` and `bus` (`sfx`, `music` or `ambience`). Align sound to a visible action. Keep ordinary cuts and caption changes quiet. |
| `assets` | `id`, `path`, and `kind` (`image`, `video`, `audio`). Use a project path or a [local library path](local-assets.md) such as `library:sfx/click.flac`. Add `sha256` to pin a selected asset. |

An anchor contains `source`, `start` and `end`. Add `keep` when footage appears more than once or the cue belongs to a certain opening. Use `repeat: true` to intentionally apply a cue to every matching occurrence. The compiler flags ambiguity, partial or removed anchors, and shallow asset ranges. Split a cue into reviewed source phrases when the recut removes part of it. For timing checks, consult `compiled.json` and the storyboard's review notes.

## Assemble in HyperFrames

For a fresh project, assemble reviewed ranges under the allocated `hyperframes/` folder. The assembler writes editable picture, linked dialogue, B-roll, titles, caption clips, audio buses and native effect compositions. `motion-cues.json` records their source mapping, assets and event frames. Package shared fonts when available. Use the [motion guide](style/motion.md) for a custom effect or spot adjustment.

```sh
python3 "$S" hyperframes planning/edit-plan.json hyperframes
cd hyperframes
python3 "$EDITING/scripts/studio_setup.py" cli -- timeline --json
```

For a recut, follow [saved-project reconciliation](editors/hyperframes.md#revise-a-saved-project). Apply the changed ranges or graphics by ID in the working project. Keep native state and original media intact. The compile command also writes `captions.srt` for a separate subtitle file.

## Deliver

For an editable handoff, reopen and check the project. Shubham performs the export. If he provides an export for QA, verify it against the edit plan that matches the final cut and opening. The render command below is a reference for his manual export.

```sh
cd hyperframes
python3 "$EDITING/scripts/studio_setup.py" cli -- render --fps 30 -o ../exports/reel-v1.mp4
cd ..
python3 "$S" verify planning/edit-plan.json exports/reel-v1.mp4 planning/builds/delivery-qa-v1
python3 "$S" transcribe exports/reel-v1.mp4 transcripts/final-v1.json --language hi --offline
python3 "$S" verify planning/edit-plan.json exports/reel-v1.mp4 planning/builds/delivery-qa-v1-audio --transcript transcripts/final-v1.json
```

Use the plan's actual frame rate in place of the example. Verification checks encoded dimensions, frame rate, frame count, audio duration, decode, loudness and true peak. Pass `--dialogue` when a matching dialogue draft already exists and should be used for audio-window comparisons on both sides of the joins. Compare the original and edited speech at every seam, watch the opening, payoff and CTA at delivery size, and listen through the full export. Transcription discrepancies are listening cues, especially when the display text is Romanized.
