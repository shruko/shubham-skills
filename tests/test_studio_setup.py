"""Workspace resolution and allocation without touching a real editing directory."""

import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills/video-editing"
sys.path.insert(0, str(SKILL / "scripts"))

from edit_reconcile import reconcile
from studio_paths import assets, desktop, save_settings, workspace
from studio_setup import FOLDERS, check, new_project


class SetupTest(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.home / ".config")}, clear=True))
        self.enterContext(patch("studio_paths.platform.system", return_value="Linux"))

    def test_linux_xdg_desktop_and_home_fallback(self):
        self.assertEqual(workspace(), self.home.resolve() / "Editing")
        config = self.home / ".config/user-dirs.dirs"
        config.parent.mkdir()
        config.write_text('XDG_DESKTOP_DIR="$HOME/Trabajo local"\n', encoding="utf-8")
        (self.home / "Trabajo local").mkdir()
        self.assertEqual(workspace(), self.home.resolve() / "Trabajo local/Editing")

    def test_mac_desktop_and_windows_redirected_known_folder(self):
        self.assertEqual(desktop(self.home, "Darwin"), self.home / "Desktop")
        redirect = self.home / "OneDrive - Example/Desktop"
        with patch("studio_paths.windows_desktop", return_value=redirect):
            self.assertEqual(desktop(self.home, "Windows"), redirect)

    def test_persistent_overrides_and_repeated_setup(self):
        root = self.home / "My workspace"
        original = self.home / "Licensed assets"
        save_settings(workspace=root, assets=original)
        self.assertEqual(workspace(), root.resolve())
        self.assertEqual(assets(), original.resolve())
        with patch.dict(os.environ, CONTENT_STUDIO_ROOT=str(self.home / "Override"),
                        CONTENT_STUDIO_ASSETS=str(self.home / "External")):
            self.assertEqual(workspace(), self.home.resolve() / "Override")
            self.assertEqual(assets(), self.home.resolve() / "External")
        first = new_project("reel", "sample-title", "0.10.10", "youtube-short")
        footage = first / "footage/original.mov"
        footage.write_bytes(b"original bytes")
        second = new_project("reel", "sample-title", "0.10.10")
        self.assertEqual(second.name, f"{first.name}-2")
        self.assertEqual(footage.read_bytes(), b"original bytes")
        self.assertTrue(all((root / name).is_dir() for name in FOLDERS))
        self.assertEqual({child.name for child in first.iterdir()},
                         {"footage", "planning", "transcripts", "exports", "publishing"})
        self.assertTrue((first / "planning/studio-project.json").is_file())
        self.assertFalse(original.exists())

    def test_missing_deps_report_without_creating_workspace(self):
        with patch("studio_setup.shutil.which", return_value=None):
            report = check("0.10.10", verify_runtime=True)
        self.assertTrue(all(value is None for value in report["tools"].values()))
        self.assertTrue(report["cli_error"])
        self.assertFalse(workspace().exists())

    def test_manual_edits_map_to_source_without_rewriting_html(self):
        from edit_plan import write_json
        project = self.home / "saved-edit"
        html = project / "index.html"
        write_json(project / "motion-cues.json", {"sourceMedia": {"assets/source.mp4": "camera"}})
        saved = '<p id="caption-one-cut-split" data-studio-cue="one" style="left:30%">New <span>wording</span></p>'
        html.write_text(saved, encoding="utf-8")
        plan = {"sources": [{"id": "camera"}], "captions": [{"id": "one", "text": "Old wording", "anchor": {"start": 0, "end": 1}}]}
        rows = [{"id": "cut-split", "kind": "video", "trackIndex": 0, "absStart": 0, "duration": 1.5,
                 "src": "assets/source.mp4", "mediaStart": 3, "file": "index.html"},
                {"id": "caption-one-cut-split", "kind": "element", "trackKind": "captions",
                 "absStart": .2, "absEnd": 1, "file": "index.html"}]
        result = reconcile(project, plan, {"timeline": {"duration": 1.5, "tracks": [{"rows": rows}]}})
        self.assertEqual(result["captions"][0]["text"], "New wording")
        self.assertEqual(result["captions"][0]["anchor"], {"source": "camera", "keep": "split", "start": 3.2, "end": 4.0})
        self.assertTrue(result["captions"][0]["alignmentReview"])
        self.assertEqual(html.read_text(encoding="utf-8"), saved)


if __name__ == "__main__":
    unittest.main()
