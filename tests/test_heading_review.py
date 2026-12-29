"""Synthetic actual-CLI heading evidence guards; no rendered pixels claimed."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "skills/design/artifact-preflight/scripts/check_preflight.py"
KINDS = ("export-integrity", "actual-viewport", "states", "font-glyph",
         "accessibility-manual", "motion-preference")
BEATS = ["Work is complete.", "Is the receipt recorded?"]

def case(include=True):
    digest = "1" * 64
    plan = {"artifact_id": "fiction", "revision": "r1", "author": "author",
            "outputs": [{"id": "site", "kind": "web", "path": "site.zip", "sha256": digest}],
            "checks": []}
    receipt = {"artifact_id": "fiction", "revision": "r1", "reviewer": "fresh reviewer", "results": []}
    def check(kind, units):
        plan["checks"].append({"id": kind, "output": "site", "kind": kind, "required": True, "coverage": units})
        receipt["results"].append({"id": kind, "output": "site", "kind": kind, "artifact_sha256": digest,
                                   "coverage": units[:], "outcome": "pass", "method": "synthetic",
                                   "environment": "synthetic", "evidence_ref": "fictional", "observed": "fictional"})
    for kind in KINDS:
        check(kind, ["view"])
    if include:
        views = [
            {"id": "wide", "role": "wide", "width": 1440, "height": 900, "zoom_percent": 100, "wrap": "semantic-beats"},
            {"id": "narrow", "role": "narrow", "width": 390, "height": 844, "zoom_percent": 100, "wrap": "reflow"},
            {"id": "zoom", "role": "zoom", "width": 1440, "height": 900, "zoom_percent": 200, "wrap": "reflow"},
        ]
        plan["heading_review"] = [{"id": "hero", "output": "site", "route": "/", "heading_ref": "main h1",
                                   "text": " ".join(BEATS), "beats": BEATS[:], "views": views}]
        actual = []
        for v in views:
            obs = {k: v[k] for k in ("id", "width", "height", "zoom_percent")}
            obs.update(reading_text=" ".join(BEATS),
                       rendered_lines=BEATS[:] if v["id"]=="wide" else [BEATS[0], "Is the receipt", "recorded?"],
                       browser="synthetic", font_face="synthetic face", computed_type_ref="type",
                       capture_ref="whole", detail_crop_ref="detail", observed="not real artwork",
                       meaningful_breaks=True, glyph_collision=False, clipped=False, reflow_ok=True)
            actual.append(obs)
        receipt["heading_review"] = [{"id":"hero", "views":actual}]
        check("heading-review", ["hero/"+v["id"] for v in views])
    return plan,receipt

def invoke(plan, receipt, flag=False, wrong_pin=False):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        raw = json.dumps(plan).encode()
        sha = hashlib.sha256(raw).hexdigest()
        receipt["plan_sha256"] = sha
        (p/"plan.json").write_bytes(raw)
        (p/"receipt.json").write_text(json.dumps(receipt))
        cmd = [sys.executable, str(CHECK), str(p/"plan.json"), str(p/"receipt.json"), "--expected-plan-sha256",
               "0"*64 if wrong_pin else sha]
        if flag:
            cmd.append("--heading-review")
        return subprocess.run(cmd, capture_output=True, text=True)

class HeadingReview(unittest.TestCase):
    def assert_held(self, plan, receipt, flag=False):
        result = invoke(plan, receipt, flag)
        self.assertEqual(result.returncode, 1, result.stdout+result.stderr)
        self.assertIn("HOLD", result.stderr)

    def test_legacy_and_positive(self):
        for flag, include in ((False,False),(False,True),(True,True)):
            p,r=case(include)
            self.assertEqual(invoke(p,r,flag).returncode,0)
        p,r=case(False)
        self.assert_held(p,r,True)

    def test_bad_semantic_wrap_and_touching_glyphs(self):
        p,r=case()
        r["heading_review"][0]["views"][0]["rendered_lines"] = ["Work is complete. Is the", "receipt recorded?"]
        self.assert_held(p,r)
        for i in range(3):
            for key,value in (("glyph_collision",True),("clipped",True),("reflow_ok",False),("meaningful_breaks",False),
                              ("font_face",""),("detail_crop_ref",""),("computed_type_ref",""),("capture_ref",""),
                              ("reading_text","Different"),("rendered_lines",["Missing"]),("width",200),
                              ("zoom_percent",True)):
                with self.subTest(view=i,key=key):
                    p,r=case()
                    r["heading_review"][0]["views"][i][key]=value
                    self.assert_held(p,r)

    def test_frozen_views_and_coverage(self):
        changes = [
            lambda p,r:p.pop("heading_review"),
            lambda p,r:r.pop("heading_review"),
            lambda p,r:p["heading_review"][0]["views"].pop(),
            lambda p,r:r["heading_review"][0]["views"].pop(),
            lambda p,r:r["heading_review"][0]["views"].append(copy.deepcopy(r["heading_review"][0]["views"][0])),
            lambda p,r:p["heading_review"][0]["views"][2].update(zoom_percent=100),
            lambda p,r:p["heading_review"][0]["views"][0].update(width=300),
            lambda p,r:p["heading_review"][0]["views"][0].update(wrap="reflow"),
            lambda p,r:p["heading_review"][0]["views"][1].update(wrap="semantic-beats"),
            lambda p,r:p["heading_review"][0].update(beats=["Incomplete"]),
            lambda p,r:p["heading_review"][0].update(route="../path"),
            lambda p,r:p["checks"].pop(),
            lambda p,r:p["checks"][-1].update(required=False),
            lambda p,r:r["results"][-1].update(coverage=["hero/wide"]),
        ]
        for i, mutate in enumerate(changes):
            with self.subTest(i=i):
                p,r=case();mutate(p,r);self.assert_held(p,r)

if __name__ == "__main__":
    unittest.main()
