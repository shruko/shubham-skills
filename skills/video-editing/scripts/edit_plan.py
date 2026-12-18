"""Validate and compile the versioned, source-clock edit plan."""

import hashlib
import json
import math
from pathlib import Path
import re

from asset_library import former_sound_path, library_asset
from inspect_reel import probe_video
from hyperframes_motion import RENDERERS


ROLES = {"hook", "context", "proof", "payoff", "cta"}
CATALOG = json.loads((Path(__file__).resolve().parents[1] / "effects.json").read_text(encoding="utf-8"))
CAPTION_PRESETS = json.loads((Path(__file__).resolve().parents[1] / "caption-presets.json").read_text(encoding="utf-8"))
LEGACY_EFFECTS = {}
for family, item in CATALOG.items():
    for variant, recipe in item["variants"].items():
        LEGACY_EFFECTS.setdefault(recipe["visual"], (family, variant))

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value, label):
    require(isinstance(value, str) and value.strip(), f"{label} needs text.")
    return value.strip()


def number(value, label, low=0, high=math.inf):
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high,
            f"{label} must be a finite number between {low:g} and {high:g}.")
    return value


def seconds(value, fps):
    return round(number(value, "Source time") * fps)


def interval(row, fps):
    start, end = (seconds(row[key], fps) for key in ("start", "end"))
    require(start < end, f"{row.get('id', 'Range')} must cover at least one frame.")
    return start, end


def caption_word_timings(word_ids, alignment, cue, source_start, fps):
    """Project reviewed display tokens onto the selected keep's frame grid."""
    offset = cue["from"] - seconds(source_start, fps)
    timings = []
    previous_end = cue["from"]
    for word_id in word_ids:
        word = alignment.get(word_id)
        if not word or word["start"] is None or word["end"] is None:
            return []
        start = seconds(word["start"], fps) + offset
        end = seconds(word["end"], fps) + offset
        if not previous_end <= start < end <= cue["to"]:
            return []
        timings.append({"from": start, "to": end})
        previous_end = end
    return timings


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def indexed(rows, label):
    require(isinstance(rows, list), f"{label} must be an array.")
    result = {}
    for row in rows:
        require(isinstance(row, dict), f"{label} entries must be objects.")
        key = row.get("id")
        require(isinstance(key, str) and ID.fullmatch(key), f"Invalid {label} ID: {key!r}.")
        require(key not in result, f"Duplicate {label} ID: {key}.")
        result[key] = row
    return result


def file_for(folder, value):
    path = (folder / nonempty(value, "Path")).resolve()
    require(path.is_file(), f"Missing file: {path}")
    return path


def project_asset_file(folder, value):
    value = nonempty(value, "Asset path")
    if value.startswith("library:"):
        return library_asset(value.removeprefix("library:"))
    path = (folder / value).resolve()
    if not path.is_file():
        path = former_sound_path(path)
    require(path.is_file(), f"Missing file: {path}")
    return path


def media_info(path, kind, fps):
    if kind == "audio":
        from subprocess import check_output
        metadata = json.loads(check_output([
            "ffprobe", "-v", "error", "-select_streams", "a:0",
            "-show_entries", "stream=index,duration:format=duration", "-of", "json", str(path)
        ]))
        require(metadata.get("streams"), f"No audio stream: {path}")
        duration = metadata["streams"][0].get("duration") or metadata["format"]["duration"]
        if duration == "N/A":
            duration = metadata["format"]["duration"]
        return {"frames": math.floor(float(duration) * fps + 1e-4)}
    if kind == "image":
        probe_video(path)
        return {}
    picture, duration, audio = probe_video(path)
    require(duration is not None, f"Unknown video duration: {path}")
    return {"frames": math.floor(duration * fps + 1e-4), "audio": audio, "stream": picture["index"], "pixelFormat": picture.get("pix_fmt", ""),
            "alpha": picture.get("tags", {}).get("alpha_mode") == "1" or picture.get("pix_fmt", "").startswith(
                ("yuva", "gbrap", "rgba", "argb", "bgra", "abgr", "ya"))}


