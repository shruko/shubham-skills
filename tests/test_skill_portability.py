"""Validate skills as independent installable directories and plugin payloads."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sync_shared import sync


class SkillPortabilityTests(unittest.TestCase):
    def test_shared_snapshots(self):
        self.assertEqual(sync(check=True), [])

    def test_independent_installations(self):
        with tempfile.TemporaryDirectory() as directory:
            for skill in sorted((ROOT / "skills").iterdir()):
                if not skill.is_dir():
                    continue
                with self.subTest(skill=skill.name):
                    installed = Path(directory).resolve() / skill.name
                    shutil.copytree(skill, installed, ignore=shutil.ignore_patterns(
                        ".venv", "__pycache__", "node_modules", ".DS_Store"))
                    self.validate_skill(installed)
                    if skill.name == "video-editing":
                        for script in ("studio_setup.py", "edit_plan.py", "edit_gallery.py"):
                            subprocess.run([sys.executable, str(installed / "scripts" / script),
                                            "--help"], cwd=directory, check=True,
                                           capture_output=True)

    def validate_skill(self, skill):
        body = (skill / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\n"))
        header = body.split("---\n", 2)[1]
        self.assertRegex(skill.name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(skill.name), 64)
        self.assertIn("name: " + skill.name + "\n", header)
        description = re.search(r"^description: (.+)$", header, re.M)
        self.assertIsNotNone(description)
        self.assertLessEqual(len(description[1]), 1024)
        for file in skill.rglob("*"):
            self.assertFalse(file.is_symlink(), str(file))
            if file.suffix != ".md":
                continue
            for target in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if "://" in target or target.startswith(("#", "mailto:")):
                    continue
                resolved = (file.parent / target.split("#")[0]).resolve()
                self.assertTrue(resolved.is_relative_to(skill), f"{file}: {target}")
                self.assertTrue(resolved.exists(), f"{file}: {target}")

    def test_runtime_dependencies(self):
        editing = ROOT / "skills/video-editing"
        for name in ("effects.json", "caption-presets.json", "asset-library.json",
                     "dependencies.json", "hyperframes/templates.json"):
            self.assertTrue(json.loads((editing / name).read_text(encoding="utf-8")))
        for name in ("hyperframes/captions.css", "hyperframes/captions.js",
                     "hyperframes/motion.css", "scripts/hyperframes-project.html",
                     "scripts/edit_review.html", "scripts/track_face.swift",
                     "scripts/prepare_subject.swift", "whisperx/pyproject.toml",
                     "whisperx/uv.lock"):
            self.assertTrue((editing / name).is_file(), name)
        library = ROOT / "skills/html-slides/assets/library"
        catalog = json.loads((library / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["template_count"], len(catalog["templates"]))
        for template in catalog["templates"]:
            for name in ("design.md", "template.html", "template.json"):
                self.assertTrue((library / "templates" / template["slug"] / name).is_file())
        self.assertTrue((library / "runtime/chart.js/chart.umd.js").is_file())

    def test_plugin_manifest(self):
        plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], "shubham-skills")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertIn("interface", plugin["extensions"]["com.openai"])
        entries = subprocess.check_output(
            ["git", "ls-files", "plugin.json", "skills"], cwd=ROOT, text=True).splitlines()
        self.assertIn("plugin.json", entries)
        for skill in (ROOT / "skills").iterdir():
            if not skill.is_dir():
                continue
            self.assertIn(f"skills/{skill.name}/SKILL.md", entries)
        forbidden = {".ttf", ".otf", ".woff", ".woff2", ".mp4", ".mov", ".wav", ".mp3"}
        for name in entries:
            self.assertNotIn(Path(name).suffix.lower(), forbidden, name)
            self.assertFalse(set(Path(name).parts) & {".venv", "node_modules", "__pycache__"})


if __name__ == "__main__":
    unittest.main()
