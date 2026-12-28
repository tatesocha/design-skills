"""Route and frozen negative-case checks, not validation of buyer truth or model behavior."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "skills/design/artifact-preflight/references/spiced-marketing.md"


class SpicedMarketingRoutingTest(unittest.TestCase):
    def test_existing_routes_reach_single_companion(self):
        for path in ("AGENTS.md", "README.md", "skills/design/artifact-preflight/references/routing.md",
                     "skills/design/artifact-preflight/references/marketing-distinctiveness.md",
                     "skills/studio/website-art-director/SKILL.md"):
            doc = ROOT / path
            links = re.findall(r"\]\(([^)]+)\)", doc.read_text())
            self.assertIn(REF.resolve(), [(doc.parent / t.split("#")[0]).resolve()
                                         for t in links if "://" not in t], path)

    def test_pairs_resolve_to_original_vendor_skills(self):
        links = re.findall(r"\]\(([^)]+)\)", REF.read_text())
        prefix = "https://github.com/tatesocha/design-skills/blob/615dff0cbeae036909f5cb97f642e1dd9935f421/"
        vendor_links = [x for x in links if "/vendor/marketingskills/skills/" in x]
        self.assertTrue(all(x.startswith(prefix) for x in vendor_links))
        vendor = {Path(x).parent.name for x in vendor_links}
        for target in vendor_links:
            self.assertTrue((ROOT / target.removeprefix(prefix)).is_file(), target)
        self.assertEqual(vendor, {"customer-research", "product-marketing", "copywriting", "copy-editing",
                                  "content-strategy", "cro", "sales-enablement", "emails",
                                  "marketing-plan", "pricing", "offers", "revops", "onboarding",
                                  "churn-prevention"})
        for target in links:
            if "://" not in target:
                self.assertTrue((REF.parent / target.split("#")[0]).is_file(), target)

    def test_scoped_positive_and_negative_controls_are_frozen(self):
        text = REF.read_text()
        for token in ("Situation", "Pain", "Impact", "Critical Event", "Decision", "INFERENCE",
                      "UNKNOWN", "HOLD", "customer's expressed", "seller's sales deadline",
                      "A CTA", "narrow copy fix", "operational or legal/status label",
                      "do not impose enterprise", "automatic qualification/intent"):
            self.assertIn(token, text)
        fixture = ROOT / "skills/studio/website-art-director/evals/outcome-distinctiveness-audit"
        self.assertIn("48-hour countdown", (fixture / "fixtures/brief.md").read_text())
        self.assertIn("reject the seller countdown", (fixture / "graders/findings.md").read_text())
        self.assertIn("without making the public copy a questionnaire", (fixture / "prompt.md").read_text())
        negative = ROOT / "skills/studio/website-art-director/evals/no-trigger-shared-cta/graders/not-fired.md"
        self.assertIn("max: 0", negative.read_text())


if __name__ == "__main__":
    unittest.main()