def compile_plan(path, opening=None):
    plan = read_json(path)
    require(type(plan.get("version")) is int and plan["version"] == 1, "Expected edit plan version 1.")
    canvas = plan["canvas"]
    width, height = (canvas[key] for key in ("width", "height"))
    require(all(type(size) is int and 2 <= size <= 4096 and size % 2 == 0 for size in (width, height)),
            "Width and height must be even integers between 2 and 4096.")
    fps = number(canvas["fps"], "Frame rate", 1, 120)
    folder = path.parent

    sources = {}
    alignments = {}
    for key, row in indexed(plan["sources"], "source").items():
        original = file_for(folder, row["path"])
        sources[key] = {"path": str(original), **media_info(original, "video", fps),
                        "fit": row.get("fit", "contain"),
                        "gainDb": number(row.get("gainDb", 0), "Dialogue gain", -60, 12)}
        require(sources[key]["fit"] in ("contain", "cover"), f"Invalid fit for {key}.")
        if row.get("alignment"):
            aligned = read_json(file_for(folder, row["alignment"]))
            require(aligned["version"] == 1 and aligned["sha256"] == digest(original),
                    f"Alignment is stale or unsupported for {key}.")
            alignments[key] = aligned

    assets = {}
    for key, row in indexed(plan.get("assets", []), "asset").items():
        kind = row["kind"]
        require(kind in ("video", "image", "audio"), f"Unknown asset kind: {kind}.")
        asset_path = project_asset_file(folder, row["path"])
        signature = digest(asset_path)
        require(row.get("sha256", signature) == signature, f"Asset hash changed: {key}.")
        assets[key] = {"path": str(asset_path), "kind": kind, "sha256": signature,
                       **media_info(asset_path, kind, fps)}
        if row.get("nativeId"):
            assets[key]["nativeId"] = nonempty(row["nativeId"], "Native asset ID")

    openings = indexed(plan.get("openings", []), "opening")
    if openings:
        require(len(openings) == 3, "Compare three source-backed openings.")
        for key, row in openings.items():
            nonempty(row["reason"], "Opening reason")
            nonempty(row["evidence"], "Opening evidence")
            require(bool(row["keep"]), f"Opening {key} needs a source range.")
    if opening is not None or openings:
        opening = opening or plan.get("selectedOpening")
        require(opening in openings, "Select one of the plan's openings.")

    def assemble(rows):
        timeline = []
        cursor = 0
        for key, row in indexed(rows, "keep").items():
            source = row["source"]
            start, end = interval(row, fps)
            require(end <= sources[source]["frames"], f"Keep {key} exceeds {source}.")
            timeline.append({"id": key, "source": source, "start": start, "end": end,
                             "from": cursor, "to": cursor + end - start,
                             "reason": nonempty(row["reason"], f"Keep {key} reason"),
                             "framing": {name: number(row["framing"][name], f"Framing {name}", *limits)
                                         for name, limits in {"x": (0, 1), "y": (0, 1), "scale": (1, 2)}.items()
                                         if name in row.get("framing", {})}})
            cursor = timeline[-1]["to"]
        require(bool(timeline), "At least one keep range is required.")
        return timeline

    base = plan["keep"]
    comparisons = {key: {**row, "preview": assemble(row["keep"]),
                         "frames": assemble(row["keep"] + base)[-1]["to"]}
                   for key, row in openings.items()}
    cuts = assemble(openings[opening]["keep"] + base if opening else base)
    active_keeps = {row["id"] for row in cuts}
    other_openings = {row["id"] for key, variant in openings.items() if key != opening
                      for row in variant["keep"]} - active_keeps
    duration = cuts[-1]["to"]
    issues = []

    def project(anchor, label, point=False):
        a = anchor["anchor"]
        source = a["source"]
        start = seconds(a["start"], fps)
        end = start + 1 if point else interval(a, fps)[1]
        require(end <= sources[source]["frames"], f"{label} anchor exceeds {source}.")
        keep = a.get("keep")
        if keep in other_openings:
            return []
        matches = [cut for cut in cuts if cut["source"] == source and
                   (keep is None or keep == cut["id"]) and cut["start"] <= start < end <= cut["end"]]
        if not matches:
            issues.append({"id": label, "message": "Anchor intersects removed footage or its keep is missing."})
        if len(matches) > 1 and a.get("repeat") is not True:
            issues.append({"id": label, "message": "Anchor matches repeated footage. Specify keep or repeat."})
            return []
        return [{**{k: v for k, v in anchor.items() if k != "anchor"},
                 "keep": cut["id"], "from": cut["from"] + start - cut["start"],
                 "to": cut["from"] + end - cut["start"]} for cut in matches]

    decisions = []
    for key, row in indexed(plan.get("cuts", []), "cut decision").items():
        start, end = interval(row, fps)
        require(end <= sources[row["source"]]["frames"], f"Cut {key} exceeds source.")
        require(row["decision"] in ("remove", "keep"), f"Cut {key} needs a reviewed decision.")
        if row["decision"] == "remove" and any(
            cut["source"] == row["source"] and start < cut["end"] and end > cut["start"] for cut in cuts
        ):
            issues.append({"id": key, "message": "Approved removal overlaps the assembled timeline."})
        if row["decision"] == "keep" and not any(
            cut["source"] == row["source"] and cut["start"] <= start < end <= cut["end"] for cut in cuts
        ):
            issues.append({"id": key, "message": "Reviewed keep is absent from the assembled timeline."})
        decisions.append({**row, "start": start, "end": end, "reason": nonempty(row["reason"], "Cut reason")})

    def rows(name, point=False):
        return [(row, cue) for key, row in indexed(plan.get(name, []), name).items()
                for cue in project(row, key, point)]

    scenes = []
    ledger = []
    for row, scene in rows("scenes"):
        require(row["role"] in ROLES, f"Invalid story role for {row['id']}.")
        nonempty(row["purpose"], "Beat purpose")
        if "title" in row:
            nonempty(row["title"], "Beat title")
            require(row.get("titleStyle", "hook") in ("hook", "editorial", "showcase"), "Unknown beat title style.")
            number(row.get("titleY", .16), "Title y", .08, .86)
        scene["broll"] = []
        for shot in row.get("broll", []):
            asset = assets[shot["asset"]]
            require(asset["kind"] in ("video", "image"), "B-roll must be a video or still.")
            at = seconds(shot.get("offset", 0), fps) + scene["from"]
            frames = seconds(shot["duration"], fps)
            source_start = seconds(shot.get("start", 0), fps)
            require(0 < frames and at + frames <= scene["to"], "B-roll exceeds its scene.")
            if asset["kind"] == "video":
                require(source_start + frames <= asset["frames"], f"Short B-roll: {shot['asset']}.")
            else:
                require(source_start == 0, "Still B-roll starts at zero.")
            purpose = nonempty(shot["purpose"], "B-roll purpose")
            callback = shot.get("callback")
            if callback is not None:
                nonempty(callback, "Callback reason")
            entry = {"asset": shot["asset"], "sha256": asset["sha256"], "start": source_start,
                     "end": source_start + frames, "from": at, "to": at + frames,
                     "purpose": purpose, "callback": callback, "scene": row["id"],
                     "layout": shot.get("layout", "fill")}
            require(entry["layout"] in {"fill", "pip", "screen"}, "Unknown B-roll layout.")
            if not callback and any(old["sha256"] == entry["sha256"] and
                                    (asset["kind"] == "image" or
                                     old["start"] < entry["end"] and old["end"] > entry["start"])
                                    for old in ledger):
                issues.append({"id": row["id"], "message": f"Repeated B-roll {shot['asset']}; record a callback."})
            ledger.append(entry)
            scene["broll"].append(entry)
        scenes.append(scene)
    scenes.sort(key=lambda row: row["from"])
    require(all(a["to"] <= b["from"] for a, b in zip(scenes, scenes[1:])), "Story beats overlap.")
    payoff = [row["to"] for row in scenes if row["role"] == "payoff"]
    if plan.get("fullReel") is True:
        for role in ("hook", "proof", "payoff"):
            if not any(row["role"] == role for row in scenes):
                issues.append({"id": role, "message": f"Full Reel needs a {role} beat."})
        if not openings:
            issues.append({"id": "openings", "message": "Full Reel needs three rough openings."})
    for scene in scenes:
        if scene["role"] == "cta" and (not payoff or max(payoff) > scene["from"]):
            issues.append({"id": scene["id"], "message": "Close the payoff before the CTA."})

    caption_preset = plan.get("captionPreset")
    if caption_preset is not None:
        require(isinstance(caption_preset, str) and caption_preset in CAPTION_PRESETS,
                f"Unknown caption preset: {caption_preset}.")
    captions = []
    for row, cue in rows("captions"):
        text = nonempty(row["text"], "Reviewed caption text")
        require(len(text.splitlines()) <= 2, f"Caption {row['id']} uses more than two explicit lines.")
        alignment = alignments.get(row["anchor"]["source"], {})
        words = {word["id"]: word for phrase in alignment.get("phrases", []) for word in phrase["words"]}
        start = row["anchor"]["start"]
        end = row["anchor"]["end"]
        cue["sourceSpeech"] = " ".join(
            word["recognized"] for word in words.values()
            if word["start"] is not None and start <= (word["start"] + word["end"]) / 2 < end
        )
        preset = row.get("preset", caption_preset)
        if preset is not None:
            require(isinstance(preset, str) and preset in CAPTION_PRESETS, f"Unknown caption preset: {preset}.")
            cue["preset"] = preset
        if "wordIds" in row:
            word_ids = cue.pop("wordIds")
            require(preset and isinstance(word_ids, list) and len(word_ids) == len(text.split()) and
                    all(isinstance(word_id, str) and ID.fullmatch(word_id) for word_id in word_ids),
                    f"Caption {row['id']} needs a preset and one aligned word ID per display token.")
            timings = caption_word_timings(word_ids, words, cue, start, fps)
            if timings:
                cue["wordTimings"] = timings
        treatment = row.get("treatment", "steady")
        require(treatment in ("steady", "keyword", "backed"), f"Unknown caption treatment: {treatment}.")
        for option, limit in {"x": (.15, .85), "y": (.12, .88), "scale": (.65, 1.4)}.items():
            if option in row or option in plan.get("captionStyle", {}):
                cue[option] = number(row.get(option, plan.get("captionStyle", {}).get(option)),
                                     f"Caption {option}", *limit)
        for option in ("color", "accentColor"):
            value = row.get(option, plan.get("captionStyle", {}).get(option))
            if value is not None:
                require(isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value),
                        f"Caption {option} requires a six-digit hex color.")
                cue[option] = value
        if treatment == "keyword":
            keyword = row["keyword"]
            display_word = nonempty(keyword["text"], "Caption keyword")
            require(text.count(display_word) == 1,
                    f"{row['id']} needs one exact display keyword.")
            word = words.get(keyword["word"])
            if word and word["start"] is not None:
                cue["accent"] = project({"anchor": {"source": row["anchor"]["source"],
                                                    "start": word["start"], "end": word["end"],
                                                    "keep": cue["keep"]}}, row["id"])
                if cue["accent"] and cue["from"] <= cue["accent"][0]["from"] < cue["accent"][0]["to"] <= cue["to"]:
                    cue["accent"] = {**cue["accent"][0], "text": display_word}
                else:
                    issues.append({"id": row["id"], "message": "Keyword timing falls outside its caption."})
                    cue.pop("accent", None)
            else:
                issues.append({"id": row["id"], "message": "Keyword lacks aligned word times; use a reviewed phrase."})
        captions.append(cue)
    captions.sort(key=lambda row: row["from"])
    require(all(a["to"] <= b["from"] for a, b in zip(captions, captions[1:])), "Captions overlap.")

    effects = []
    for row, cue in rows("effects"):
        effect = nonempty(row["effect"], "Effect")
        require(row.get("renderer", "hyperframes") in {"hyperframes", "remotion"},
                "Archived native plans need fresh effect inputs. Use HyperFrames for new plans.")
        family, default_variant = LEGACY_EFFECTS.get(effect, (effect, None)) if effect not in CATALOG else (effect, None)
        require(family in CATALOG, f"Unknown effect: {effect}. See effects.json.")
        preset = CATALOG[family]
        variant = row.get("variant", default_variant or next(iter(preset["variants"])))
        require(variant in preset["variants"], f"Unknown variant for {family}: {variant}.")
        recipe = preset["variants"][variant]
        require(recipe["visual"] in RENDERERS, f"{family}/{variant} is a recipe without a native composition.")
        props = {**cue.get("props", {})}
        props.pop("style", None)
        if "style" in recipe:
            props["style"] = recipe["style"]
        cue.update(effect=family, variant=variant, visual=recipe["visual"], props=props,
                   needsLiveBase=recipe.get("live", False))
        cue.pop("renderer", None)
        for reference in row.get("assets", {}).values():
            require(reference in assets, f"Unknown effect asset: {reference}.")
        validate_visual(cue, assets, fps, recipe)
        cue["events"] = {}
        for name, at in row.get("events", {}).items():
            anchors = at if isinstance(at, list) else [at]
            mapped = [placement[0]["from"] for time in anchors
                      if (placement := project({"anchor": {**time, "keep": cue["keep"]}}, row["id"], True))]
            require(all(cue["from"] <= point < cue["to"] for point in mapped),
                    f"Events must be inside {row['id']}.")
            if len(mapped) == len(anchors):
                cue["events"][name] = mapped if isinstance(at, list) else mapped[0]
        if cue["visual"] in ("apple-toggles", "checklist", "todo", "check-pills") and "switches" in cue["events"]:
            times = cue["events"]["switches"]
            require(isinstance(times, list) and len(times) == len(row["props"]["items"])
                    and times == sorted(set(times)), "Provide one increasing switch cue per row.")
        if cue["visual"] == "winksend-walkthrough":
            targets = row.get("props", {}).get("targets", [])
            times = cue["events"].get("targets", [])
            require(isinstance(times, list) and len(times) == len(targets) and times == sorted(set(times)),
                    "Walkthrough requires one increasing source event per target.")
        effects.append(cue)

    sounds = []
    for row, cue in rows("sounds", point=True):
        asset = assets[row["asset"]]
        require(asset["kind"] == "audio", f"{row['asset']} must be audio.")
        number(row.get("gainDb", -18), "SFX gain", -60, 6)
        start = seconds(row.get("assetStart", 0), fps)
        frames = seconds(row["duration"], fps) if "duration" in row else asset["frames"] - start
        require(0 < frames <= asset["frames"] - start, f"Invalid audio interval for {row['id']}.")
        require(cue["from"] + frames <= duration, f"Sound {row['id']} exceeds the edit.")
        nonempty(row["purpose"], "Sound purpose")
        require(row.get("bus", "sfx") in {"sfx", "music", "ambience"}, "Unknown audio bus.")
        sounds.append({**cue, "start": start, "to": cue["from"] + frames})

    return {"version": 1, "canvas": canvas, "duration": duration, "sources": sources,
            "assets": assets, "cuts": cuts, "decisions": decisions, "scenes": scenes,
            "openings": comparisons, "selectedOpening": opening, "captions": captions,
            "effects": effects, "sounds": sounds, "footage": ledger, "issues": issues}


