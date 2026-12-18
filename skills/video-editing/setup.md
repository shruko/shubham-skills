# Portable setup and project organization

Install the complete `video-editing` folder. Resolve `EDITING` to that folder. The examples use `python3` and POSIX quoting. Windows PowerShell can use `py -3.12` and `$env:EDITING`. Run the checks and preparation for the user where authorized.

## Check and prepare

```sh
python3 "$EDITING/scripts/studio_setup.py" check --runtime
python3 "$EDITING/scripts/studio_setup.py" prepare --runtime
python3 "$EDITING/scripts/studio_setup.py" cli -- doctor
python3 "$EDITING/scripts/studio_setup.py" cli -- browser path
```

`check` reports OS, CPU, available disk, executable versions, Desktop candidates, the shared font library, the WhisperX interpreter and possible cached models. `--runtime` checks the exact CLI offline. `prepare` creates missing workspace folders. Its `--runtime` flag allows download of the exact npm package, official upstream checkout and checksum-pinned GSAP asset, reusing them on later runs. Browser readiness needs `doctor`, `browser path`, and a smoke render. If Chromium is absent, use the official managed `browser ensure` command with permission. Desktop availability needs an actual project-open readback. Docker, TTS, and generative BGM are optional for a normal local edit.

Install only missing tools using the official user-level distributions or an already approved package manager. Node.js with npm, Python 3.12+, Git and FFmpeg/FFprobe are the core baseline. A compatible Desktop app is optional. macOS Intel and Apple Silicon, Windows and Linux require binaries for their own CPU architecture. Where a browser or local codec is unavailable, report it and use an already available supported Chromium or review on a supported machine. Use software rendering if hardware acceleration fails. Avoid administrator installs, hosted content transfer and global agent changes unless the user authorizes them.

The [manifest](dependencies.json) pins the CLI and upstream Git commit. `prepare --fetch-upstream` fetches references without the npm package. The sparse cache keeps the official launcher, Apache license and authoring, CLI, registry, and media references. Load related upstream guides only when the task needs them. The launcher reuses npm's user cache and disables automatic skill installation and runtime updates. The project assembler packages the verified GSAP asset for offline playback when available. The CDN fallback uses the same pinned release and needs network access. Respect asset and library licenses when sharing an editable project.

Use `cli --version X.Y.Z -- <command>` for a known compatible existing release. Verify with `--version`; prepare matching references first. Canonical projects record their version locally. Older projects below the official launcher floor require a compatible existing Desktop installation or an independently verified upgrade authorized by the user.

### Transcription and audio tools

Run `prepare --whisperx` only when needed. It uses the pinned WhisperX version with a Python 3.12 environment under `Cache/whisperx`. On Apple Silicon it uses the checked-in platform lock. On other platforms UV resolves dependencies for that platform and writes its machine-local lock. Verify an actual excerpt before starting a long job. Configure an existing environment with `configure --whisperx PATH` or `CONTENT_STUDIO_WHISPERX`. WhisperX caches recognition and alignment models in Hugging Face's normal shared cache. Download the needed model and language alignment only when authorized. Run offline when the requested models are already cached. If a model or alignment is unavailable, use verified locally transcribed phrase cues and record the limitation.

Run `setup_assets.py --check` to inspect stock availability. Fetch missing licensed stock assets if needed. Follow [Earshot](earshot.md) when a designed cue needs it. If it is unavailable, use a suitable licensed cue or dialogue and room tone.

## Workspace

Default to `Editing` on the actual Desktop, using the Windows Desktop Known Folder, Linux XDG Desktop configuration, or the macOS Desktop folder. If the Desktop does not exist, use `~/Editing`. `configure --workspace PATH` persists a custom location in a per-user config file. Use `configure --assets PATH` for an existing media library in another location. `CONTENT_STUDIO_ROOT` and `CONTENT_STUDIO_ASSETS` override stored values for the current process. The default shared library is `~/Content Studio Assets`; preparing the workspace does not create a second library or relocate older projects.

```text
Editing/
  Inbox/
  Projects/Reels/
  Projects/YouTube/
  Projects/Courses/
  Showcase/
  Cache/
  Archive/
```

## Canonical per-video folder contract

```sh
python3 "$EDITING/scripts/studio_setup.py" new --format reel --slug ai-editing --template instagram-reel
```

The allocator prints the absolute outer path. It adds a numeric suffix for a name collision. Formats are `reel`, `youtube`, and `course`. The [template defaults](hyperframes/templates.json) cover Instagram Reels, YouTube Shorts, long YouTube, screen tutorials, facecam tutorials and courses. Use the template's canvas and caption choices as a starting point, adjusted to the footage and brief.

```text
YYYY-MM-DD-video-slug/
  footage/                       Original camera, screen and supporting media
  planning/
    studio-project.json          Allocated metadata and exact CLI pin
    brief.md                     Supplied requirements and creative direction
    storyboard.md                Reviewed visual beats
    edit-plan.json               Source-clock plan
    edit-run.md                  Decisions, checks and handoff
    builds/                      Optional compiled or reconciliation evidence
  transcripts/
  hyperframes/                   Created by the source-plan assembler or upstream scaffold
    index.html
    hyperframes.json
    compositions/
    assets/
    motion-cues.json              Source-clock mapping for generated projects
    .hyperframes/                 Upstream project history when initialized
  exports/                       Requested exports
  publishing/                    Copy for posting
    metadata.md                  Title and description for this deliverable
```

Populate planning files during the edit and create optional files only when needed. Keep camera originals byte-for-byte. Reference original clips as `../footage/...` from the plan and use the actual relative `assets/...` media paths in the editable project. Copy only the media used by the composition. Test decode and reopen before handoff. Continue older videos at their actual project location.
