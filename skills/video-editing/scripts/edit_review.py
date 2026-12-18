"""Write local playback and storyboard files from the same compiled edit."""

import html
import os
import re
from pathlib import Path
from urllib.parse import quote

from edit_media import assemble, ffmpeg
from edit_plan import write_json


def show(frame, fps):
    return f"{frame/fps:.3f}s"


def srt_time(frame, fps):
    milliseconds = round(1000 * frame / fps)
    seconds, ms = divmod(milliseconds, 1000)
    minutes, sec = divmod(seconds, 60)
    hours, minute = divmod(minutes, 60)
    return f"{hours:02d}:{minute:02d}:{sec:02d},{ms:03d}"


def native_files(plan, output):
    fps = plan["canvas"]["fps"]
    placements = {
        "canvas": plan["canvas"], "durationFrames": plan["duration"],
        "sourceMedia": plan["sources"], "assets": plan["assets"],
        "video": [{**cut, "sourceInFrames": cut["start"], "startFrame": cut["from"],
                   "durationFrames": cut["to"] - cut["from"]} for cut in plan["cuts"]],
        "storyBeats": plan["scenes"], "broll": plan["footage"],
        "captions": plan["captions"], "sfx": plan["sounds"],
        "motionOverlays": plan["effects"],
        "issues": plan["issues"],
    }
    write_json(output / "native-timeline.json", placements)
    subtitles = []
    for index, cue in enumerate(plan["captions"], 1):
        subtitles.extend([str(index), f"{srt_time(cue['from'], fps)} --> {srt_time(cue['to'], fps)}",
                          cue["text"], ""])
    (output / "captions.srt").write_text("\n".join(subtitles), encoding="utf-8")


def storyboard(plan, output):
    fps = plan["canvas"]["fps"]

    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = ["# Edit storyboard", "", "| Time | Beat | Editorial job | Source keep | Caption / picture / sound |",
             "| --- | --- | --- | --- | --- |"]
    for row in plan["scenes"]:
        visual = [f"B-roll {shot['asset']}" for shot in row["broll"]]
        for group, key in (("captions", "text"), ("effects", "effect"), ("sounds", "purpose")):
            visual += [cue[key] for cue in plan[group] if cue["from"] < row["to"] and cue["to"] > row["from"]]
        fields = [f"{show(row['from'], fps)}–{show(row['to'], fps)}", row["role"],
                  row["purpose"], row["keep"], " · ".join(visual)]
        lines.append("| " + " | ".join(map(cell, fields)) + " |")
    if plan["openings"]:
        lines += ["", "## Openings", ""]
        for key, row in plan["openings"].items():
            selected = " (selected)" if key == plan["selectedOpening"] else ""
            lines.append(f"- **{key}{selected}** — {row['reason']} Evidence: {row['evidence']}")
    if plan["issues"]:
        lines += ["", "## Needs review", ""]
        lines.extend(f"- {entry['id']} — {entry['message']}" for entry in plan["issues"])
    (output / "storyboard.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_review(plan, folder, draft=None, suggestions=None, opening_previews=False, source_proxies=False):
    fps = plan["canvas"]["fps"]
    folder.mkdir(parents=True, exist_ok=False)
    if draft is None:
        draft = folder / "rough-cut.mp4"
        assemble(plan, draft)
    previews = {}
    if opening_previews:
        for key, row in plan["openings"].items():
            clip = folder / f"opening-{key}.mp4"
            assemble(plan, clip, row["preview"])
            previews[key] = clip

    def url(path):
        return quote(os.path.relpath(path, folder))

    e = html.escape

    def button(target, path, frame, label):
        return (f'<button data-player="{target}" data-file="{e(url(path), quote=True)}" '
                f'data-time="{frame/fps:.9f}">{e(label)}</button>')

    source_paths = {}
    for key, row in plan["sources"].items():
        path = Path(row["path"])
        if source_proxies:
            target = folder / f"source-{key}.mp4"
            ffmpeg(["-loglevel", "error", "-i", str(path), "-map", f"0:{row['stream']}", "-map", "0:a:0?",
                    "-vf", "scale=640:640:force_original_aspect_ratio=decrease:force_divisible_by=2:reset_sar=1",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-movflags", "+faststart", str(target)])
            path = target
        source_paths[key] = path
    cuts = []
    for cut in plan["cuts"]:
        cuts.append([e(cut["id"]), button("source", source_paths[cut["source"]], cut["start"],
                                        f"{cut['source']} · {show(cut['start'], fps)}"),
                     button("draft", draft, max(0, cut["from"] - 2), show(cut["from"], fps)),
                     e(cut["reason"])])
    decisions = [[button("source", source_paths[row["source"]], max(0, row["start"] - fps/2),
                         f"{row['source']} · {show(row['start'], fps)}"), e(row["decision"]),
                  e(f"{row['reason']} ({show(row['start'], fps)}–{show(row['end'], fps)})")]
                 for row in plan["decisions"]]
    def table(headers, rows):
        return ("<table><thead><tr>" + "".join(f"<th>{header}</th>" for header in headers) +
                "</tr></thead><tbody>" +
                "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows) +
                "</tbody></table>") if rows else "<p>None recorded.</p>"

    blocks = []
    blocks.append("<h2>Rough openings</h2>" + table(("Opening", "Source evidence", "Playback"), [
        [e(key + (" (selected)" if key == plan["selectedOpening"] else "")),
         e(row["reason"] + " — " + row["evidence"]),
         button("draft", previews[key], 0, "Play rough opening") if key in previews else
         " ".join(button("source", source_paths[cut["source"]], cut["start"], cut["id"]) for cut in row["preview"])]
        for key, row in plan["openings"].items()]))
    for category, title in (("deadAir", "Pass 1 · Dead air"), ("retakes", "Pass 2 · Retakes and false starts")):
        if suggestions is None:
            continue
        blocks.append(f"<h2>{title}</h2>" + table(("Listen", "Before / After", "Reason"), [
            [button("source", source_paths[row["source"]], max(0, (row["start"]-.5)*fps), row["id"]),
             e(" ".join(row.get("before", [])) + "  /  " + " ".join(row.get("after", []))),
             e(row["reason"])] for row in suggestions.get(category, [])]))
    blocks.append("<h2>Reviewed cut decisions</h2>" + table(("Source", "Decision", "Reason"), decisions))
    blocks.append("<h2>Keep ranges</h2>" + table(("Keep", "Source", "Draft join", "Reason"), cuts))
    blocks.append("<h2>Story beats</h2>" + table(("Draft", "Beat", "Purpose"), [
        [button("draft", draft, row["from"], show(row["from"], fps)), e(row["role"]), e(row["purpose"])]
        for row in plan["scenes"]]))
    if plan["issues"]:
        blocks.append("<h2>Needs review</h2><ul>" + "".join(
            f"<li>{e(row['id'])} · {e(row['message'])}</li>" for row in plan["issues"]) + "</ul>")
    template = (Path(__file__).with_name("edit_review.html")).read_text(encoding="utf-8")
    replacements = {"SOURCE": e(url(next(iter(source_paths.values()))), quote=True),
                    "DRAFT": e(url(draft), quote=True), "SECTIONS": "".join(blocks)}
    (folder / "index.html").write_text(re.sub(r"{{(\w+)}}", lambda match: replacements[match[1]], template),
                                       encoding="utf-8")
    storyboard(plan, folder)
