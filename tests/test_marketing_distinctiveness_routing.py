"""Checks routing and frozen eval fixture coverage, not model taste or rendered output."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "skills/design/artifact-preflight/references/marketing-distinctiveness.md"
CASES = ROOT / "skills/studio/website-art-director/evals"


class MarketingDistinctivenessRoutingTest(unittest.TestCase):
    def test_canonical_reference_reached_from_existing_routes(self):
        paths = (
            "AGENTS.md",
            "skills/studio/website-art-director/SKILL.md",
            "skills/studio/website-art-director/references/studio-contract.md",
            "skills/studio/website-art-director/README.md",
            "skills/design/unslop/SKILL.md",
            "skills/design/artifact-preflight/references/routing.md",
            "skills/design/artifact-preflight/references/landing-narrative.md",
            "skills/design/artifact-preflight/references/feedback-cases.md",
        )
        for rel in paths:
            source = ROOT / rel
            with self.subTest(source=rel):
                links = re.findall(r"\]\(([^)]+)\)", source.read_text())
                actual = [(source.parent / target.split("#", 1)[0]).resolve()
                          for target in links if "://" not in target and target]
                self.assertIn(REF.resolve(), actual)
        self.assertTrue(REF.is_file())

    def test_distinctiveness_triggers_and_no_trigger_frozen(self):
        for case in ("trigger-marketing-sameness", "outcome-distinctiveness-audit",
                     "no-trigger-shared-cta"):
            with self.subTest(case=case):
                self.assertTrue((CASES / case / "prompt.md").is_file())
                self.assertTrue(any((CASES / case / "graders").glob("*.md")))
        negative = (CASES / "no-trigger-shared-cta/graders/not-fired.md").read_text()
        self.assertIn("min: 0\nmax: 0", negative)
        positive = (CASES / "trigger-marketing-sameness/graders/loaded.md").read_text()
        self.assertIn("tool: Skill", positive)
        self.assertIn("website-art-director", positive)
        self.assertNotIn("max: 0", positive)
        fixture = (CASES / "outcome-distinctiveness-audit/fixtures/brief.md").read_text()
        for cue in ("unmatched invoice row", "held asset", "quiet layout works",
                    "friend consent", "Privacy", "No actual rendered page"):
            self.assertIn(cue, fixture)


if __name__ == "__main__":
    unittest.main()
