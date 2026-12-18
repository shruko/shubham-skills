"""Create the single editable HyperFrames project from a reviewed source-clock plan."""

from html import escape
from pathlib import Path
import re
from shutil import copy2
from tempfile import TemporaryDirectory

from asset_library import LIBRARY, library_asset
from edit_media import ffmpeg
from edit_plan import CAPTION_PRESETS, require, write_json
from hyperframes_motion import STYLE, write_effect
from studio_runtime import DEPENDENCIES, GSAP, gsap_path, verified_gsap


ROOT_TEMPLATE = Path(__file__).with_name("hyperframes-project.html")
COMPONENTS = ROOT_TEMPLATE.parents[1] / "hyperframes"
FONT_FACES = {item["file"]: item["face"] for item in LIBRARY["fonts"] if "face" in item}


def fill(template, **values):
    return re.sub(r"{{([A-Z_]+)}}", lambda match: str(values[match[1]]), template.read_text(encoding="utf-8"))


def clip(clip_id, start, duration, lane, extra_class=""):
    classes = "clip" + (" " + extra_class if extra_class else "")
    return f'id="{clip_id}" class="{classes}" data-start="{start}" data-duration="{duration}" data-track-index="{lane}"'


def volume(db):
    require(db <= 12, "HyperFrames clip gain supports up to +12 dB.")
    return f'{min(3.98, 10 ** (db / 20)):.6f}'


def captions(plan, project, time):
    width, height = (plan["canvas"][key] for key in ("width", "height"))
    faces = {}
    markup = []
    for cue in plan["captions"]:
        start, end = cue["from"], cue["to"]
        preset = cue.get("preset", "steady")
        font = 'system-ui,sans-serif'
        face = {"weight": "700"}
        font_size = width * (.055 if height > width else .036)
        longest = max(map(len, cue["text"].splitlines()))
        if preset in CAPTION_PRESETS:
            config = CAPTION_PRESETS[preset]
            name = config["fontFile"]
            font = f"Studio{Path(name).stem.replace('-', '')},system-ui,sans-serif"
            face = FONT_FACES[name]
            if name == "Inter.ttf":
                face = {**face, "weight": "700"}
            if name not in faces:
                try:
                    source = library_asset(f"fonts/{name}")
                except ValueError:
                    # System typography is usable on a first run with no optional stock assets.
                    source = None
                if source:
                    (project / "assets/fonts").mkdir(exist_ok=True)
                    copy2(source, project / "assets/fonts" / name)
                    faces[name] = (f"@font-face {{ font-family:{font.split(',')[0]}; src:url('assets/fonts/{name}'); "
                                   f"font-weight:{FONT_FACES[name]['weight']}; font-style:{face.get('style', 'normal')}; }}")
            width_scale = 1 if height > width else .66
            font_size = width * width_scale * min(config["size"], config["widthFactor"] / longest) / 100
        word_timings = iter(cue.get("wordTimings", []))
        accent = cue.get("accent")
        accent_start = cue["text"].index(accent["text"]) if accent else -1
        accent_end = accent_start + len(accent["text"]) if accent else -1
        chunks = []
        for match in re.finditer(r"\s+|\S+", cue["text"]):
            token = match.group()
            if token.isspace():
                chunks.append(token)
                continue
            timing = next(word_timings, None)
            selected = match.start() < accent_end and accent_start < match.end()
            if selected:
                timing = timing or accent
            if timing:
                attrs = (f' data-word-start="{time(timing["from"] - start)}"'
                         f' data-word-end="{time(timing["to"] - start)}"')
                if selected:
                    attrs += (f' data-accent-start="{time(accent["from"] - start)}"'
                              f' data-accent-end="{time(accent["to"] - start)}"')
                chunks.append(f'<span class="caption-word"{attrs}>{escape(token)}</span>')
            else:
                chunks.append(escape(token))
        x = cue.get("x", .5)
        y = cue.get("y", .68 if height > width else .84)
        style = [f'--caption-x:{x * 100:g}%', f'--caption-y:{y * 100:g}%',
                 f'--caption-width:{min(.8, 2 * min(x - .05, .95 - x)) * 100:g}%',
                 f'font-family:{font}', f'font-size:{font_size * cue.get("scale", 1):.2f}px',
                 f'font-weight:{face["weight"]}', f'font-style:{face.get("style", "normal")}']
        for key, variable in (("color", "--caption-color"), ("accentColor", "--caption-accent")):
            if key in cue:
                style.append(f'{variable}:{cue[key]}')
        attrs = clip(f"caption-{cue['id']}-{cue['keep']}", time(start), time(end - start), 5,
                     f"caption-line {preset} {cue.get('treatment', 'steady')}")
        markup.append(f'<p {attrs} data-track-kind="captions" data-studio-cue="{cue['id']}" style="{";".join(style)}">{"".join(chunks)}</p>')
    return markup, "\n".join(faces.values())


