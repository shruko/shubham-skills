# HyperFrames Studio and CLI

Use the [managed launcher](../setup.md#check-and-prepare) and the exact project version. Start cleanly from the [canonical folder contract](../setup.md#canonical-per-video-folder-contract). Use the source-plan assembler for reviewed cuts and native effects, or use the upstream scaffold when building a bespoke project. Apply the same timeline, media and history conventions either way.

## Open and verify the saved project

From the actual project folder, pass commands to `python3 "$EDITING/scripts/studio_setup.py" cli -- <command>`. For an older project explicitly select the verified release if supported. These are the native subcommands:

| Job | HyperFrames command |
| --- | --- |
| Read editable clips, owner files and frame timing | `timeline --json` |
| Check browser runtime, media and layout | `check --json` |
| Inspect entrance, hold and exit frames | `snapshot --at 0.2,0.8,1.5 --no-end` |
| Open the actual saved folder in Desktop | `open` or `open /absolute/project/hyperframes` |
| Open local browser Studio when needed | `preview --background --open --json` |
| Stop browser Studio before changing writer or opening Desktop | `preview --stop` |
| Start and finish a tracked edit | `history begin --who codex --label "Scoped edit"` and `history end` |
| Render a requested local video | `render --quality delivery -o ../exports/final.mp4` |

Desktop and local browser Studio open the same saved project. Follow the official app's trust and sign-in surfaces. Confirm that the intended project is open and media plays. The browser preview can check local editability when Desktop is unavailable. Tempo, trim and transforms remain in the saved project folder. Return its absolute path. Do not make wrappers, launchers or shortcuts.

## Manual editing and acceptance

Use the installed app's tooltips and timeline controls for split, trimming, move, ripple and undo/redo. Inspect before promising any specific control. Browser Studio's official timeline supports trim, split, delete and ripple on the main track. Exposed inspector fields depend on the selected object and installed version. Test drag/resize or inspector transforms for positioning, text for caption wording, and volume on a dialogue/music/SFX clip. Open nested compositions when editing internal effect timing. Custom GSAP paths, source-aligned word arrays, subject samples and complex animation properties may need agent edits. Reopen after each representative operation and read the saved timeline and resulting playback.

## Revise a saved project

If Desktop owns the project or the CLI reports a writer lock, leave the open project intact. Use a supported handoff if available. Otherwise, ask the user to save and close the project, then resume in the same folder. Do not bypass the lock or clone the project to apply the revision.

1. Save the user's work and stop the other preview writer. Run `catch-up --json` before editing a project that has been handed to Desktop. Read `timeline --json` and `history --since mine --who codex`. Inspect the changed owning files or compare against the last approved revision. Start a native history turn for your scoped changes.
2. For generated projects, save the latest `timeline --json` output under `planning/builds/`. Run `edit_workflow.py reconcile hyperframes planning/edit-plan.json planning/builds/saved-timeline.json planning/builds/reconciliation.json` from the outer folder. It reads saved IDs, media and text, then projects unambiguous main-track cuts and captions onto the source clock. Review unresolved items, timing across gaps or splits, and any manually authored motion or audio from the native timeline. For older projects without a source map, map the relative media to their original recordings in the plan yourself.
3. Reconcile the source plan against that readback and apply only the requested changes to the saved timeline or owning component. Do not regenerate `index.html` or rebuild over an existing project from a stale plan. When using the 0.10.10 CLI, target both video and detached audio IDs for a trim or split. A single `timeline split` only changes the selected clip. Verify linked edges and source starts after the operation. Check changed caption wording, phrase timing and whether word emphasis still lines up. For advanced corrections where Studio has no verified control, edit the owning source in the same history turn.
4. Run timeline readback, checks and playback. End the history turn and open the same project again. If media resolution, runtime compatibility or a manual operation could not be verified, record the limitation in the edit run.

[Official browser timeline](https://github.com/heygen-com/hyperframes/blob/v0.10.10/docs/studio/timeline.mdx) · [Official CLI](https://github.com/heygen-com/hyperframes/blob/v0.10.10/skills/hyperframes-cli/SKILL.md)
