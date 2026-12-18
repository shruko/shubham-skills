"""Distribution integrity and privacy rules."""
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_public import findings
from package_plugins import package


class PublicDistributionTests(unittest.TestCase):
    def test_private_data_detection(self):
        token = b"ghp_" + b"a" * 36
        private_link = b"https://docs.google.com/spreadsheets/d/" + b"a" * 25
        self.assertIn("GitHub token", findings("example.md", token))
        self.assertIn("private workspace URL", findings("example.md", private_link))
        self.assertIn("private file type", findings(".env", b""))
        self.assertIn("private data location", findings("content/backlog.csv", b""))
        self.assertEqual(findings("example.md", b"Use API_KEY from your environment."), [])

    def test_provider_packages(self):
        with tempfile.TemporaryDirectory() as directory:
            for provider in ("chatgpt", "antigravity"):
                with self.subTest(provider=provider):
                    archive = package(provider, Path(directory) / f"{provider}.zip")
                    with zipfile.ZipFile(archive) as bundle:
                        names = bundle.namelist()
                        manifest = json.loads(bundle.read("plugin.json"))
                        self.assertEqual(manifest["name"], "shubham-skills")
                        self.assertIn("LICENSE", names)
                        self.assertIn("THIRD_PARTY_NOTICES.md", names)
                        for skill in (ROOT / "skills").iterdir():
                            if skill.is_dir():
                                self.assertIn(f"skills/{skill.name}/SKILL.md", names)
                        for name in names:
                            self.assertFalse(findings(name, bundle.read(name)), name)
                        if provider == "chatgpt":
                            self.assertIn("com.openai", manifest["extensions"])
                        else:
                            self.assertEqual(manifest["$schema"], "https://antigravity.google/schemas/v1/plugin.json")
