"""Preserve origin, full routes and benchmark status in the public entry point."""
from pathlib import Path
import json
import hashlib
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
        for needle in ("unknown", "not evidence", "no controlled model or human preference result"):
            self.assertIn(needle,examples)
        self.assertIn("not run",(ROOT/"benchmarks/design/README.md").read_text().splitlines()[0])
        brief=(ROOT/"examples/studio-operator/brief.md").read_text()
        self.assertIn("Fictional design exercise",brief)
        for state in ("before","after"):
            source=(ROOT/f"examples/studio-operator/{state}.html").read_text()
            for fact in ("18","17","35 min","6/6","5/6","Estimate basis","No live dispatch"):
                self.assertIn(fact,source)
            self.assertNotRegex(source,r'https?://')

    def test_render_receipt_matches_delivered_source_and_captures(self):
        root=ROOT/"examples/studio-operator"
        rows=json.loads((root/"render-receipt.json").read_text())
        self.assertEqual(len(rows),16)
        self.assertEqual({(x["treatment"],x["width"],x["motion"]) for x in rows},
            {(state,width,motion) for state in ("before","after") for width in (1280,768,390,320) for motion in ("no-preference","reduce")})
        all_pngs={}
        for row in rows:
            self.assertEqual(len(row["checks"]),20)
            self.assertTrue(all(v is True for v in row["checks"].values()))
            self.assertEqual(row["source_sha256"],hashlib.sha256((root/f'{row["treatment"]}.html').read_bytes()).hexdigest())
            self.assertEqual(row["errors"],[])
            all_pngs.update(row["capture_sha256"])
        self.assertEqual(len(all_pngs),32)
        for name,digest in all_pngs.items():
            if "no-preference" in name:
                self.assertEqual(digest,all_pngs[name.replace("no-preference","reduce")])
        manifest=json.loads((root/"capture-manifest.json").read_text())
        self.assertEqual({r["file"] for r in manifest},{f"captures/{state}-{width}.webp" for state in ("before","after") for width in (1280,390)})
        for capture in manifest:
            self.assertTrue(capture["lossless_pixel_match"])
            self.assertEqual(capture["sha256"],hashlib.sha256((root/capture["file"]).read_bytes()).hexdigest())
            key=Path(capture["file"]).stem+"-no-preference-closed.png"
            self.assertEqual(capture["source_png_sha256"],all_pngs[key])


    def test_feedback_pairing_rows_share_one_contiguous_table(self):
        path=ROOT/"skills/design/artifact-preflight/references/feedback-cases.md"
        lines=path.read_text().splitlines()
        def contiguous(candidate):
            rows=[i for i,line in enumerate(candidate) if line.startswith("|")]
            return len(rows)>3 and rows==list(range(rows[0],rows[-1]+1)) and all(candidate[i].endswith("|") for i in rows)
        self.assertTrue(contiguous(lines), "A blank line splits feedback rows out of the rendered table")
        rows=[i for i,line in enumerate(lines) if line.startswith("|")]
        for boundary in rows[1:]:
            self.assertFalse(contiguous(lines[:boundary]+[""]+lines[boundary:]))
