"""Regression coverage for source anchors, media constraints, and generated cuts."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

EDITING = Path(__file__).resolve().parents[1] / "skills/video-editing"
sys.path.insert(0, str(EDITING / "scripts"))

from edit_alignment import import_alignment
from edit_hyperframes import write_project
from edit_media import assemble, probe
from edit_plan import CATALOG, compile_plan, write_json
from edit_review import native_files


class EditPlanTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.media = self.directory / "source.mp4"
        self.file = self.directory / "edit-plan.json"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=160x284:r=24",
                        "-f", "lavfi", "-i", "sine=frequency=600", "-t", "3", "-c:v", "libx264",
                        "-c:a", "aac", str(self.media)], check=True)
        raw = {"segments": [{"start": .1, "end": .9, "text": "Speak clearly",
                             "words": [{"word": "Speak", "start": .1, "end": .3}, {"word": "clearly"}]}]}
        self.alignment = import_alignment(self.media, raw, "WhisperX fixture")
        write_json(self.directory / "alignment.json", self.alignment)
        self.plan = {"version": 1, "canvas": {"width": 160, "height": 284, "fps": 30},
                     "sources": [{"id": "source", "path": "source.mp4", "alignment": "alignment.json"}],
                     "keep": [{"id": "first", "source": "source", "start": 0, "end": 1, "reason": "Start"},
                              {"id": "last", "source": "source", "start": 2, "end": 3, "reason": "Payoff"}],
                     "captions": [{"id": "spoken", "anchor": self.anchor(.1, .9), "text": "Saaf bolo"}]}

    def anchor(self, start, end, **extra):
        return {"source": "source", "start": start, "end": end, **extra}

    def compile(self):
        write_json(self.file, self.plan)
        return compile_plan(self.file)

    def test_recut_keeps_motion_and_audio_on_the_same_frame(self):
        self.plan["effects"] = [{"id": "accent", "effect": "button-switch",
                                 "anchor": self.anchor(2.1, 2.9),
                                 "props": {"text": "Start", "label": "Ready"},
                                 "events": {"action": {"source": "source", "start": 2.25}}}]
        self.plan["assets"] = [{"id": "sound", "kind": "audio", "path": self.media.name}]
        self.plan["sounds"] = [{"id": "switch", "asset": "sound", "purpose": "Tap",
                                "anchor": self.anchor(2.25, 2.3), "duration": .1}]
        first = self.compile()
        self.plan["keep"][0]["start"] = .05
        second = self.compile()
        self.assertEqual(first["effects"][0]["from"] - second["effects"][0]["from"], 2)
        self.assertEqual(second["sounds"][0]["from"], second["effects"][0]["events"]["action"])
        native_files(second, self.directory)
        native = json.loads((self.directory / "native-timeline.json").read_text())
        self.assertEqual(native["motionOverlays"][0]["events"]["action"], native["sfx"][0]["from"])
        assembled = self.directory / "draft.mp4"
        assemble(second, assembled)
        self.assertEqual(int(probe(assembled, count=True)["video"]["nb_read_frames"]), second["duration"])

    def test_hyperframes_preserves_source_trims_and_editable_tracks(self):
        self.plan["sources"][0]["gainDb"] = -3
        self.plan["captions"][0]["text"] = "Saaf & <seedha> bolo"
        self.plan["effects"] = [{"id": "accent", "effect": "button-switch",
                                 "anchor": self.anchor(2.1, 2.9),
                                 "props": {"text": "Start", "label": "Ready"},
                                 "events": {"action": {"source": "source", "start": 2.25}}}]
        self.plan["assets"] = [{"id": "sound", "kind": "audio", "path": self.media.name}]
        self.plan["sounds"] = [{"id": "switch", "asset": "sound", "purpose": "Tap",
                                "anchor": self.anchor(2.25, 2.3), "duration": .1}]
        compiled = self.compile()
        output = self.directory / "editable"
        write_project(compiled, output)
        html = (output / "index.html").read_text()
        self.assertIn('id="cut-last" class="clip" data-start="1" data-duration="1"', html)
        self.assertIn('data-media-start="2" muted data-link="cut-last"', html)
        self.assertEqual(html.count('data-sync-origin="cut-last"'), 2)
        self.assertIn('id="dialogue-last"', html)
        self.assertIn('id="sound-switch-last"', html)
        self.assertEqual(len(list((output / "assets").glob("*.mp4"))), 1)
        self.assertIn("Saaf &amp; &lt;seedha&gt; bolo", html)
        self.assertIn('data-composition-src="compositions/effect-accent-last.html"', html)
        self.assertIn("m-touch", (output / "compositions/effect-accent-last.html").read_text())
        motion = json.loads((output / "motion-cues.json").read_text())["cues"][0]
        self.assertEqual(motion["pictureClip"], "cut-last")
        self.assertEqual(motion["events"]["action"], compiled["sounds"][0]["from"])
        with self.assertRaises(FileExistsError):
            write_project(compiled, output)
        self.assertEqual((output / "index.html").read_text(), html)

    def test_stock_sound_resolves_portable_and_former_paths_from_the_machine_library(self):
        library = self.directory / "Content Studio Assets"
        asset = library / "sfx" / "click.flac"
        asset.parent.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.media), "-vn",
                        "-t", "0.2", "-c:a", "flac", str(asset)], check=True)
        with patch("asset_library.library_root", return_value=library):
            for path in ("library:sfx/click.flac",
                         "skills/content-studio/references/video-editing/assets/edit-sfx/click.flac",
                         "skills/shubham-content/references/video-editing/assets/edit-sfx/click.flac"):
                with self.subTest(path=path):
                    self.plan["assets"] = [{"id": "click", "kind": "audio", "path": path}]
                    self.assertEqual(self.compile()["assets"]["click"]["path"], str(asset.resolve()))
            self.plan["assets"][0]["path"] = "library:sfx/missing.flac"
            with self.assertRaisesRegex(ValueError, "Missing library asset"):
                self.compile()
            self.plan["assets"][0]["path"] = "library:sfx/../outside.flac"
            with self.assertRaisesRegex(ValueError, "Use a library path"):
                self.compile()

    def test_repeated_and_removed_anchors(self):
        self.plan["keep"].append({**self.plan["keep"][0], "id": "repeat"})
        ambiguous = self.compile()
        self.assertEqual(len(ambiguous["captions"]), 0)
        self.assertIn("repeated", ambiguous["issues"][0]["message"])
        self.plan["captions"][0]["anchor"]["repeat"] = True
        duplicated = self.compile()
        self.assertEqual([cue["from"] for cue in duplicated["captions"]], [3, 63])
        self.plan["captions"][0]["anchor"] = self.anchor(.9, 1.2)
        lost = self.compile()
        self.assertEqual(lost["issues"][0]["id"], "spoken")
        self.assertIn("removed", lost["issues"][0]["message"])

    def test_missing_word_time_preserves_reviewed_phrase(self):
        caption = self.plan["captions"][0]
        caption.update(treatment="keyword", keyword={"text": "Saaf", "word": "p0001-w002"})
        result = self.compile()
        self.assertEqual(self.alignment["phrases"][0]["words"][1]["start"], None)
        self.assertEqual(result["captions"][0]["text"], "Saaf bolo")
        self.assertNotIn("accent", result["captions"][0])
        self.assertIn("reviewed phrase", result["issues"][0]["message"])

    def test_caption_presets_project_words_and_preserve_native_text_after_a_recut(self):
        self.alignment["phrases"][0]["words"][1].update(start=.4, end=.8)
        write_json(self.directory / "alignment.json", self.alignment)
        self.plan["captionPreset"] = "highlight-pop"
        caption = self.plan["captions"][0]
        caption.update(text="Saaf,\nsaaf.", wordIds=["p0001-w001", "p0001-w002"])
        first = self.compile()["captions"][0]
        self.assertEqual(first["preset"], "highlight-pop")
        self.assertEqual(first["wordTimings"], [{"from": 3, "to": 9}, {"from": 12, "to": 24}])

        self.plan["keep"][0]["start"] = .1
        caption["preset"] = "mono-reveal"
        recut = self.compile()
        self.assertFalse(recut["issues"])
        self.assertEqual(recut["captions"][0]["preset"], "mono-reveal")
        self.assertEqual(recut["captions"][0]["wordTimings"], [{"from": 0, "to": 6}, {"from": 9, "to": 21}])
        native_files(recut, self.directory)
        self.assertIn("Saaf,\nsaaf.", (self.directory / "captions.srt").read_text())

    def test_keyword_accent_is_separate_from_all_word_alignment(self):
        self.alignment["phrases"][0]["words"][1].update(start=.4, end=.8)
        write_json(self.directory / "alignment.json", self.alignment)
        caption = self.plan["captions"][0]
        caption.update(text="Saaf,\nbolo.", preset="keyword-spotlight", treatment="keyword",
                       keyword={"text": " bolo ", "word": "p0001-w002"})
        for align_all in (False, True):
            with self.subTest(align_all=align_all):
                if align_all:
                    caption["wordIds"] = ["p0001-w001", "p0001-w002"]
                compiled = self.compile()
                output = self.directory / f"keyword-{align_all}"
                write_project(compiled, output)
                html = (output / "index.html").read_text(encoding="utf-8")
                self.assertEqual(html.count('data-accent-start="'), 1)
                self.assertIn('data-accent-start="0.3" data-accent-end="0.7">bolo.</span>', html)
                self.assertIn("Saaf,", html)
                self.assertEqual('data-word-start="0" data-word-end="0.2">Saaf,</span>' in html, align_all)

    def test_styled_caption_keeps_the_phrase_when_a_word_has_no_time(self):
        caption = self.plan["captions"][0]
        caption.update(preset="soft-pill", wordIds=["p0001-w001", "p0001-w002"])
        result = self.compile()
        self.assertFalse(result["issues"])
        self.assertEqual(result["captions"][0]["text"], "Saaf bolo")
        self.assertEqual(result["captions"][0]["preset"], "soft-pill")
        self.assertNotIn("wordTimings", result["captions"][0])
        caption["preset"] = "unknown"
        with self.assertRaisesRegex(ValueError, "Unknown caption preset"):
            self.compile()

    def test_short_broll_and_missing_asset(self):
        self.plan["assets"] = [{"id": "sample", "kind": "video", "path": self.media.name}]
        self.plan["scenes"] = [{"id": "beat", "role": "proof", "anchor": self.anchor(0, 1), "purpose": "Show it",
                                "broll": [{"asset": "sample", "start": 2.75, "duration": .5, "purpose": "Show result"}]}]
        with self.assertRaisesRegex(ValueError, "Short B-roll"):
            self.compile()
        self.plan["assets"][0]["path"] = "missing.mp4"
        with self.assertRaisesRegex(ValueError, "Missing file"):
            self.compile()

    def test_broll_duplicate_requires_callback_reason(self):
        self.plan["assets"] = [{"id": "sample", "kind": "video", "path": self.media.name}]
        shot = {"asset": "sample", "duration": .5, "purpose": "Show result"}
        self.plan["scenes"] = [
            {"id": "proof", "role": "proof", "anchor": self.anchor(0, 1), "purpose": "Proof", "broll": [shot]},
            {"id": "payoff", "role": "payoff", "anchor": self.anchor(2, 3), "purpose": "Payoff", "broll": [dict(shot)]},
        ]
        self.assertIn("Repeated B-roll", self.compile()["issues"][0]["message"])
        self.plan["scenes"][1]["broll"][0]["callback"] = "Return to the result."
        result = self.compile()
        self.assertFalse(result["issues"])
        self.assertEqual(result["footage"][0]["sha256"], result["footage"][1]["sha256"])

    def test_match_cut_requires_an_alpha_presenter(self):
        self.plan["assets"] = [{"id": "opaque", "kind": "video", "path": self.media.name}]
        self.plan["effects"] = [{"id": "match", "effect": "match-cut", "renderer": "hyperframes",
                                 "anchor": self.anchor(0, 1),
                                 "props": {"pages": ["First passage.", "Second passage."], "text": "Edit"}}]
        with self.assertRaisesRegex(ValueError, "needs foreground"):
            self.compile()
        self.plan["effects"][0]["assets"] = {"foreground": "opaque"}
        with self.assertRaisesRegex(ValueError, "alpha channel"):
            self.compile()

    def test_switches_follow_ordered_source_events(self):
        effect = {"id": "toggle", "effect": "apple-toggles", "renderer": "hyperframes",
                  "anchor": self.anchor(0, 1), "props": {"items": ["Cut", "Review"]},
                  "events": {"switches": [{"source": "source", "start": .2},
                                         {"source": "source", "start": .6}]}}
        self.plan["effects"] = [effect]
        self.assertEqual(self.compile()["effects"][0]["events"]["switches"], [6, 18])
        effect["events"]["switches"].reverse()
        with self.assertRaisesRegex(ValueError, "one increasing switch cue"):
            self.compile()

    def test_glass_requires_the_live_base_and_checked_numbers(self):
        effect = {"id": "graph", "effect": "liquid-glass-graph", "renderer": "hyperframes",
                  "anchor": self.anchor(0, 1), "props": {"text": "Retention", "values": [15, 59]}}
        self.plan["effects"] = [effect]
        self.assertTrue(self.compile()["effects"][0]["needsLiveBase"])
        effect["props"]["values"].append(-3)
        with self.assertRaisesRegex(ValueError, "Graph|graph"):
            self.compile()

    def test_effect_family_defaults_and_variant_selection(self):
        self.plan["effects"] = [{"id": "clock", "effect": "flip-clock", "anchor": self.anchor(0, 1)}]
        default = self.compile()["effects"][0]
        self.assertEqual(default["visual"], "countdown-flip")
        self.assertFalse(default["needsLiveBase"])
        self.assertEqual(default["variant"], next(iter(CATALOG["flip-clock"]["variants"])))
        self.plan["effects"][0]["variant"] = "digit"
        single = self.compile()["effects"][0]
        self.assertEqual(single["props"]["style"], "digit")
        self.plan["effects"][0]["variant"] = "missing"
        with self.assertRaisesRegex(ValueError, "Unknown variant"):
            self.compile()

    def test_archived_native_plans_prompt_for_current_effect_inputs(self):
        self.plan["effects"] = [{"id": "old-effect", "effect": "tap", "renderer": "native",
                                 "anchor": self.anchor(0, 1)}]
        with self.assertRaisesRegex(ValueError, "Archived native plans need fresh effect inputs"):
            self.compile()


if __name__ == "__main__":
    unittest.main()
