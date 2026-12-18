# Install Shubham Skills

Install Node.js 22.20+ and Git. Use the [Skills CLI](https://github.com/vercel-labs/skills), which discovers the skill folders and manages installation links or copies. Authenticate Git for the repository if access is restricted. Choose global installation with `-g` or omit it for a project installation.

```sh
npx skills add shruko/shubham-skills -g
npx skills add shruko/shubham-skills --skill video-editing -g
```

Select agents interactively, or specify their CLI identifiers:

| App | Agent identifier |
| --- | --- |
| Codex | `codex` |
| Google Antigravity Desktop | `antigravity` |
| Google Antigravity CLI | `antigravity-cli` |
| Claude Code | `claude-code` |
| OpenCode | `opencode` |
| Amp | `amp` |

For example:

```sh
npx skills add shruko/shubham-skills -g -a codex -a claude-code -a antigravity -a antigravity-cli -a opencode -a amp
```

Use the current CLI's interactive selection if an agent identifier is unavailable in your installed version. Consult the [upstream agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). For authenticated private repositories, use an authenticated Git URL or clone first and install from the checkout. Use a clean checkout without local caches when installing from a filesystem path.

Restart the agent, ask it to use the named skill, and let it discover the installed folder. Course production combines the course-production, youtube-evergreen and html-slides skills. Install all three for that workflow. Each skill packages its own local resources. External services such as the canonical planning tracker, Google Sheets, image generation, browsers and media runtimes require separate access as appropriate.

## Migrate an existing installation

Reconcile intentional local edits with GitHub before replacing a manually installed skill. Archive old regular copies outside skill discovery directories. Run the CLI install for the desired agents and confirm the skill is discoverable. Avoid creating duplicate manual links. The video-editing skill uses the existing [portable setup](../skills/video-editing/setup.md), workspace, and asset library. Existing project paths, pinned runtimes, and manual edits are preserved.

```sh
npx skills list -g
npx skills check
npx skills update
```

For future compatible agents, select them in the installer or import the complete skill folder using their documented local skill location.

## Validate and release

After cloning the source repository, run `npm ci` to install Husky and activate the tracked security hooks in `.husky/`. Skill consumers do not need to install this development dependency.

```sh
python3 scripts/sync_shared.py --check
python3 -m unittest discover -s tests
```

The CI matrix exercises the portable Python and FFmpeg suite on Windows, macOS and Linux. Run `RUN_HYPERFRAMES_NATIVE=1 python3 tests/test_hyperframes_native.py` after preparing the pinned CLI and browser to test native edits, seeking and export. The suite covers path selection, allocation, source clocks, asset validation, generation and reconciliation. Windows Known Folder redirection is exercised through a test double. For native acceptance, build the [showcase](../skills/video-editing/effect-index.md#local-animated-showcase) in a temporary folder, use the pinned launcher to check and snapshot it, then open it in Studio. Try manual editing and reopen. Render a temporary MP4 when checking output. Record which platform, runtime, controls, and formats actually passed.

Use `git pull --ff-only` for the canonical checkout. Edit canonical shared files in `docs/`, run `python3 scripts/sync_shared.py`, and commit the generated snapshots along with the sources. CI checks drift and validates independent skill copies. Review the diff, commit and push without force. Use the CLI update workflow for managed installs. For existing regular copies, reconcile and verify matching file hashes and scope. For ChatGPT, the new package uses `shubham-skills`. Keep the legacy installation until the replacement is available and verified; changing the identifier requires a new plugin listing. For a plugin release, bump its version deliberately, validate and commit it, then build an archive from the verified commit and install or update the new listing using its configured management workflow:

```sh
python3 scripts/package_plugins.py chatgpt /tmp/content-studio.zip
```

Retain any needed retired editor implementations in the private migration archive before a history reset. Existing editable video projects keep their saved locations and runtime pins.

## Personal preferences

Preferences are optional. Copy only the desired text from [preferences](../preferences/) after reviewing and backing up your existing configuration. Append or merge with the user's confirmation. A skill installation does not change global preferences.

| Agent | Global instruction location |
| --- | --- |
| Codex | `~/.codex/AGENTS.md` (or configured CODEX_HOME) |
| Claude Code | `~/.claude/CLAUDE.md` |
| Antigravity Desktop/CLI | `~/.gemini/AGENTS.md` or `~/.gemini/GEMINI.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| Amp | See [Amp instructions](https://ampcode.com/docs/customize/agents-md) |
| ChatGPT | User-managed Custom Instructions or project instructions |

Use project-local agent instructions for project-specific conventions. Store sensitive settings in local or authorized private storage.

## Plugin packages

Use the provider-specific manifests and the same canonical tracked skills. Build from a reviewed staged/committed checkout.

```sh
python3 scripts/package_plugins.py chatgpt /tmp/shubham-chatgpt.zip
python3 scripts/package_plugins.py antigravity /tmp/shubham-antigravity.zip
agy plugin validate --strict /tmp/shubham-antigravity.zip
python3 -m zipfile -e /tmp/shubham-antigravity.zip /tmp/shubham-antigravity-plugin
agy plugin install /tmp/shubham-antigravity-plugin
agy plugin list --json
```

Both packages use the `shubham-skills` identifier. Antigravity's native manifest is in `integrations/antigravity/plugin.json`; the packaged manifest sits at its archive root. See the [official Antigravity plugin documentation](https://antigravity.google/docs/build-plugins/). The ChatGPT manifest retains the OpenAI interface extension. Use the private plugin management workflow to create or update the reviewed `shubham-skills` ChatGPT listing. Verify it before removing the legacy installation. Packaging a ZIP does not publish it.

For skill portability testing, use the [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) with a temporary project and the `--copy` flag. Select each skill independently, then exercise its documented entry points with required external tools.
