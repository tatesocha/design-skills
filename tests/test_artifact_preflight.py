"""Actual CLI preflight and complete native/vendor routing census. No renderer or network."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/"skills/design/artifact-preflight"
CHECK=SKILL/"scripts/check_preflight.py"

def digest(x):return hashlib.sha256(x).hexdigest()

class RoutingCoverage(unittest.TestCase):
    def test_all_installed_skills_have_one_route(self):
        reg=json.loads((SKILL/"references/routing-registry.json").read_text())
        market=json.loads((ROOT/".claude-plugin/marketplace.json").read_text())
        actual={p.relative_to(ROOT).as_posix() for p in (ROOT/"skills").glob("*/*/SKILL.md")}
        named=[row["path"] for row in reg["core"]]
        self.assertEqual(len(named),len(set(named)))
        self.assertEqual(set(named),actual)
        core_names={Path(p).parent.name for p in actual}
        for row in reg["core"]:
            self.assertTrue(row["lead_when"] and row["avoid_when"])
            self.assertTrue(set(row["pair_with"]) <= core_names)
            self.assertNotIn(Path(row["path"]).parent.name,row["pair_with"])
            self.assertEqual(len(row["pair_with"]),len(set(row["pair_with"])))
        expected={(p["name"],Path(n).name) for p in market["plugins"] if p["source"].startswith("./vendor/") for n in p["skills"]}
        observed=[(g["plugin"],s) for g in reg["vendor_groups"] for s in g["skills"]]
        self.assertEqual(len(observed),len(set(observed)))
        self.assertEqual(set(observed),expected)
        for g in reg["vendor_groups"]:
            self.assertTrue(g["lead_when"] and g["avoid_when"] and g["pair_with"])
            self.assertTrue(set(g["pair_with"].split(","))<=core_names)

class Preflight(unittest.TestCase):
    def run_case(self,mutate=lambda p,r:None, *, artifact=True, alter_bytes=False, wrong_pin=False, redesign=False):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);out=p/"exports";out.mkdir()
            payload=b"synthetic bytes, NOT a real PDF"
            (out/"fixture.pdf").write_bytes(payload)
            proof={"artifact_id":"fiction","revision":"r1","author":"author","outputs":[{"id":"pdf","kind":"pdf","path":"fixture.pdf","sha256":digest(payload)}],"checks":[]}
            results={"artifact_id":"fiction","revision":"r1","reviewer":"fresh reviewer","results":[]}
            for k in ("export-integrity","all-pages","font-glyph","links-reading-order","accessibility-manual"):
                row={"id":k,"output":"pdf","kind":k,"required":True,"coverage":["page1","page2"]}
                proof["checks"].append(row)
                results["results"].append({"id":k,"output":"pdf","kind":k,"artifact_sha256":digest(payload),"coverage":["page1","page2"],"outcome":"pass","method":"synthetic method","environment":"fiction only","evidence_ref":"synthetic fixture","observed":"test-only, not export proof"})
            mutate(proof,results)
            raw=json.dumps(proof).encode();actual=digest(raw)
            results["plan_sha256"]=actual
            (p/"plan.json").write_bytes(raw);(p/"receipt.json").write_text(json.dumps(results))
            if alter_bytes:(out/"fixture.pdf").write_bytes(b"changed")
            cmd=[sys.executable,str(CHECK),str(p/"plan.json"),str(p/"receipt.json"),"--expected-plan-sha256",("0"*64 if wrong_pin else actual)]
            if redesign:cmd+=["--redesign"]
            if artifact:cmd+=["--artifact-root",str(out)]
            return subprocess.run(cmd,capture_output=True,text=True)
    def test_positive_structural_receipt_actual_cli(self):
        r=self.run_case();self.assertEqual(r.returncode,0,r.stderr);self.assertIn("local artifact bytes matched",r.stdout);self.assertIn("No rendering",r.stdout)
        r=self.run_case(artifact=False);self.assertEqual(r.returncode,0,r.stderr);self.assertIn("artifact bytes NOT checked",r.stdout)
    def test_plan_digest_and_bytes_fail_closed(self):
        self.assertEqual(self.run_case(wrong_pin=True).returncode,1)
        self.assertEqual(self.run_case(alter_bytes=True).returncode,1)
        self.assertEqual(self.run_case(lambda p,r:p["outputs"][0].update(path="../fixture.pdf")).returncode,1)
    def test_no_missing_required_evidence_or_shrunk_denominator(self):
        changes=[
            lambda p,r:r["results"].pop(),
            lambda p,r:r["results"][0].update(coverage=["page1"]),
            lambda p,r:r["results"][0].update(coverage=["page1","page1"]),
            lambda p,r:r["results"][0].update(outcome="hold"),
            lambda p,r:r["results"][0].update(outcome="not-applicable"),
            lambda p,r:r["results"][0].update(artifact_sha256="0"*64),
            lambda p,r:r["results"][0].update(evidence_ref=""),
            lambda p,r:r.update(reviewer=" AUTHOR "),
            lambda p,r:p["checks"][0].update(required=False),
            lambda p,r:r["results"].append(copy.deepcopy(r["results"][0])),
        ]
        for i,mutate in enumerate(changes):
            with self.subTest(i=i):self.assertEqual(self.run_case(mutate).returncode,1)
    def test_optional_hold_stays_visible(self):
        def change(p,r):
            p["checks"].append({"id":"optional-at","output":"pdf","kind":"extra-device","required":False,"coverage":["tablet"]})
            row=copy.deepcopy(r["results"][0]);row.update(id="optional-at",kind="extra-device",coverage=[],outcome="hold");r["results"].append(row)
        result=self.run_case(change);self.assertEqual(result.returncode,0,result.stderr);self.assertIn("OPTIONAL NOT PASSED: optional-at: hold",result.stdout)

if __name__=="__main__":unittest.main()
