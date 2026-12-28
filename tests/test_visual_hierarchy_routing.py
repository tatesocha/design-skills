"""Regression checks for conditional hierarchy routes, not a visual-quality validator."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "skills/design/artifact-preflight/references"
GUIDE = REFS / "visual-hierarchy.md"


class VisualHierarchyRouting(unittest.TestCase):
    def test_focal_defects_have_explicit_conditional_pairs(self):
        guide = GUIDE.read_text()
        expected = {
            "hierarchy-type": "polish + design-tips",
            "hierarchy-action": "polish + design-laws",
            "hierarchy-exhibit": "information-design + polish + color-analysis",
            "hierarchy-photo": "creative-production-studio + format-owning lead + color-analysis",
            "hierarchy-landing": "website-art-director + landing narrative review + polish + design-tips",
        }
        rows = {}
        for line in guide.splitlines():
            if line.startswith("| hierarchy-"):
                fields = [p.strip() for p in line.strip("|").split("|")]
                self.assertEqual(len(fields), 5, line)
                self.assertNotIn(fields[0], rows)
                rows[fields[0]] = fields
        self.assertEqual(set(rows), set(expected))
        for case, pairing in expected.items():
            with self.subTest(case=case):
                self.assertEqual(rows[case][2], pairing)
                self.assertTrue(rows[case][1])
                self.assertTrue(rows[case][3])
                self.assertTrue(rows[case][4])

    def test_registry_discoverability_respects_existing_skill_census(self):
        registry = json.loads((REFS / "routing-registry.json").read_text())
        rows = {row["path"].split("/")[-2]: row for row in registry["core"]}
        self.assertEqual(len(rows), len(registry["core"]))
        expected = {
            "polish": {"design-tips", "design-laws"},
            "information-design": {"polish", "color-analysis"},
            "creative-production-studio": {"website-art-director", "color-analysis"},
            "website-art-director": {"polish", "design-tips"},
        }
        for lead, pairs in expected.items():
            with self.subTest(lead=lead):
                self.assertTrue(pairs <= set(rows[lead]["pair_with"]))
                for pair in pairs:
                    self.assertIn(pair, rows)
        self.assertIn("only for next-action", rows["polish"]["lead_when"])
        self.assertIn("balanced evidence", rows["polish"]["avoid_when"])

    def test_existing_format_leads_reference_guide(self):
        paths = (
            "skills/design/polish/SKILL.md",
            "skills/design/information-design/SKILL.md",
            "skills/studio/creative-production-studio/SKILL.md",
            "skills/studio/website-art-director/SKILL.md",
            "skills/design/artifact-preflight/references/routing.md",
        )
        for relative in paths:
            with self.subTest(path=relative):
                self.assertIn("visual-hierarchy.md", (ROOT / relative).read_text())
        self.assertTrue(GUIDE.is_file())

    def test_negative_scope_and_actual_render_boundary(self):
        guide = GUIDE.read_text()
        for phrase in (
            "A correct dense table or a narrow text correction does not trigger a redesign",
            "A warning can correctly outrank the CTA",
            "A balanced small-multiple or exact-lookup table may intentionally have equal visual weight",
            "hero-mockups is for explicit concept images",
            "Deliberate open space, cover or checklist pages are not automatically deficient",
            "don't pad copy or invent evidence to hit a page count",
            "not a numeric score",
            "the check stays HOLD",
            "No structural/document test can determine visual salience",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)


if __name__ == "__main__":
    unittest.main()
