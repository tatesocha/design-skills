"""Preserve origin, full routes and benchmark status in the public entry point."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE_ORIGINAL = {"artifact-preflight", "design-options", "information-design", "website-art-director", "creative-production-studio", "website-motion-developer"}

class PublicCatalog(unittest.TestCase):
    def test_origin_and_catalog_coverage(self):
        market = json.loads((ROOT/".claude-plugin/marketplace.json").read_text())
        catalog = (ROOT/"CATALOG.md").read_text()
        names = {Path(s).name for p in market["plugins"] if p["source"] == "./skills" for s in p["skills"]}
        self.assertEqual(len(names),27)
        for name in names:
            row = next(line for line in catalog.splitlines() if line.startswith(f"| [{name}]("))
            self.assertEqual("Original addition" in row, name in CORE_ORIGINAL)
        for p in market["plugins"]:
            if p["source"].startswith("./vendor/"):
                self.assertIn(f"| `{p['name']}` | {len(p['skills'])} |",catalog)

    def test_pairing_entry_points_and_limits(self):
        readme=(ROOT/"README.md").read_text()
        self.assertIn("27 core skills",readme)
        self.assertIn("163 packaged upstream skills",readme)
        self.assertIn("/design:unslop",readme)
        self.assertIn("/studio:website-art-director",readme)
        self.assertIn("Full pairings and conditional routes",readme)
        modes=(ROOT/"WORKFLOW.md").read_text()
        for m in ("Explore","Produce","Ship"):
            self.assertIn(f"| {m} |",modes)
        self.assertIn("No mode weakens",modes)
        routing=(ROOT/"skills/design/artifact-preflight/references/routing.md").read_text()
        for needle in ("Research cover", "Thumb-friendly", "Product workflow visualization", "no-ai-slop", "Motion or component selection"):
            self.assertIn(needle,routing)
        self.assertIn("rather than vendored plugins",routing)

    def test_no_gallery_or_benchmark_overclaim(self):
        examples=(ROOT/"EXAMPLES.md").read_text()
        for needle in ("unknown", "not evidence", "No rendered acceptance"):
            self.assertIn(needle,examples)
        self.assertIn("not run",(ROOT/"benchmarks/design/README.md").read_text().splitlines()[0])
        brief=(ROOT/"examples/studio-operator/brief.md").read_text()
        self.assertIn("Fictional design exercise",brief)
        for state in ("before","after"):
            source=(ROOT/f"examples/studio-operator/{state}.html").read_text()
            for fact in ("18","17","35 min","6/6","5/6","Estimate basis","No live dispatch"):
                self.assertIn(fact,source)
            self.assertNotRegex(source,r'https?://')
