"""Verify that the catalog resolves to native component implementations."""

from pathlib import Path
import sys
import unittest


EDITING = Path(__file__).resolve().parents[1] / "skills/video-editing"
sys.path.insert(0, str(EDITING / "scripts"))

from edit_plan import CATALOG, LEGACY_EFFECTS
from hyperframes_motion import RENDERERS


class EffectCatalogTest(unittest.TestCase):
    def test_all_variants_have_registered_compositions(self):
        expected = {look["visual"] for family in CATALOG.values() for look in family["variants"].values()}
        self.assertEqual(set(RENDERERS), expected)
        self.assertEqual(len(CATALOG), 39)
        self.assertEqual(sum(len(row["variants"]) for row in CATALOG.values()), 65)

    def test_families_use_distinct_neutral_names_and_have_a_default(self):
        family_names = set()
        for family, item in CATALOG.items():
            self.assertRegex(family, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
            self.assertNotIn(item["name"], family_names)
            family_names.add(item["name"])
            self.assertTrue(item["variants"], family)
            look_names = set()
            for variant, look in item["variants"].items():
                self.assertRegex(variant, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertTrue(look["name"])
                self.assertNotIn(look["name"], look_names)
                look_names.add(look["name"])
                self.assertNotRegex(f"{family} {item['name']} {variant} {look['name']}", r"(?i)vibha|adam|shubham")

    def test_archived_effect_names_point_at_the_same_visual(self):
        for name, (family, variant) in LEGACY_EFFECTS.items():
            self.assertEqual(CATALOG[family]["variants"][variant]["visual"], name)
            if name in CATALOG:
                self.assertEqual(next(iter(CATALOG[name]["variants"].values()))["visual"], name)

    def test_feedback_examples_resolve_to_current_presets(self):
        for family, visual, live in [
            ("settings-switches", "apple-toggles", False),
            ("keyword-match", "match-cut", False),
            ("glass-chart", "liquid-glass-graph", True),
        ]:
            recipe = next(iter(CATALOG[family]["variants"].values()))
            self.assertEqual(recipe["visual"], visual)
            self.assertEqual(recipe.get("live", False), live)


if __name__ == "__main__":
    unittest.main()
