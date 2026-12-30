"""Preserve frozen B01 pilot receipts and fail-first correction boundary."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"benchmarks/design/pilot-b01"

class B01PilotReceipt(unittest.TestCase):
    def test_originals_and_bounded_render_receipt(self):
        sources=json.loads((ROOT/"source-hashes.json").read_text())
        self.assertEqual(set(sources),{f"{arm}/index.html" for arm in ("base","individual","studio","corrected")})
        for file,digest in sources.items():
            self.assertEqual(hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),digest)
        self.assertNotEqual(sources["base/index.html"],sources["corrected/index.html"])
        rows=json.loads((ROOT/"mechanical-receipt.json").read_text())
        self.assertEqual({(r["arm"],r["width"],r["motion"]) for r in rows},
            {(a,w,m) for a in ("base","individual","studio") for w in (1440,390) for m in ("no-preference","reduce")})
        self.assertEqual(len(rows),12)
        for row in rows:
            self.assertEqual(row["source_sha256"],sources[row["arm"]+"/index.html"])
            self.assertEqual(len(row["checks"]),16)
            self.assertTrue(all(v is True for v in row["checks"].values()))
            self.assertEqual(row["errors"],[])
        for capture in json.loads((ROOT/"capture-manifest.json").read_text()):
            self.assertTrue(capture["pixel_equal"])
            self.assertEqual(capture["sha256"],hashlib.sha256((ROOT/capture["path"]).read_bytes()).hexdigest())

    def test_fail_first_correction_retained_and_not_rescored(self):
        rows=json.loads((ROOT/"correction-receipt.json").read_text())
        self.assertEqual({(r["arm"],r["width"]) for r in rows},{(a,w) for a in ("base","corrected") for w in (1440,390)})
        source=json.loads((ROOT/"source-hashes.json").read_text())
        for row in rows:
            self.assertEqual(row["source_sha256"],source[row["arm"]+"/index.html"])
            expected=row["arm"]=="corrected"
            for k in ("all_four_decorative_arrows_are_font_independent_vectors","no_unsupported_arrow_character_in_controls","success_heading_unambiguously_simulated"):
                self.assertIs(row["checks"][k],expected)
            self.assertTrue(row["checks"]["no_horizontal_overflow"] and row["checks"]["qualification_preserved"])
        prior=(ROOT/"base/index.html").read_text()
        fixed=(ROOT/"corrected/index.html").read_text()
        self.assertEqual(prior.count('↗'),4)
        self.assertNotIn('↗',fixed)
        self.assertIn('Walkthrough request received.',prior)
        self.assertIn('Simulated walkthrough complete.',fixed)
        self.assertIn('No human preferences',(ROOT/"README.md").read_text())
        self.assertIn('90-slot controlled run remains unexecuted',(ROOT/"README.md").read_text())
