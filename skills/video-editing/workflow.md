# Video editing

Start with the [portable setup](setup.md) preflight. For a new video, use the [canonical folder contract](setup.md#canonical-per-video-folder-contract). Work in the one saved HyperFrames timeline and keep originals, source plans, transcripts and any exports with it. Desktop and local browser Studio work with the same saved folder. Use browser snapshots and timeline checks for QA. Hand off the editable project for Shubham to export.

Find fonts, sound effects and reusable media in the [local asset library](local-assets.md) on the current machine.

Use the applicable format guide for [Instagram Reels](formats/instagram-reels.md), [YouTube Shorts](formats/youtube-shorts.md), or [YouTube long-form](formats/youtube-long-form.md). Use vertical 1080 × 1920 for Reels and Shorts and landscape 1920 × 1080 for standard YouTube when the brief leaves the canvas open. Set frame rate before cutting.

## Revisions and versions

Apply routine revisions to the existing timeline. After a HyperFrames desktop handoff, read `catch-up` and the current timeline before touching the files. Use the saved timeline as the current edit and reconcile changed keeps into the source plan before remapping cues. Use history in the existing project for rollback or comparison. Reuse the project media and verify the saved timeline before handoff. Create a separate project for a revision only when the user explicitly requests one. If the existing project is locked, use the supported writer handoff or ask the user to save and close it so work can resume in the same folder.

## Cut and polish

1. Identify the audience, promise, output, source files and timeline. For a dialogue edit, confirm the decoded source audio contains usable speech before transcribing. If the take is silent, look for its matching audio and flag it if none is available. Transcribe and align new dialogue with [local WhisperX](edit-plan.md#setup). Reuse its verified alignment on later edits when the source matches.
2. Build the [paper edit](#paper-edit) before cutting dialogue. Compare retakes, keep natural breaths, and preserve the setup, proof, and payoff. Use the [edit run template](edit-run-template.md) and compare three openings and each join for a new full Reel.
3. Level dialogue and match adjacent camera shots before adding motion. Start near −17 LUFS integrated for kept speech. Preview noise cleanup at matched volume and check skin tone against the original frame.
4. Add editable dialogue captions throughout the kept speech in every Instagram Reel and YouTube Short. Match the [caption treatment](style/captions.md) and [typography](style/typography.md) to the video's visual theme, and include the captions in the rendered short-form export. Verify names, numbers, cue boundaries, coverage and phone-size legibility after the last cut. Follow the brief for long-form captions. A long video's caption preference applies to its Shorts or Reels only when the user explicitly extends it to those versions.

### Paper edit

List the exact spoken lines to keep in playback order. Record each line's source clip, in and out timecodes, and purpose. Use the recorded take to keep the hook, necessary context, demonstration or proof, payoff, and any CTA that serves the brief. Compare complete takes and flag missing or uncertain lines that need a pickup or review. Check that the selected lines tell the story when read in sequence, then place those source ranges as linked picture and dialogue.

### Dialogue pacing pass

After selecting the takes, review the kept dialogue from opening to ending. Check the pauses inside each clip as well as the joins between clips. Use the transcript, waveform, and voice activity when available to find candidate gaps. Review the source around each candidate before cutting.

Shorten dead air and distracting isolated breaths where they interrupt the delivery. Preserve intentional pauses, natural breaths, and the full ends of words. Check the waveform around quiet consonants and snap the selected trims to the timeline frame grid. Keep longer pauses where viewers need to read, follow a demonstration, or absorb the payoff.

After tightening, check the pacing across consecutive phrases and play through the joins in the editor when playback is available. If access is limited to timeline inspection, verify the source boundaries and remaining pauses against the waveform. Record full playback with sound as pending.

## Edit from the recorded take

Decide what the supplied script or reference is for. When the user gives it for context or rough cuts, use it to understand the topic and locate takes. Once the cuts are selected, read back the kept dialogue and inspect the shots. Build the final visual beats from what is actually said or shown. Derive caption wording, graphic timing, and sound cues from that take so the viewer sees the idea as it is explained.

When the recording and draft differ, follow the chosen take. Include a missing line, scripted demonstration, or reference graphic only if the user explicitly wants it in the final edit or the footage independently supports it. When a relevant product or website can only be illustrated, label the visual as an illustration and use only details established by the recording or verified sources.

## Show the proof

When a spoken line describes an action or result, start with the available footage of that exact moment. Place it on the matching spoken cue and frame the relevant detail so it reads at delivery size. For a comment-to-DM demo, show the real comment being submitted and the resulting DM arriving. Record what each B-roll clip proves in the [edit plan](edit-plan.md#version-1-fields).

## Build editable effects in HyperFrames

Build graphics in the same HyperFrames project as the footage. Use the existing project location for revisions.

1. Choose the visual job and a [preset or variant](effect-index.md). Anchor entrances, reveals and sound hits to the original footage so cuts, captions, motion and SFX can be remapped together.
2. Use desktop transforms for simple reframes and fades. Search the HyperFrames registry for a suitable component or block when building graphics. Restyle the editable source or build a seekable composition using the [motion guide](style/motion.md).
3. Use the real shot, screenshots or project assets. Keep clear lanes for picture, graphics, captions and sound. Check entrance, hold, exit, overlap, contrast and the busiest frame with captions and sound enabled. Use the [effect catalog](effect-index.md) for checks specific to each family.

### Explore the editing style

When the direction is open, use one short, representative beat to compare two treatments for type, motion and sound. Use the stronger treatment across the edit when it helps the viewer follow. Preserve the established direction for revisions. Keep experiments and notes with the project.

## Design sound cues

Use [Earshot](earshot.md) when a new sound adds meaning to a visible action. Start with the action in the selected footage or final graphics and the frame where the sound should land. Audition the rendered WAV against the dialogue and keep the selected sound as an editable clip in the active project. Reuse approved sounds from the project or [local library](local-assets.md) when they already fit the cue.

## Save publishing copy

When handing off a new clip, Reel, Short or video, save its posting title and description in `publishing/metadata.md` inside the dated edit project. Include the copy with an editable handoff or an encoded export. If one project contains several deliverables, use `publishing/<deliverable-slug>.md` for each and match the deliverable or export name so the right copy is easy to find.

Use clear `Title` and `Description` headings and base the copy on the selected take and the target platform. For Instagram Reels, the description is the post caption. If the same edit is going to several platforms and the copy differs, use platform headings in that file. Keep a single ready-to-copy choice per platform and reuse approved copy. For revisions, update the existing file when the content changes the promise or details. Link the file in the handoff. Follow an explicit request to skip publishing copy.

## Review and deliver

If a cut changes, recompile and apply the affected cues to the live project, then check caption, motion and sound alignment. In HyperFrames, run timeline readback, `check` and representative snapshots. Review revisions in the desktop app where available. For an editable handoff, reopen the saved project and verify its media links, cut points and dialogue tracks. Before polishing a dialogue rough cut, play the full sequence with sound and check that the paper edit carries through. If access only supports inspection, record the checks performed and leave playback pending.

1. Watch the opening at delivery size. On vertical video, check caption contrast and face clearance at phone size, including when the shot changes.
2. Step through the frames on both sides of tight cuts to catch one-frame gaps and graphics that carry into the next shot. Listen on both sides for clipped syllables, missing breaths, awkward pauses, and lip-sync drift. Compare the questionable moment with the original footage.
3. Check the payoff and CTA. Record the exact project path and the checks performed in the [edit run](edit-run-template.md). If Shubham provides his export for QA, play it with sound, run the [delivery verifier](edit-plan.md#deliver), and record the checked file.

### Carry useful feedback forward

Record the issue and timecode in the project, fix it, and replay that range. When the same failure could happen in another edit, turn the accepted fix into a specific check in this workflow or in the affected preset’s playback checks. Keep preferences tied to one video in its project notes.

Use the [ranking Reel](formats/tier-list-reels.md) guide for tier reveals or `repurpose-distribute` for excerpts from a finished recording.
