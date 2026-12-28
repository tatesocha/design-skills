"""Checks scoped routes and frozen negative controls; no claim of UX/model behavior."""
from pathlib import Path
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "skills/design/artifact-preflight/references/ai-interaction-review.md"

class AIInteractionReviewRoutes(unittest.TestCase):
    def test_existing_routes_reach_companion(self):
        for name in ("AGENTS.md", "skills/design/artifact-preflight/SKILL.md",
                     "skills/design/artifact-preflight/references/routing.md",
                     "skills/design/artifact-preflight/references/preflight-checks.md",
                     "skills/design/artifact-preflight/references/receipt.md",
                     "skills/design/ux-animation/SKILL.md",
                     "skills/studio/creative-production-studio/SKILL.md"):
            doc = ROOT / name
            local = [(doc.parent / p.split("#")[0]).resolve()
                     for p in re.findall(r"\]\(([^)]+)\)", doc.read_text()) if "://" not in p]
            self.assertIn(REF.resolve(), local, name)

    def test_frozen_positive_and_negative_review_examples(self):
        text = REF.read_text()
        for cue in ("before explaining", "first observable divergence", "author or AI simulating a user",
                    "pretty-but-critically-rejected", "unconventional-but-eligible",
                    "untouched holdout", "hold until", "purely decorative asset",
                    "ordinary copy typo", "A reasoned hold", "no new standalone receipt format"):
            self.assertIn(cue.lower(), text.lower())
        case = ROOT / "skills/design/artifact-preflight/evals/outcome-evidence-boundaries"
        self.assertIn("unknown previous send outcome", (case / "fixtures/brief.txt").read_text())
        self.assertIn("No model/simulated user", (case / "graders/judgment.md").read_text())
        negative = ROOT / "skills/design/artifact-preflight/evals/no-trigger-rough-idea/graders/not-fired.md"
        self.assertIn("max: 0", negative.read_text())

if __name__ == "__main__":
    unittest.main()
