# Local editing assets

The asset library is `Content Studio Assets` directly inside the signed-in user's home directory. Each machine uses the same folder names. Set a custom shared library with `studio_setup.py configure --assets PATH` or override it for a session with `CONTENT_STUDIO_ASSETS`; the assembler and setup helper use the same override.

| Platform | Location |
| --- | --- |
| macOS | `~/Content Studio Assets`, usually `/Users/<user>/Content Studio Assets` |
| Linux | `~/Content Studio Assets`, usually `/home/<user>/Content Studio Assets` |
| Windows | `%USERPROFILE%\Content Studio Assets`, usually `C:\Users\<user>\Content Studio Assets` |

## Set up a machine

Run from the checkout root with Python 3.12+ and FFmpeg on PATH. Use `py -3` in place of `python3` on Windows.

```sh
python3 skills/video-editing/scripts/setup_assets.py
```

Add `--check` to verify the library without downloading. If the sound download is blocked, get the original ZIP from Kenney or the creator’s OpenGameArt upload, then run setup with `--sound-pack "/path/to/kenney_interfaceSounds.zip"`. [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) · [Kenney’s OpenGameArt upload](https://opengameart.org/content/interface-sounds)

The [asset manifest](asset-library.json) records exact download revisions, font checksums, sound filenames, and licenses. Setup installs these stock files for reuse across edits:

| Files | Source |
| --- | --- |
| Inter Variable, Instrument Serif Italic, and Permanent Marker | [Inter](https://github.com/google/fonts/tree/main/ofl/inter) · [Instrument Serif](https://github.com/google/fonts/tree/main/ofl/instrumentserif) · [Permanent Marker](https://github.com/google/fonts/tree/main/apache/permanentmarker) |
| Montserrat ExtraBold and Bold | [Montserrat](https://github.com/JulietaUla/Montserrat/tree/555facfb2a18c72c3c0380f0d9c0f060453a9058/fonts/ttf) |
| Archivo Black, Anton and Space Mono Bold | [Archivo Black](https://github.com/google/fonts/tree/main/ofl/archivoblack) · [Anton](https://github.com/google/fonts/tree/main/ofl/anton) · [Space Mono](https://github.com/google/fonts/tree/main/ofl/spacemono) |
| Open Sauce One | [Open Sauce Fonts](https://github.com/marcologous/Open-Sauce-Fonts) |
| Click, tick, pop, impact, and a typing cue assembled from four click samples | [Kenney Interface Sounds, CC0](https://kenney.nl/assets/interface-sounds) |

HyperFrames packages the required licensed font files from `fonts/` into the project. Install those same files through the operating system when you want to select them in an editor's font picker.

## Use assets in an edit

Keep reusable media in `fonts/`, `sfx/`, `logos/`, `luts/`, `overlays/`, `music/`, `broll/`, or `textures/`. Put licensed extras in the appropriate folder and keep their source and license with them.

Use `"path": "library:sfx/click.flac"` or `"path": "library:logos/example.png"` in an edit plan's `assets` list. Use forward slashes inside library paths on all platforms. Keep project footage and project-specific assets relative to the plan. Recompile on each computer so the playback and render files use the current machine's paths. Copy custom files and any assets pinned by `sha256` to the same library subfolder on the other machine.
