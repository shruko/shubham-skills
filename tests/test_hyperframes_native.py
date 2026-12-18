"""Opt-in verification with the installed, pinned HyperFrames CLI and browser."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/video-editing"
sys.path.insert(0, str(SKILL / "scripts"))

from edit_hyperframes import write_project
from edit_media import ffmpeg, probe
from edit_plan import compile_plan, write_json
from edit_reconcile import reconcile


@unittest.skipUnless(os.getenv("RUN_HYPERFRAMES_NATIVE") == "1", "Requires prepared HyperFrames and Chromium.")
class NativeProjectTest(unittest.TestCase):
    def test_edit_reopen_seek_and_export(self):
        with TemporaryDirectory(prefix="hyperframes-acceptance-") as folder:
            root = Path(folder)
            project = root / "hyperframes"
            source = root / "camera.mp4"
            path = root / "edit-plan.json"
            ffmpeg(["-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x568:r=30",
                    "-f", "lavfi", "-i", "sine=frequency=600:sample_rate=48000", "-t", "3",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(source)])
            anchor = {"source": "camera", "start": 1.65, "end": 2.25}
            plan = {"version": 1, "canvas": {"width": 320, "height": 568, "fps": 30},
                    "sources": [{"id": "camera", "path": source.name, "gainDb": -3}],
                    "keep": [{"id": "original", "source": "camera", "start": 1, "end": 2.8, "reason": "Test trim"}],
                    "captions": [{"id": "line", "anchor": anchor, "text": "Make it clear.", "preset": "cinematic-reveal"}],
                    "effects": [{"id": "mark", "effect": "marker", "variant": "circle", "anchor": anchor}]}
            write_json(path, plan)
            write_project(compile_plan(path), project)

            def cli(*args):
                result = subprocess.run([sys.executable, str(SKILL / "scripts/studio_setup.py"), "cli", "--", *args],
                                        cwd=project, text=True, capture_output=True, timeout=150)
                self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                return result.stdout

            def readback():
                return json.loads(cli("timeline", "--json"))

            cli("catch-up", "--json")
            cli("timeline", "split", "#cut-original", "0.5", "--json")
            cli("timeline", "split", "#dialogue-original", "0.5", "--json")
            result = reconcile(project, plan, readback())
            self.assertEqual([round(row["start"], 3) for row in result["sourceCuts"]], [1, 1.5])
            self.assertEqual(result["captions"][0]["text"], "Make it clear.")
            self.assertAlmostEqual(result["captions"][0]["anchor"]["start"], 1.666666667, places=6)
            saved = project / "index.html"
            saved.write_text(saved.read_text(encoding="utf-8").replace("Make it clear.", "Show the proof."), encoding="utf-8")
            modified = reconcile(project, plan, readback())
            self.assertEqual(modified["captions"][0]["text"], "Show the proof.")
            self.assertTrue(modified["captions"][0]["alignmentReview"])
            self.assertIn("Show the proof.", saved.read_text(encoding="utf-8"))
            cli("timeline", "set", "#dialogue-original", "--volume", "0.25", "--json")
            audio = [row for track in readback()["timeline"]["tracks"] for row in track["rows"] if row["kind"] == "audio"]
            self.assertEqual(len(audio), 2)
            self.assertAlmostEqual(audio[0]["volume"], .25)
            self.assertEqual([round(row["mediaStart"], 3) for row in audio], [1, 1.5])
            for label, times in (("forward", "0.7,1.1"), ("reverse", "1.1,0.7")):
                cli("snapshot", "--at", times, "--no-end", "--keep", "--output", str(root / label))
            for at in ("0.7", "1.1"):
                self.assertEqual((root / "forward" / f"at-{at}s.png").read_bytes(),
                                 (root / "reverse" / f"at-{at}s.png").read_bytes())
            export = root / "sample.mp4"
            cli("render", "--quality", "draft", "--workers", "1", "-o", str(export))
            result = probe(export, count=True)
            self.assertEqual(int(result["video"]["nb_read_frames"]), 54)
            self.assertAlmostEqual(float(result["audio"]["duration"]), 1.8, places=1)


if __name__ == "__main__":
    unittest.main()