def write_project(plan, project):
    """Publish a fresh project atomically; a revision always uses the saved source."""
    if project.exists():
        raise FileExistsError(f"Use the saved HyperFrames project for revisions: {project}")
    project.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".hyperframes-", dir=project.parent) as scratch:
        staged = Path(scratch) / "project"
        staged.mkdir()
        assemble_project(plan, staged)
        if project.exists():
            raise FileExistsError(f"HyperFrames project already exists: {project}")
        staged.rename(project)


def assemble_project(plan, project):
    video = plan["canvas"]
    fps, width, height = (video[key] for key in ("fps", "width", "height"))
    (project / "assets").mkdir()
    (project / "compositions").mkdir()
    files = {}
    markup = []
    lane_ends = {}

    def time(frames):
        return f"{frames / fps:.9f}".rstrip("0").rstrip(".")

    def media(row):
        original = Path(row["path"])
        if original not in files:
            alpha_convert = row.get("alpha") and original.suffix.lower() != ".webm"
            suffix = ".webm" if alpha_convert else original.suffix.lower()
            target = project / "assets" / f"media-{len(files) + 1}{suffix}"
            if alpha_convert:
                ffmpeg(["-v", "error", "-i", str(original), "-map", f'0:{row["stream"]}', "-an",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-crf", "26",
                        "-b:v", "0", str(target)])
            else:
                copy2(original, target)
            files[original] = f"assets/{target.name}"
        return files[original]

    def interval(row, clip_id, lane, extra_class=""):
        return clip(clip_id, time(row["from"]), time(row["to"] - row["from"]), lane, extra_class)

    def lane(row, base):
        # Reserve separate editable track groups and only allocate extra tracks for actual overlaps.
        choices = lane_ends.setdefault(base, [])
        index = next((index for index, end in enumerate(choices) if end <= row["from"]), len(choices))
        if index == len(choices):
            choices.append(row["to"])
        else:
            choices[index] = row["to"]
        return base + 10 * index

    source_map = {}
    for cut in plan["cuts"]:
        source = plan["sources"][cut["source"]]
        src = media(source)
        source_map[src] = cut["source"]
        trim = f'data-media-start="{time(cut["start"])}"'
        picture = f'cut-{cut["id"]}'
        playback = "muted"
        if source["audio"]:
            link = f'data-link="{picture}" data-sync-origin="{picture}"'
            playback = f'muted {link}'
            dialogue = f'dialogue-{cut["id"]}'
            markup.append(f'<audio {interval(cut, dialogue, 1)} {trim} {link} src="{src}" '
                          f'data-volume="{volume(source["gainDb"])}"></audio>')
        framing = cut.get("framing", {})
        x, y, scale = (framing.get("x", .5) * 100, framing.get("y", .5) * 100, framing.get("scale", 1))
        markup.append(f'<video {interval(cut, picture, 0)} {trim} {playback} playsinline src="{src}" '
                      f'style="object-fit:{source["fit"]};object-position:{x:g}% {y:g}%;'
                      f'transform-origin:{x:g}% {y:g}%;scale:{scale:g}"></video>')
    for index, shot in enumerate(sorted(plan["footage"], key=lambda row: row["from"]), 1):
        asset = plan["assets"][shot["asset"]]
        attrs = interval(shot, f"broll-{index}-{shot['asset']}", lane(shot, 2), f"broll-{shot.get('layout', 'fill')}")
        src = media(asset)
        if asset["kind"] == "video":
            markup.append(f'<video {attrs} data-media-start="{time(shot["start"])}" '
                          f'muted playsinline src="{src}" style="z-index:2"></video>')
        else:
            markup.append(f'<img {attrs} src="{src}" style="z-index:2" alt="">')
    for scene in plan["scenes"]:
        if scene.get("title"):
            attrs = interval(scene, f"title-{scene['id']}-{scene['keep']}", 3)
            style = scene.get("titleStyle", "hook")
            y = scene.get("titleY", .16) * 100
            markup.append(f'<p {attrs} data-track-kind="graphics" data-title-style="{style}" '
                          f'style="z-index:12;top:{y:g}%">{escape(scene["title"])}</p>')
    sound_lanes = {"sfx": 6, "music": 7, "ambience": 8}
    for sound in sorted(plan["sounds"], key=lambda row: row["from"]):
        attrs = interval(sound, f"sound-{sound['id']}-{sound['keep']}", lane(sound, sound_lanes[sound.get("bus", "sfx")]))
        src = media(plan["assets"][sound["asset"]])
        markup.append(f'<audio {attrs} data-media-start="{time(sound["start"])}" src="{src}" '
                      f'data-volume="{volume(sound.get("gainDb", -18))}"></audio>')

    motion = []
    for cue in sorted(plan["effects"], key=lambda row: row["from"]):
        paths = {slot: media(plan["assets"][key]) for slot, key in cue.get("assets", {}).items()}
        key = f"effect-{cue['id']}-{cue['keep']}"
        filename = f"compositions/{key}.html"
        write_effect(cue, plan, project / filename, key, paths, time)
        markup.append(f'<div {interval(cue, key + "-mount", lane(cue, 4))} data-composition-id="{key}" '
                      f'data-composition-src="{filename}" data-track-kind="graphics" '
                      f'data-width="{width}" data-height="{height}" style="z-index:8"></div>')
        motion.append({**cue, "projectAssets": paths, "pictureClip": f'cut-{cue["keep"]}', "composition": filename})
    if motion:
        copy2(STYLE, project / "assets/motion.css")
    lines, fonts = captions(plan, project, time)
    if lines:
        copy2(COMPONENTS / "captions.css", project / "assets/captions.css")
    gsap = gsap_path()
    if verified_gsap(gsap):
        copy2(gsap, project / "assets" / gsap.name)
        gsap_src = f"assets/{gsap.name}"
    else:
        gsap_src = GSAP["url"]
    write_json(project / "motion-cues.json", {"fps": fps, "cues": motion, "sourceMedia": source_map})
    pin = DEPENDENCIES["hyperframes"]["commit"]
    registry = f"https://raw.githubusercontent.com/heygen-com/hyperframes/{pin}/registry"
    write_json(project / "hyperframes.json", {
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": registry,
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
    })
    (project / "index.html").write_text(fill(
        ROOT_TEMPLATE, WIDTH=width, HEIGHT=height, FPS=fps, DURATION=time(plan["duration"]),
        CLIPS="\n".join(markup + lines), GSAP_SRC=gsap_src, FONT_FACES=fonts,
        MOTION_STYLE='<link rel="stylesheet" href="assets/motion.css">' if motion else "",
        CAPTION_STYLE='<link rel="stylesheet" href="assets/captions.css">' if lines else "",
        CAPTION_SCRIPT=(COMPONENTS / "captions.js").read_text(encoding="utf-8") if lines else ""), encoding="utf-8")
