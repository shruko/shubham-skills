"""Generate native, clip-local HyperFrames compositions for the effect catalog."""

from html import escape
import json
import re
from pathlib import Path


STYLE = Path(__file__).resolve().parents[1] / "hyperframes/motion.css"


def markup_json(value):
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c")


class Scene:
    def __init__(self, cue, plan, name, paths, seconds):
        self.cue = cue
        self.props = cue["props"]
        self.plan = plan
        self.name = name
        self.paths = paths
        self.seconds = seconds
        self.duration = (cue["to"] - cue["from"]) / plan["canvas"]["fps"]
        self.nodes = []
        self.tweens = []
        self.scripts = []
        self.media_count = 0

    def time(self, event, default=0):
        frame = self.cue["events"].get(event)
        if frame is None or isinstance(frame, list):
            return default
        return (frame - self.cue["from"]) / self.plan["canvas"]["fps"]

    def tween(self, selector, start, begin, end, duration=.45, ease="power3.out"):
        duration = max(.001, min(duration, self.duration - start))
        self.tweens.append([selector, start, begin, {**end, "duration": duration, "ease": ease,
                                                       "immediateRender": start == 0}])

    def reveal(self, selector, start=0, distance=30):
        self.tween(selector, start, {"opacity": 0, "y": distance}, {"opacity": 1, "y": 0})

    def text(self, css="m-title", content=None, tag="div"):
        text = self.props.get("text", "") if content is None else content
        return f'<{tag} class="{css}">{escape(str(text))}</{tag}>'

    def panel(self, css, content):
        self.nodes.append(f'<div class="{css}">{content}</div>')

    def media(self, slot, css="", extra=""):
        self.media_count += 1
        identity = f'{self.name}-media-{self.media_count}'
        url = escape(self.paths[slot], quote=True)
        source = self.plan["assets"][self.cue["assets"][slot]]
        attrs = (f'id="{identity}" class="clip m-media {css}" src="{url}" data-start="0" '
                 f'data-duration="{self.duration:.9f}" data-track-index="{self.media_count}" {extra}')
        if source["kind"] == "image":
            return f'<img {attrs} alt="">'
        offset = self.props.get("assetStarts", {}).get(slot, 0)
        return f'<video {attrs} data-media-start="{offset:.9f}" muted playsinline></video>'

    def list(self, css, items, events="switches"):
        times = self.cue["events"].get(events, [])
        fps = self.plan["canvas"]["fps"]
        content = []
        for index, item in enumerate(items):
            at = (times[index] - self.cue["from"]) / fps if index < len(times) else index * min(.12, self.duration / 12)
            content.append(f'<div class="m-row m-row-{index}"><span>{index + 1:02}</span>{escape(item)}<i></i></div>')
            self.reveal(f'.m-row-{index}', min(at, self.duration * .92), 10)
        self.panel(css, "".join(content))

    def document(self):
        width, height = (self.plan["canvas"][key] for key in ("width", "height"))
        cue = self.cue
        accent = self.props.get("accent", "#dafe80")
        if not isinstance(accent, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
            accent = "#dafe80"
        clock = markup_json(self.tweens)
        nodes = "\n".join(self.nodes)
        script = "\n".join(self.scripts)
        return f'''<template>
<div id="{self.name}" class="m-scene m-effect-{cue['visual']} m-variant-{cue['variant']} m-style-{self.props.get('style', 'default')}"
     data-composition-id="{self.name}" data-width="{width}" data-height="{height}"
     style="--m-accent:{accent};--m-unit:{min(width, height) / 100:g}px;--m-x:{self.props.get('x', .5) * 100:g}%;--m-y:{self.props.get('y', .5) * 100:g}%">
{nodes}
</div>
<script>
(() => {{
  const root = document.getElementById({markup_json(self.name)});
  if (!root) return;
  const tl = gsap.timeline({{ paused: true }});
  const select = (selector) => root.querySelectorAll(selector);
  const initialized = new Set();
  for (const [selector, time, before, after] of {clock}) {{
    const elements = select(selector);
    if (!elements.length) continue;
    if (!initialized.has(selector) && time > 0) {{
      const first = {{...before}};
      // A flash or cursor should stay hidden until its action.
      if (selector === '.m-touch') first.opacity = 0;
      tl.set(elements, first, 0);
    }}
    initialized.add(selector);
    tl.fromTo(elements, before, after, time);
  }}
  {script}
  window.__timelines[{markup_json(self.name)}] = tl;
}})();
</script>
</template>
'''


def cards(s):
    kind = s.cue["visual"]
    slots = sorted(slot for slot in s.paths if slot.startswith("card"))
    for index, slot in enumerate(slots):
        phase = (index / len(slots)) * 6.2831853
        css = f"m-card m-card-{index}"
        rank = s.text("m-card-rank", f"{index + 1:02}") if s.cue["variant"] in ("numbered", "deal") else ""
        s.panel(css, s.media(slot) + rank)
        bias = index - (len(slots) - 1) / 2
        enter = min(index * .09, s.duration * .35) if kind in ("fan-build", "phone-fan") else 0
        if kind in ("orbit", "carousel-spin"):
            # CSS transform values are computed from timeline time, including backward seeks.
            ease = "power3.out" if kind == "carousel-spin" else "none"
            s.scripts.append(f'''{{
    const card = select('.m-card-{index}')[0];
    const turn = {{angle: {phase}}};
    const draw = () => {{
      const depth = Math.sin(turn.angle);
      card.style.transform = `translate(${{Math.cos(turn.angle) * 148}}%, ${{depth * 42}}%) scale(${{.8 + depth * .19}})`;
      card.style.zIndex = Math.round(20 + depth * 12);
    }};
    draw();
    tl.to(turn, {{angle: {phase + 6.2831853}, duration: {s.duration}, ease: '{ease}', onUpdate: draw}}, 0);
  }}''')
        elif s.props.get("style") == "stack":
            s.tween(f'.m-card-{index}', enter, {"opacity": 0, "scale": .75, "yPercent": 28},
                    {"opacity": 1, "scale": 1 - .09 * abs(bias), "xPercent": bias * 35, "yPercent": bias * 22, "rotation": bias * 5})
        else:
            s.tween(f'.m-card-{index}', enter, {"opacity": 0, "scale": .7, "yPercent": 35},
                    {"opacity": 1, "scale": 1 - .07 * abs(bias), "xPercent": bias * 59,
                     "yPercent": abs(bias) * 14, "rotation": bias * 13})
    if "foreground" in s.paths:
        s.nodes.append(s.media("foreground", "m-full m-person"))


def framing(s):
    kind = s.cue["visual"]
    if s.props.get("style") == "phone":
        s.panel("m-phone", s.media("screen"))
        s.reveal(".m-phone")
        return
    if "shot" in s.paths:
        s.nodes.append(s.media("shot", "m-full m-cover"))
    if kind == "lineup" and "foreground" in s.paths:
        items = s.props["items"]
        for index, item in enumerate(items):
            x = 10 + 80 * index / (len(items) - 1)
            y = 19 + ((x - 50) / 40) ** 2 * 27
            s.nodes.append(f'<span class="m-arc m-arc-{index}" style="left:{x:g}%;top:{y:g}%">{escape(item)}</span>')
            s.reveal(f".m-arc-{index}", s.duration * .37 * index / len(items), 12)
        s.nodes.append(s.media("foreground", "m-full m-person"))
        return
    track = s.props.get("faceTrack", [])
    s.panel("m-brackets", "<i></i>" * 4)
    if track:
        s.scripts.append(f'''{{
    const box = select('.m-brackets')[0];
    const samples = {markup_json(track)};
    const position = (point) => ({{left: `${{point.x * 100}}%`, top: `${{point.y * 100}}%`,
      width: `${{point.width * 100}}%`, height: `${{point.height * 100}}%`}});
    tl.set(box, position(samples[0]), 0);
    samples.slice(1).forEach((point, index) => tl.to(box, {{...position(point),
      duration: point.at - samples[index].at, ease: 'none'}}, samples[index].at));
  }}''')
    s.tween(".m-brackets", 0, {"opacity": 0, "scale": 1.18}, {"opacity": 1, "scale": 1}, .35)


def presenter(s):
    kind = s.cue["visual"]
    s.panel("m-backdrop", "")
    if kind != "spotlight":
        s.nodes.append(s.text("m-behind m-title"))
        before = {"scale": .72, "opacity": 0} if kind == "pop-word" else {"yPercent": -28, "opacity": 0}
        s.tween(".m-behind", 0, before, {"scale": 1, "yPercent": 0, "opacity": 1}, .55,
                "back.out(1.5)" if kind == "pop-word" else "power3.out")
    else:
        s.tween(".m-backdrop", 0, {"opacity": .25, "scale": 1.35}, {"opacity": 1, "scale": 1}, .65)
    s.nodes.append(s.media("foreground", "m-full m-person"))


def treatments(s):
    kind = s.cue["visual"]
    if kind == "swipe":
        s.nodes.append(s.media("shot", "m-full m-cover m-graded"))
        s.tween(".m-graded", 0, {"clipPath": "polygon(0 0,0 0,-24% 100%,0 100%)"},
                {"clipPath": "polygon(0 0,124% 0,100% 100%,0 100%)"}, s.duration * .77, "power2.inOut")
        return
    if kind == "reel-frame":
        s.panel("m-video-card", s.media("shot") + (s.text("m-kicker", s.props.get("label", "")) if s.props.get("label") else ""))
        s.reveal(".m-video-card")
        return
    cls = "m-full m-cover m-graded" if kind == "moody" else "m-full m-cover m-push"
    s.nodes.append(s.media("shot", cls))
    zoom = 1 + s.props.get("zoom", .13 if kind == "lean-in" else .07)
    if kind == "moody":
        s.tween(".m-graded", 0, {"opacity": 0}, {"opacity": 1}, .25)
    else:
        s.tween(".m-push", 0, {"scale": 1}, {"scale": zoom}, .28 if kind == "lean-in" else s.duration,
                "power4.out" if kind == "lean-in" else "sine.inOut")


def layouts(s):
    kind = s.cue["visual"]
    s.nodes.append(s.media("shot", "m-full m-cover" if kind == "card-drop" else "m-full m-cover m-split-shot"))
    if kind == "split-headline":
        s.list("m-split m-paper", s.props["items"])
    elif kind == "broll-split":
        s.panel("m-split", s.media("panel"))
        s.reveal(".m-split")
    else:
        s.panel("m-floating", s.media("panel"))
        s.tween(".m-floating", 0, {"yPercent": -80, "rotation": -9, "opacity": 0},
                {"yPercent": 0, "rotation": -3, "opacity": 1}, .58, "back.out(1.2)")


def lists(s):
    kind = s.cue["visual"]
    classes = {"todo": "m-list m-paper", "check-pills": "m-list m-pills", "checklist": "m-list m-glass",
               "apple-toggles": "m-list m-settings", "glass-widgets": "m-list m-widgets",
               "messages": "m-list m-messages", "the-bill": "m-list m-receipt"}
    if kind == "uninstall":
        if s.props.get("style") == "app-cards":
            s.list("m-list m-app-cards", s.props["items"])
        else:
            s.panel("m-panel m-dialog", s.text("m-label") + '<div class="m-progress"><i></i></div>')
            s.tween(".m-progress i", s.time("action", .08), {"scaleX": 0}, {"scaleX": 1}, s.duration * .75)
        return
    if s.props.get("text"):
        s.nodes.append(s.text("m-list-title"))
        s.reveal(".m-list-title")
    s.list(classes[kind], s.props["items"])
    if kind in ("apple-toggles", "check-pills", "checklist"):
        times = s.cue["events"].get("switches", [])
        for index in range(len(s.props["items"])):
            at = ((times[index] - s.cue["from"]) / s.plan["canvas"]["fps"] if index < len(times)
                  else s.duration * (.24 + index * .4 / len(s.props["items"])))
            s.tween(f'.m-row-{index} i', at, {"scale": .6, "opacity": .35}, {"scale": 1, "opacity": 1}, .2)
    if kind == "the-bill":
        s.tween(".m-receipt", 0, {"clipPath": "inset(0 0 100% 0)"}, {"clipPath": "inset(0 0 0 0)"}, .68)


def charts(s):
    kind = s.cue["visual"]
    values = s.props["values"]
    maximum = max(max(values), 1)
    is_wave = kind == "wave-trim"
    label = s.text("m-label")
    if kind == "over-the-shoulder-zoom":
        s.nodes.append(s.media("shot", "m-full m-cover m-push"))
        s.tween(".m-push", 0, {"scale": 1}, {"scale": 1 + s.props.get("zoom", .12)}, s.duration, "sine.out")
        label += s.text("m-kicker", " / ".join(s.props["items"]))
    if kind == "liquid-glass-graph":
        label += '<output class="m-total"></output>'
        s.scripts.append(f'''{{
    const value = {{n: {s.props.get('countFrom', 0)}}};
    const output = select('.m-total')[0];
    const draw = () => {{ output.textContent = Math.round(value.n).toLocaleString('en-US') + {markup_json(s.props.get('suffix', ''))}; }};
    draw();
    tl.to(value, {{n: {values[-1]}, duration: {s.duration * .67}, ease: 'power2.out', onUpdate: draw}}, 0);
  }}''')
    bars = []
    for index, value in enumerate(values):
        size = max(3, value / maximum * 100)
        measure = "" if is_wave else f'<small>{escape(f"{value:g}")}</small>'
        bars.append(f'<div class="m-bar m-bar-{index}" style="height:{size:.2f}%">{measure}</div>')
        s.tween(f'.m-bar-{index}', min(index * .04, s.duration * .24), {"scaleY": .03}, {"scaleY": 1}, .48)
    s.panel("m-chart m-glass" if not is_wave else "m-chart m-wave", label + f'<div class="m-bars">{"".join(bars)}</div>')
    if is_wave:
        s.panel("m-playhead", "")
        s.tween(".m-playhead", 0, {"left": "17%"}, {"left": "83%"}, s.duration, "none")


def type_marks(s):
    kind = s.cue["visual"]
    if kind == "scribble":
        path = "M7 33 Q110 7 235 22" if s.props.get("style") == "underline" else "M228 31 C207 4 51 2 17 25 S8 70 103 72 S242 60 228 31 L215 20"
        s.panel("m-mark", f'<svg viewBox="0 0 245 80" aria-hidden="true"><path pathLength="1" d="{path}"/></svg>')
        s.tween(".m-mark path", s.time("action"), {"strokeDashoffset": 1}, {"strokeDashoffset": 0})
        return
    if kind == "headline-box":
        s.panel("m-headline-box", "".join(s.text("m-title", line) for line in s.props["items"]))
        s.tween(".m-headline-box", 0, {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0 0 0)"})
        return
    if kind == "led-sign":
        s.panel("m-led", s.text("m-title"))
        s.nodes.append(s.media("foreground", "m-full m-person"))
        for at, opacity in ((0, .18), (.075, .85), (.14, .35), (.23, 1)):
            if at < s.duration:
                s.scripts.append(f'tl.set(select(".m-led"), {{opacity: {opacity}}}, {at});')
        return
    if kind == "select-resize":
        s.panel("m-resize", s.text("m-title") + '<i></i>' * 4)
        s.tween(".m-resize", s.time("action"), {"scale": .62}, {"scale": 1}, .42, "back.out(1.7)")
        return
    s.panel("m-located", s.text("m-title"))
    if kind == "huge-strike":
        s.tween(".m-located", 0, {"scale": 1.14, "opacity": 0}, {"scale": 1, "opacity": 1}, .22)
        s.panel("m-strike-line", "")
        s.tween(".m-strike-line", s.time("action", s.duration * .25), {"scaleX": 0}, {"scaleX": 1}, .3)
    elif kind in ("tape-label", "crayon-write"):
        s.tween(".m-title", s.time("action"), {"clipPath": "inset(0 100% 0 0)"}, {"clipPath": "inset(0 0 0 0)"}, .6)
    elif kind == "reject-stamp":
        s.tween(".m-title", s.time("action"), {"scale": 1.7, "opacity": 0, "rotation": -18},
                {"scale": 1, "opacity": 1, "rotation": -10}, .34, "back.out(1.4)")
    else:
        s.reveal(".m-title", s.time("action"), 50)


def prop_graphics(s):
    kind = s.cue["visual"]
    if kind == "comment-box":
        s.panel("m-panel m-comment", '<div class="m-avatar"></div>' + s.text("m-label") + s.text("m-kicker", s.props.get("label", "")))
        s.reveal(".m-comment")
    elif kind == "tap":
        s.panel("m-panel m-button", s.text("m-label") + s.text("m-kicker", s.props["label"]) + '<i class="m-touch"></i>')
        at = s.time("action", s.duration * .24)
        s.tween(".m-button", at, {"scale": .94}, {"scale": 1}, .3, "back.out(2)")
        s.tween(".m-touch", at, {"scale": .15, "opacity": 1}, {"scale": 2.4, "opacity": 0}, .5)
    elif kind == "pause-point":
        s.nodes.append(s.media("still", "m-full m-cover"))
        s.panel("m-freeze", s.text("m-label", s.props.get("text", "Ⅱ")))
        s.tween(".m-freeze", 0, {"opacity": 0, "scale": .82}, {"opacity": 1, "scale": 1})
    elif kind == "shortcut-rain":
        keys = s.props.get("keys", ["⌘", "⇧", "K", "J", "L"])
        for index, key in enumerate(keys):
            x = 12 + index * 76 / max(1, len(keys) - 1)
            s.nodes.append(f'<kbd class="m-key m-key-{index}" style="left:{x:.2f}%;top:{39 + index % 3 * 11}%">{escape(key)}</kbd>')
            s.tween(f'.m-key-{index}', index * s.duration * .33 / len(keys),
                    {"y": -140, "opacity": 0, "rotation": -28}, {"y": 0, "opacity": 1, "rotation": -9 + index % 4 * 6}, .52, "back.out(1.3)")
    elif kind == "countdown-flip":
        minutes, seconds = map(int, s.props.get("clock", "00:03").split(":"))
        clock = minutes * 60 + seconds
        digit = s.props.get("style") == "digit"
        count = 1 if digit else 4
        s.panel("m-clock", '<span class="m-clock-cell"></span>' * count)
        s.scripts.append(f'''{{
    const face = select('.m-clock-cell');
    const state = {{ elapsed: 0 }};
    const draw = () => {{
      const left = Math.max(0, {clock} - Math.floor(state.elapsed));
      const label = {str(digit).lower()} ? String(left % 10) : String(Math.floor(left / 60)).padStart(2, '0') + String(left % 60).padStart(2, '0');
      const fraction = state.elapsed % 1;
      face.forEach((cell, index) => {{
        cell.textContent = label[index];
        cell.style.transform = `rotateX(${{fraction < .22 ? -64 * Math.sin(fraction / .22 * Math.PI) : 0}}deg)`;
      }});
    }};
    draw();
    tl.to(state, {{elapsed: {s.duration}, duration: {s.duration}, ease: 'none', onUpdate: draw}}, 0);
  }}''')
    else:
        s.nodes.append(s.media("shot", "m-full m-cover m-tunnel"))
        s.nodes.append(s.media("foreground", "m-full m-person"))
        s.tween(".m-tunnel", 0, {"scale": 1.18, "rotation": -7, "filter": "blur(6px)"},
                {"scale": 1.55, "rotation": 10, "filter": "blur(0px)"}, s.duration, "power2.inOut")


def proof(s):
    kind = s.cue["visual"]
    if kind == "tier-list":
        rows = []
        for tier in s.props.get("tiers", ["S", "A", "B", "C", "D", "F"]):
            target = s.media("logo", "m-tier-logo") if tier == s.props["tier"] else ""
            rows.append(f'<div class="m-tier"><strong>{escape(tier)}</strong>{target}</div>')
        s.panel("m-ranking", "".join(rows))
        s.tween(".m-tier-logo", s.time("action", s.duration * .24), {"x": 85, "opacity": 0, "scale": .59},
                {"x": 0, "opacity": 1, "scale": 1}, .48, "back.out(1.35)")
        return
    if kind == "place-in-grid":
        slots = iter(sorted(slot for slot in s.paths if slot.startswith("card")))
        figures = s.props.get("items", [""] * 9)
        cells = []
        for index, figure in enumerate(figures):
            slot = "shot" if index == 4 else next(slots)
            cells.append(f'<div class="m-grid-cell m-grid-{index}">{s.media(slot)}{s.text("m-kicker", figure) if figure else ""}</div>')
            s.reveal(f".m-grid-{index}", min(index * .06, s.duration / 3), 24)
        s.panel("m-grid", "".join(cells))
        return
    if kind == "profile-wall":
        s.panel("m-proof-board", s.media("board"))
        s.reveal(".m-proof-board")
    else:
        s.list("m-list m-paper m-proof-wall", s.props["items"])
    s.nodes.append(s.media("foreground", "m-full m-person"))
    s.panel("m-proof-stat", s.text("m-title", s.props["label"]) + s.text("m-kicker"))
    s.reveal(".m-proof-stat", s.duration * .16)


def paper_effects(s):
    kind = s.cue["visual"]
    if kind == "dot-reveal":
        s.panel("m-dot-print", s.media("print"))
        s.tween(".m-dot-print", 0, {"clipPath": "circle(2% at 50% 50%)", "scale": 1.2},
                {"clipPath": "circle(75% at 50% 50%)", "scale": 1}, .7)
    elif kind == "halftone-paper":
        s.panel("m-backdrop", "")
        s.list("m-list m-paper", s.props["items"])
        s.nodes.append(s.media("foreground", "m-full m-person m-halftone"))
        s.reveal(".m-halftone")
    elif kind == "match-cut":
        pages = s.props["pages"]
        keyword = s.props["text"]
        for index, page in enumerate(pages):
            safe = escape(page).replace(escape(keyword), f'<mark>{escape(keyword)}</mark>', 1)
            s.panel(f"m-page m-page-{index}", safe)
            begin = index * s.duration / len(pages)
            end = (index + 1) * s.duration / len(pages)
            s.scripts.append(f'tl.set(select(".m-page-{index}"), {{opacity:1}}, {begin});')
            if index < len(pages) - 1:
                s.scripts.append(f'tl.set(select(".m-page-{index}"), {{opacity:0}}, {end});')
        s.nodes.append(s.media("foreground", "m-full m-person"))
    else:
        s.nodes.append(s.media("foreground", "m-full m-person"))
        bars = '<div class="m-track"><i></i><i></i><i></i></div>' * 3
        s.panel("m-edit-tracks", s.text("m-label") + bars + '<i class="m-edit-playhead"></i>')
        s.reveal(".m-edit-tracks")
        s.tween(".m-edit-playhead", 0, {"left": "5%"}, {"left": "94%"}, s.duration, "none")


def demonstrations(s):
    if s.cue["visual"] == "logo-link":
        s.panel("m-logo-left", s.media("left"))
        s.panel("m-logo-right", s.media("right"))
        s.panel("m-logo-wire", '<svg viewBox="0 0 260 80"><path pathLength="1" d="M0 40 C78 40 71 9 130 9 S181 40 260 40"/></svg>')
        s.nodes.append(s.media("foreground", "m-full m-person"))
        s.reveal(".m-logo-left")
        s.reveal(".m-logo-right", min(.12, s.duration * .2))
        s.tween(".m-logo-wire path", s.time("action", s.duration * .3), {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, .6)
        return
    boxes = s.props.get("targets", [])
    content = s.media("screen")
    for index, box in enumerate(boxes):
        x, y, width, height = (box[key] * 100 for key in ("x", "y", "width", "height"))
        content += (f'<div class="m-target m-target-{index}" style="left:{x:g}%;top:{y:g}%;width:{width:g}%;height:{height:g}%"></div>')
        at = (s.cue["events"]["targets"][index] - s.cue["from"]) / s.plan["canvas"]["fps"]
        s.tween(f".m-target-{index}", at, {"opacity": 0, "scale": 1.16}, {"opacity": 1, "scale": 1}, .19)
        stop = min(s.duration, at + .66)
        s.tween(f".m-target-{index}", max(at + .08, stop - .13), {"opacity": 1}, {"opacity": 0}, .13)
    aspect = s.props.get("aspect", .5625)
    canvas = s.plan["canvas"]
    width = min(s.props.get("width", .78), .82 * canvas["height"] * aspect / canvas["width"]) * 100
    s.nodes.append(f'<div class="m-screen" style="--screen-aspect:{aspect:g};--screen-width:{width:g}%">{content}</div>')
    s.reveal(".m-screen", distance=18)


RENDERERS = {
    **dict.fromkeys(("noise", "fan-build", "phone-fan", "orbit", "carousel-spin"), cards),
    **dict.fromkeys(("lineup", "locked-on"), framing),
    **dict.fromkeys(("backdrop-word", "pop-word", "spotlight", "red-collage", "pastel-word"), presenter),
    **dict.fromkeys(("lean-in", "slow-push", "moody", "swipe", "reel-frame"), treatments),
    **dict.fromkeys(("split-headline", "broll-split", "card-drop"), layouts),
    **dict.fromkeys(("todo", "check-pills", "checklist", "apple-toggles", "glass-widgets", "messages", "the-bill", "uninstall"), lists),
    **dict.fromkeys(("liquid-glass-graph", "wave-trim", "over-the-shoulder-zoom"), charts),
    **dict.fromkeys(("scribble", "headline-box", "led-sign", "select-resize", "huge-strike", "tape-label",
                     "crayon-write", "reject-stamp", "cover-star"), type_marks),
    **dict.fromkeys(("comment-box", "tap", "pause-point", "shortcut-rain", "countdown-flip", "rabbit-hole"), prop_graphics),
    **dict.fromkeys(("tier-list", "place-in-grid", "profile-wall", "headline-wall"), proof),
    **dict.fromkeys(("dot-reveal", "halftone-paper", "match-cut", "timeline"), paper_effects),
    **dict.fromkeys(("logo-link", "winksend-walkthrough"), demonstrations),
}


def write_effect(cue, plan, filename, name, media, seconds):
    scene = Scene(cue, plan, name, media, seconds)
    RENDERERS[cue["visual"]](scene)
    filename.write_text(scene.document(), encoding="utf-8")
