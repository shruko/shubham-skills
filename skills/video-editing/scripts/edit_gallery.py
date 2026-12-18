"""Build a native HyperFrames showcase from synthetic media and the component catalog."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from edit_hyperframes import write_project
from edit_alignment import import_alignment
from edit_media import ffmpeg
from edit_plan import CAPTION_PRESETS, CATALOG, compile_plan, write_json
from studio_paths import workspace


def sample_props(recipe):
    visual = recipe["visual"]
    props = {"text": "MAKE IT CLEAR", "label": "Result", "items": ["Research", "Demonstrate", "Review"],
             "values": [18, 34, 29, 46, 54, 64], "clock": "00:04"}
    if "items" in recipe:
        props["items"] = [f"Step {index + 1}" for index in range(recipe["items"][0])]
    if visual == "place-in-grid":
        props["items"] = [str(index + 1) for index in range(9)]
    extras = {
        "locked-on": {"faceTrack": [{"at": 0, "x": .45, "y": .44, "width": .30, "height": .36},
                                   {"at": 1.7, "x": .56, "y": .50, "width": .28, "height": .33}]},
        "over-the-shoulder-zoom": {"items": ["Before", "After"], "values": [30, 61]},
        "wave-trim": {"values": [.11, .26, .57, .17, .44, .74, .99, .38, .57, .14, .49, .19, .41]},
        "tier-list": {"tier": "A"}, "select-resize": {"text": "Align"},
        "match-cut": {"text": "proof", "pages": ["Start with the proof. Build the opening around it.",
                                                  "Let the proof carry the conclusion.", "Show the proof before the claim."]},
        "winksend-walkthrough": {"targets": [{"x": .29, "y": .24, "width": .36, "height": .27}]},
    }
    props.update(extras.get(visual, {}))
    return props


def build_showcase(destination, portrait, sample):
    width, height = (540, 960) if portrait else (960, 540)
    with TemporaryDirectory(prefix="content-studio-showcase-") as scratch:
        root = Path(scratch)
        video = root / "fixture.mp4"
        foreground = root / "alpha.webm"
        ffmpeg(["-v", "error", "-f", "lavfi", "-i",
                f"gradients=s={width}x{height}:r=30:d=2.4:c0=0x101925:c1=0x394f68:c2=0x1e263a:n=3:speed=0.12",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)])
        # Create a transparent silhouette for alpha checks without using any real footage.
        mask = ("255*min(1,lte(pow((X/W-0.5)/0.085,2)+pow((Y/H-0.57)/0.115,2),1)"
                "+lte(pow((X/W-0.5)/0.145,2)+pow((Y/H-0.88)/0.24,2),1))")
        matte = root / "alpha.png"
        ffmpeg(["-v", "error", "-f", "lavfi", "-i", f"color=0x273950:s={width}x{height},format=gbrap",
                "-vf", f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{mask}'", "-frames:v", "1", "-update", "1", str(matte)])
        ffmpeg(["-v", "error", "-loop", "1", "-framerate", "30", "-i", str(matte), "-t", "2.4",
                "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "34", str(foreground)])
        detail_files = []
        for index, color in enumerate(("719ac0", "b58ba2", "9fb27d", "8a99c4", "c19e71", "78a4a2", "b695cb", "bc8c77")):
            card = root / f"card-{index}.png"
            boxes = ["drawbox=x=iw*.09:y=ih*.09:w=iw*.82:h=ih*.82:color=0x222d41:t=fill",
                     f"drawbox=x=iw*.15:y=ih*.16:w=iw*.39:h=ih*.1:color=0x{color}:t=fill"]
            boxes += [f"drawbox=x=iw*{.17 + bar * .14}:y=ih*{.72 - size}:w=iw*.085:h=ih*{size}:color=0x{color}:t=fill"
                      for bar, size in enumerate((.13, .19 + index * .021, .27, .36 - index * .02, .42))]
            ffmpeg(["-v", "error", "-f", "lavfi", "-i", f"color=0x141d2b:s={width}x{height}",
                    "-vf", ",".join(boxes), "-frames:v", "1", "-update", "1", str(card)])
            detail_files.append(card)
        speech = {"segments": [{"start": .2, "end": 1.88, "text": "Make the proof clear.", "words": [
            {"word": word, "start": .2 + index * .42, "end": .64 + index * .41 - .03}
            for index, word in enumerate(("Make", "the", "proof", "clear."))]}]}
        write_json(root / "alignment.json", import_alignment(video, speech, "Showcase timing fixture"))
        plan = {"version": 1, "canvas": {"width": width, "height": height, "fps": 30},
                "sources": [{"id": "fixture", "path": video.name, "alignment": "alignment.json"}], "assets": [
                    {"id": "picture", "kind": "video", "path": video.name},
                    *({"id": f"detail{index}", "kind": "image", "path": card.name} for index, card in enumerate(detail_files)),
                    {"id": "alpha", "kind": "video", "path": foreground.name}],
                "keep": [], "effects": [], "captions": [], "scenes": []}
        picks = {"presenter-title/drop", "card-orbit/slowdown", "marker/circle", "glass-chart/default",
                 "screen-walkthrough/default", "ranking-board/default", "grade-reveal/default"}

        def tile(key, title, role="proof"):
            plan["keep"].append({"id": key, "source": "fixture", "start": 0, "end": 2.3,
                                 "reason": "Showcase fixture"})
            anchor = {"source": "fixture", "keep": key, "start": 0, "end": 2.3}
            plan["scenes"].append({"id": key, "anchor": anchor, "role": role, "purpose": "Component identification",
                                   "titleStyle": "showcase", "title": title, "titleY": .12 if portrait else .08})
            return anchor

        for family, group in CATALOG.items():
            for variant, recipe in group["variants"].items():
                if sample and f"{family}/{variant}" not in picks:
                    continue
                key = f'{family}--{variant}'
                paths = {slot: {"foreground": "alpha", "shot": "picture", "screen": "picture"}.get(slot, "detail0")
                         for slot in recipe.get("assets", [])}
                count = 8 if recipe["visual"] == "place-in-grid" else recipe.get("cards", 0)
                paths.update({f"card{index}": f"detail{index}" for index in range(count)})
                props = sample_props(recipe)
                if recipe["visual"] == "winksend-walkthrough":
                    props["aspect"] = width / height
                events = {"targets": [{"source": "fixture", "start": .75}]} if "targets" in props else {}
                plan["effects"].append({"id": key, "effect": family, "variant": variant,
                                        "anchor": tile(key, recipe["name"]), "props": props, "assets": paths, "events": events})
        for preset in CAPTION_PRESETS:
            if sample and preset not in ("editorial", "kinetic-type", "glass-style"):
                continue
            anchor = tile(f'look-{preset}', preset.replace('-', ' ').title())
            plan["captions"].append({"id": preset, "preset": preset, "text": "Make the proof clear.", "anchor": {**anchor, "start": .18, "end": 2.05},
                                     "wordIds": [f"p0001-w{index:03}" for index in range(1, 5)]})
        source = root / "edit-plan.json"
        write_json(source, plan)
        write_project(compile_plan(source), destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?")
    parser.add_argument("--landscape", action="store_true")
    parser.add_argument("--sample", action="store_true", help="Build representative compositions for quick QA.")
    args = parser.parse_args()
    result = (args.destination or workspace() / "Showcase" / ("landscape" if args.landscape else "portrait")).resolve()
    build_showcase(result, not args.landscape, args.sample)
    print(result)


if __name__ == "__main__":
    main()