def validate_visual(cue, assets, fps, recipe):
    kind = cue["visual"]
    props = cue.get("props", {})
    refs = cue.get("assets", {})
    for key in ("x", "y"):
        if key in props:
            number(props[key], f"Effect {key}", .05, .95)
    for slot, reference in refs.items():
        item = assets[reference]
        require(item["kind"] in ("video", "image"), f"{cue['id']} needs a visual asset at {slot}.")
        if item["kind"] == "video":
            required = cue["to"] - cue["from"]
            start = seconds(props.get("assetStarts", {}).get(slot, 0), fps)
            require(start + required <= item["frames"], f"Short effect asset: {reference}.")
    required_slots = recipe.get("assets", [])
    require(all(slot in refs for slot in required_slots), f"{kind} needs {', '.join(required_slots)}.")
    if recipe.get("text"):
        require(len(nonempty(props.get("text"), f"{kind} title")) <= 60, f"Use shorter {kind} copy.")
    if recipe.get("label"):
        nonempty(props.get("label"), f"{kind} label")
    if recipe.get("items"):
        validate_text_list(props.get("items"), *recipe["items"], f"{kind} items")
    if recipe.get("cards"):
        count = sum(slot.startswith("card") for slot in refs)
        require(recipe["cards"] <= count <= 10, f"Supply {recipe['cards']} to ten cards for {kind}.")
    if "still" in required_slots:
        require(assets[refs["still"]]["kind"] == "image", f"{kind} needs a still from the selected shot.")
    if "zoom" in props:
        number(props["zoom"], "Additional camera zoom", 0, .5)
    if kind == "locked-on" and recipe.get("style") != "phone":
        track = props.get("faceTrack")
        require(isinstance(track, list) and len(track) >= 2, "Tracked Brackets needs at least two face samples.")
        points = [number(point["at"], "Face sample time", 0, (cue["to"] - cue["from"])/fps) for point in track]
        require(points == sorted(set(points)), "Face samples must increase.")
        for point in track:
            for key in ("x", "y", "width", "height"):
                number(point[key], f"Face sample {key}", .02, .98)
    if kind == "orbit":
        require(any(slot.startswith("card") for slot in refs), "Orbit needs at least one card.")
    if kind == "countdown-flip":
        require(isinstance(props.get("clock", "00:03"), str) and
                re.fullmatch(r"\d\d:[0-5]\d", props.get("clock", "00:03")),
                "Countdown Flip needs MM:SS.")
    if kind == "tier-list":
        tiers = props.get("tiers", ["S", "A", "B", "C", "D", "F"])
        require(isinstance(tiers, list) and 2 <= len(tiers) <= 6 and
                all(isinstance(tier, str) and tier.strip() for tier in tiers) and len(set(tiers)) == len(tiers)
                and props.get("tier") in tiers, "Tier List needs distinct rows and a valid verdict tier.")
    if kind == "shortcut-rain":
        keys = props.get("keys", ["⌘", "⇧", "K", "J", "L"])
        require(isinstance(keys, list) and 1 <= len(keys) <= 18 and
                all(isinstance(key, str) and 1 <= len(key) <= 5 for key in keys),
                "Shortcut Rain needs 1–18 short key legends.")
    if "shot" in required_slots:
        require(assets[refs["shot"]]["kind"] == "video", f"{kind} needs a synchronized shot video.")
    if "foreground" in required_slots:
        foreground = assets[refs["foreground"]]
        require(foreground["kind"] == "video" and foreground["alpha"],
            f"{kind} needs a synchronized video with an alpha channel for the presenter.")
    if kind == "place-in-grid":
        require(sum(slot.startswith("card") for slot in refs) == 8, "Place in Grid needs eight surrounding tiles.")
        if "items" in props:
            validate_text_list(props["items"], 9, 9, 12, "Grid figures")
    labels = {
        "apple-toggles": (1, 4, 32), "glass-widgets": (1, 4, 46), "checklist": (1, 5, 48),
        "over-the-shoulder-zoom": (2, 2, 20), "messages": (1, 4, 76), "headline-wall": (2, 5, 52),
        "halftone-paper": (1, 4, 36),
    }
    if kind in labels:
        low, high, max_chars = labels[kind]
        validate_text_list(props.get("items"), low, high, max_chars, f"{kind} row labels")
    if kind == "match-cut":
        pages = props.get("pages")
        validate_text_list(pages, 2, 8, 350, "Match Cut passages")
        require(cue["to"] - cue["from"] >= len(pages) * 3, "Allow at least three frames per match-cut page.")
    text_limits = {"liquid-glass-graph": 24, "match-cut": 20, "led-sign": 14, "checklist": 28,
                   "huge-strike": 20, "crayon-write": 24, "select-resize": 8, "tape-label": 25,
                   "profile-wall": 24, "headline-wall": 26, "timeline": 13}
    if kind in text_limits:
        require(len(nonempty(props.get("text"), f"{kind} label")) <= text_limits[kind],
                f"Use a shorter {kind} label.")
    if kind in ("profile-wall", "headline-wall"):
        require(len(nonempty(props.get("label"), f"{kind} figure")) <= 12, "Use a short proof figure.")
    if kind in ("liquid-glass-graph", "wave-trim", "over-the-shoulder-zoom"):
        low, high, limit = (5, 36, 1) if kind == "wave-trim" else (2, 12, 1e7)
        values = props.get("values")
        require(isinstance(values, list) and low <= len(values) <= high, f"Provide {low} to {high} measured values.")
        for value in values:
            number(value, f"{kind} value", 0, limit)
    if "accent" in props and kind in {"liquid-glass-graph", "led-sign", "huge-strike", "crayon-write", "tape-label"}:
        require(re.fullmatch(r"#[0-9a-fA-F]{6}", nonempty(props["accent"], "Accent")),
                "Accent color must use six-digit hex.")
    if kind == "liquid-glass-graph":
        number(props.get("countFrom", 0), "Starting counter value", 0, 1e7)
        suffix = props.get("suffix", "")
        require(isinstance(suffix, str) and len(suffix) <= 4, "Use a short graph unit.")
    if kind == "winksend-walkthrough":
        number(props.get("aspect", .5625), "Screen aspect ratio", .3, 4)
        number(props.get("width", .78), "Screen width", .3, .98)
        for box in props.get("targets", []):
            x, y, width, height = (number(box[key], f"Target {key}", 0, 1)
                                   for key in ("x", "y", "width", "height"))
            require(0 < width <= 1 - x and 0 < height <= 1 - y,
                    "Walkthrough highlight must fit the supplied screen.")

def validate_text_list(items, low, high, max_chars, label):
    require(isinstance(items, list) and low <= len(items) <= high and
            all(isinstance(item, str) and 1 <= len(item.strip()) <= max_chars for item in items),
            f"{label} needs {low}–{high} text entries up to {max_chars} characters.")
