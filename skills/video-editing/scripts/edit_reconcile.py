"""Read saved Studio changes into source-clock observations without writing the project."""

from html.parser import HTMLParser
import json
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit

from edit_plan import require


class SavedElements(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.elements = {}
        self.stack = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.elements[attributes["id"]] = {"attributes": attributes, "text": ""}
        if tag not in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}:
            self.stack.append((tag, attributes.get("id")))
        elif tag == "br":
            self.handle_data("\n")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        for _, element_id in self.stack:
            if element_id:
                self.elements[element_id]["text"] += data


def reconcile(project, plan, timeline):
    """Return a review artifact. Applying it must be a scoped edit to the saved timeline."""
    root = project.resolve()
    manifest = root / "motion-cues.json"
    media = json.loads(manifest.read_text(encoding="utf-8")).get("sourceMedia", {}) if manifest.is_file() else {}
    known_sources = {row["id"]: row for row in plan["sources"]}
    files = {}
    unresolved = []

    def read_element(row):
        relative = row.get("file")
        if not relative:
            return {}
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            return {}
        if path not in files:
            files[path] = SavedElements(path.read_text(encoding="utf-8")).elements
        return files[path].get(row.get("elementId") or row["id"], {})

    fps = plan.get("canvas", {}).get("fps")

    def on_grid(time):
        return round(time * fps) / fps if time is not None and fps else time

    native = timeline["timeline"]
    rows = [row for track in native["tracks"] for row in track["rows"]]
    cuts = []
    linked = {}
    for row in rows:
        if row.get("nested") or row.get("kind") not in {"audio", "video"}:
            continue
        key = read_element(row).get("attributes", {}).get("data-link")
        if key:
            clocks = linked.setdefault(key, {"video": [], "audio": []})
            clocks[row["kind"]].append(tuple(on_grid(row.get(field) or 0) for field in
                                              ("absStart", "absEnd", "mediaStart")))
    for key, tracks in linked.items():
        if sorted(tracks["video"]) != sorted(tracks["audio"]):
            unresolved.append({"id": key, "reason": "Linked dialogue and picture have different saved cuts or source starts."})
    for row in sorted(rows, key=lambda item: item.get("absStart") or 0):
        if row.get("nested") or row.get("kind") != "video" or row.get("trackIndex") != 0:
            continue
        path = urlsplit(row.get("src") or "")
        source = media.get(PurePosixPath(unquote(path.path)).as_posix()) if not (path.scheme or path.netloc) else None
        start, length, source_in = (on_grid(row.get(key)) for key in ("absStart", "duration", "mediaStart"))
        key = row.get("elementId") or row["id"]
        if source not in known_sources or start is None or length is None or row.get("playbackRate") not in (None, 1):
            unresolved.append({"id": key, "reason": "Identify the original source, bounds and playback rate manually."})
            continue
        source_in = source_in or 0
        cuts.append({"id": key.removeprefix("cut-"), "source": source, "start": source_in, "end": source_in + length,
                     "from": start, "to": start + length, "style": read_element(row).get("attributes", {}).get("style")})

    ids = [cut["id"] for cut in cuts]
    require(len(ids) == len(set(ids)), "Resolve duplicate IDs in the saved main track before revising.")
    original_captions = {row["id"]: row for row in plan.get("captions", [])}
    captions = []
    for row in rows:
        if row.get("trackKind") != "captions" or row.get("nested") or row.get("kind") == "composition":
            continue
        key = row.get("elementId") or row["id"]
        element = read_element(row)
        attributes = element.get("attributes", {})
        text = element.get("text", "").strip()
        start, end = on_grid(row.get("absStart")), on_grid(row.get("absEnd"))
        matching = [cut for cut in cuts if start is not None and end is not None and
                    cut["from"] - 1e-6 <= start < end <= cut["to"] + 1e-6]
        if len(matching) != 1 or not text:
            unresolved.append({"id": key, "reason": "Caption spans a cut, lacks source bounds or has no readable text."})
            continue
        cut = matching[0]
        marker = attributes.get("data-studio-cue")
        original = original_captions.get(marker, {})
        anchor = {"source": cut["source"], "keep": cut["id"],
                  "start": max(cut["start"], start + cut["start"] - cut["from"]),
                  "end": min(cut["end"], end + cut["start"] - cut["from"])}
        captions.append({"id": key, "planId": marker, "anchor": anchor, "text": text,
                         "style": attributes.get("style"), "alignmentReview": text != original.get("text") or
                         any(abs(anchor[field] - on_grid(original.get("anchor", {}).get(field, -1))) > 1e-5
                             for field in ("start", "end"))})
    if not cuts:
        unresolved.append({"reason": "No source-backed main-track cuts recovered. Map this project manually."})
    return {"project": str(root), "duration": native["duration"], "sourceCuts": cuts,
            "captions": captions, "savedTracks": native["tracks"], "unresolved": unresolved}
