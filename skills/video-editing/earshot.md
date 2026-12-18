# Earshot sound effects

Use Earshot to make new sound effects for a video edit. Choose the action and cue from the selected footage or final graphics. Describe the sound in English with a specific job, character, and duration when useful. A request for a soft, short pop for a text card gives the tool a concrete job.

## Render a sound

Use the installed Earshot CLI or MCP server. For setup on a new machine, install from the [official GitHub repository](https://github.com/Leonxlnx/earshot#install). The PyPI package with the same name is a different project.

```sh
python3 "$EDITING/scripts/studio_setup.py" prepare --earshot
earshot make "a soft short pop for a text card appearing" -o pop.wav
```

The CLI can render WAVs directly. Use the CLI by default. Add the MCP extra and registration only if the user explicitly needs a connected MCP tool. Use `make` for a description or `sfx render` with a design ID when you want repeatable control over length, pitch, or the peak of a whoosh. Check Earshot's result if it reports a nearest match or a request it could only partially follow. Render another take or choose an approved sound if the first take misses the action. The base renderer runs locally without listening models. The optional `listen` extra supports ranking and export analysis. [SFX command reference](https://github.com/Leonxlnx/earshot/blob/main/docs/SFX.md)

## Place and check the cue

- Put the selected WAV with the video project. Record its design ID or prompt and the chosen cue in the [source-clock edit plan](edit-plan.md). Import it as an editable audio clip in the project's editor.
- Align the meaningful part of the sound to the action. For a pop, use the attack. For a rising whoosh meant to peak on a cut, offset the clip start by its measured peak time. A whoosh peaking 0.10 seconds into the WAV starts three frames before the intended peak on a 30 fps timeline.
- Review the sound with the picture and dialogue. Adjust the level against the voice and recheck timing on the timeline after changes to cuts or graphics. Check the export too when the brief requests one.
- Use the [upstream license notes](https://github.com/Leonxlnx/earshot#licence) for built-in renders. If you fit your own recording, use the license of that recording.
