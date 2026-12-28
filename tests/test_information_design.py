"""Test the actual exhibit ledger CLI with no package installs or renderer."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/design/information-design"
CHECK = SKILL / "scripts/check_exhibits.py"

class InformationDesign(unittest.TestCase):
    def example(self):
        return json.loads((SKILL/"examples/ledger.json").read_text())

    def call(self, data):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp)/"ledger.json"
            file.write_text(data if isinstance(data,str) else json.dumps(data),encoding="utf-8")
            return subprocess.run([sys.executable,str(CHECK),str(file)],text=True,capture_output=True)

    def test_positive_example_actual_cli(self):
        r=self.call(self.example())
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn("structure ONLY",r.stdout)
        self.assertIn("independent review still required",r.stdout)

    def test_source_semantics_fail_closed(self):
        for key in ("unit","population","grain","period","aggregation","missing","uncertainty","numerator","denominator"):
            with self.subTest(key=key):
                data=self.example()
                del data["exhibits"][1]["measure"][key]
                r=self.call(data)
                self.assertEqual(r.returncode,1)
                self.assertIn("missing "+key,r.stderr)

    def test_no_unjustified_repeated_visuals(self):
        for family in ("sequence","swimlane","conceptual-architecture","lineage"):
            data=self.example()
            row=data["exhibits"][0]
            row["family"]=family
            data["exhibits"]=[copy.deepcopy(row) for i in range(5)]
            for i,r in enumerate(data["exhibits"]):r["id"]=f"R{i}"
            with self.subTest(family=family):
                r=self.call(data)
                self.assertEqual(r.returncode,1)
                self.assertIn("three consecutive",r.stderr)
                for r in data["exhibits"]:
                    r.update(comparison_group="same-case-comparison",repeat_reason="Comparable versioned cases",shared_encoding="identical lanes, same roles")
                r=self.call(data)
                self.assertEqual(r.returncode,0,r.stderr)
                data["exhibits"][2]["shared_encoding"]="different roles"
                self.assertEqual(self.call(data).returncode,1)

    def test_evidence_boundary_variants(self):
        for field, value in (("evidence","unknown"),("evidence_label",""),("sources",[]),("sources",[{"label":"x"}]),("family","not-a-chart"),("id","E01"),("alt_or_equivalent","")):
            with self.subTest(field=field,value=value):
                data=self.example();data["exhibits"][1][field]=value
                self.assertEqual(self.call(data).returncode,1)
        data=self.example();data["exhibits"][1]["measure"]["scale"]="cropped"
        self.assertEqual(self.call(data).returncode,1)

    def test_malformed_json_and_duplicate_keys(self):
        for data in ('{','[]','{"artifact_id":"x","artifact_id":"y"}','{"artifact_id":NaN}'):
            with self.subTest(data=data):
                self.assertEqual(self.call(data).returncode,1)

if __name__=="__main__":
    unittest.main()
