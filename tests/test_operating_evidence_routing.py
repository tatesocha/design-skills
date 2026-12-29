"""Check skill discovery and documented boundaries, not actual visual quality."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/design/information-design"
ROUTING = ROOT / "skills/design/artifact-preflight/references"
GUIDE = SKILL / "references/operating-evidence-views.md"


class OperatingEvidenceRouting(unittest.TestCase):
    def test_existing_skill_routes_to_companion(self):
        for path in (SKILL / "SKILL.md", SKILL / "README.md",
                     ROUTING / "routing.md", ROOT / "AGENTS.md"):
            with self.subTest(path=path):
                self.assertIn("operating-evidence-views.md", path.read_text())
        registry = json.loads((ROUTING / "routing-registry.json").read_text())
        row = next(r for r in registry["core"] if r["path"] == "skills/design/information-design/SKILL.md")
        self.assertIn("operating evidence", row["lead_when"].lower())
        self.assertIn("color-analysis", row["pair_with"])
        self.assertIn("polish", row["pair_with"])

    def test_each_renderer_is_optional_and_evidence_bound(self):
        guide = GUIDE.read_text()
        for requirement in ("Leaflet", "Observable Plot", "Cytoscape.js",
                            "existing table or native SVG", "No external tiles",
                            "observed, declared and inferred", "Never infer causation",
                            "unknown is not zero", "No package install"):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, guide)
        self.assertIn("HOLD", guide)
        self.assertIn("Keyboard", guide)

    def test_synthetic_outcome_case_exists(self):
        prompt = SKILL / "evals/outcome-operating-evidence/prompt.md"
        brief = SKILL / "evals/outcome-operating-evidence/fixtures/brief.txt"
        self.assertIn("Do not install", prompt.read_text())
        for phrase in ("fictional", "80–120", "unknown", "inferred", "remote tiles"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, brief.read_text())

if __name__ == "__main__":
    unittest.main()
