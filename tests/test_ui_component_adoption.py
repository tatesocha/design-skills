"""Check documented routing and source/rights distinctions; not product or model behavior."""
import re
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "skills/design/ux-animation/references/component-adoption.md"
CATALOG = ROOT / "RESOURCES.md"


class UiComponentAdoption(unittest.TestCase):
    def test_one_companion_from_existing_leads(self):
        for rel in (
            "RESOURCES.md",
            "skills/design/ux-animation/SKILL.md",
            "skills/design/ux-animation/README.md",
            "skills/studio/website-motion-developer/SKILL.md",
        ):
            path = ROOT / rel
            with self.subTest(path=path):
                links = re.findall(r"\]\(([^)]*component-adoption\.md)\)", path.read_text())
                self.assertEqual(len(links), 1)
                self.assertEqual((path.parent / links[0]).resolve(), GUIDE.resolve())

    def test_each_source_has_one_catalog_row_and_one_decision_row(self):
        for name, repo in {
            "affectUI": "flohoeller/affectui",
            "NumberFlow": "barvian/number-flow",
            "Magic UI": "magicuidesign/magicui",
            "Liquid Glass React": "rdev/liquid-glass-react",
            "dnd-kit": "clauderic/dnd-kit",
            "Bézier Easing": "gre/bezier-easing",
            "Motion": "motiondivision/motion",
            "React Bits": "DavidHDev/react-bits",
            "Animate UI": "imskyleen/animate-ui",
        }.items():
            for path in (GUIDE, CATALOG):
                with self.subTest(name=name, path=path):
                    rows = [line for line in path.read_text().splitlines()
                            if line.startswith(f"| [{name}](")]
                    self.assertEqual(len(rows), 1)
                    # NumberFlow has official product docs as the primary link, and
                    # the exact repo or LICENSE URL in the same row.
                    self.assertIn(f"https://github.com/{repo}", rows[0])
                    if name in ("Animate UI", "React Bits"):
                        self.assertIn("Commons Clause", rows[0])
                        self.assertRegex(rows[0].lower(), "redistribut")
                    if name in ("affectUI", "Magic UI", "Motion"):
                        self.assertRegex(rows[0].lower(), "paid|separate")

    def test_custom_enter_respects_text_composition_and_fixture_limit(self):
        text = (ROOT / "skills/design/ux-animation/SKILL.md").read_text()
        for term in ("Composition-safe text entry", "never submit, search, clear", "Enter/229",
                     "held-key repeat", "modifier policy", "newline", "compositionend",
                     "physical IME test", "HOLD", "c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6"):
            with self.subTest(term=term):
                self.assertIn(term, text)

    def test_existing_redesign_reference_requires_matched_state(self):
        text = (ROOT / "skills/design/artifact-preflight/references/redesign-acceptance.md").read_text()
        for term in ("fixture/data revision", "ordering", "active filters", "role", "selection",
                     "scroll position", "viewport", "second relevant state", "HOLD the parity claim",
                     "50a6a729f009597b3d1b992af475c455bec777ba"):
            with self.subTest(term=term):
                self.assertIn(term, text)

    def test_rule_remains_reference_only(self):
        text = GUIDE.read_text()
        for marker in ("native HTML/CSS", "paid Pro tier", "HOLD", "No second motion runtime",
                       "no component redistribution", "unknown status", "same final order",
                       "non-drag", "no library execution"):
            with self.subTest(marker=marker):
                self.assertIn(marker.lower(), text.lower())
        self.assertNotRegex(text, r"(?m)^\s*(npm install|npx shadcn|pnpm add|yarn add)\b")


if __name__ == "__main__":
    unittest.main()
