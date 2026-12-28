"""CLI regression for exact revision-bound redesign deltas; synthetic receipts only."""
import copy
import unittest
from tests import test_artifact_preflight

CATEGORIES = ("motion", "color-tokens", "functionality", "platform-states",
              "accessibility", "copy-seo", "assets")

def add_register(plan, receipt):
    rows = [{"id": k, "category": k, "surface": "home/desktop+mobile",
             "before": "existing " + k, "baseline_evidence_ref": "before/" + k,
             "planned": "preserve", "target": "existing " + k} for k in CATEGORIES]
    plan["redesign"] = {"baseline_revision": "old-r1", "owner": "owner",
                         "inventory": rows}
    plan["checks"].append({"id": "redesign", "output": "pdf", "kind": "redesign-delta",
                           "required": True, "coverage": list(CATEGORIES)})
    result = copy.deepcopy(receipt["results"][0])
    result.update(id="redesign", kind="redesign-delta", coverage=list(CATEGORIES))
    receipt["results"].append(result)
    receipt["redesign"] = [{"id": k, "observed_delta": "preserve",
                            "after_evidence_ref": "after/" + k,
                            "observed": "same behavior"} for k in CATEGORIES]

def drop(plan, receipt, approval=True):
    add_register(plan, receipt)
    item = plan["redesign"]["inventory"][0]
    item.update(planned="drop", target="removed", reason="reduce distraction",
                value="simpler reading", risk="loses visible identity",
                alternative="retain reduced motion")
    receipt["redesign"][0].update(observed_delta="drop", observed="removed")
    if approval:
        item["approval"] = {"owner":"owner", "baseline_revision":"old-r1",
                            "candidate_revision":"r1", "item_id":"motion",
                            "decision":"drop", "evidence_ref":"owner decision 8"}

class Redesign(unittest.TestCase):
    def run_case(self, fn, *, required=True):
        return test_artifact_preflight.Preflight().run_case(fn, redesign=required)

    def test_positive_preserve_and_accepted_drop(self):
        for fn in (add_register, drop):
            with self.subTest(fn=fn.__name__):
                r = self.run_case(fn)
                self.assertEqual(r.returncode, 0, r.stderr)

    def test_negative_omissions_and_stale_permissions(self):
        def mutate(plan, receipt, fn, mode):
            (drop if mode else add_register)(plan, receipt)
            fn(plan, receipt)
        cases = [
            (lambda p,r: p.pop("redesign"), False),
            (lambda p,r: r["redesign"].pop(), False),
            (lambda p,r: r["redesign"].append(copy.deepcopy(r["redesign"][0])), False),
            (lambda p,r: r["redesign"][0].update(observed_delta="drop"), False),
            (lambda p,r: r["redesign"][0].update(after_evidence_ref=""), False),
            (lambda p,r: p["redesign"]["inventory"].pop(), False),
            (lambda p,r: p["checks"][-1].update(required=False), False),
            (lambda p,r: p["redesign"]["inventory"][0].pop("approval"), True),
            (lambda p,r: p["redesign"]["inventory"][0]["approval"].update(candidate_revision="r0"), True),
            (lambda p,r: p["redesign"]["inventory"][0]["approval"].update(baseline_revision="r0"), True),
            (lambda p,r: p["redesign"]["inventory"][0]["approval"].update(item_id="assets"), True),
            (lambda p,r: p["redesign"]["inventory"][0]["approval"].update(owner="author"), True),
            (lambda p,r: p["redesign"]["inventory"][0].update(alternative=""), True),
        ]
        for i,(fn, mode) in enumerate(cases):
            with self.subTest(i=i):
                r=self.run_case(lambda p,r:mutate(p,r,fn,mode))
                self.assertEqual(r.returncode,1,r.stdout+r.stderr)
                self.assertIn("HOLD", r.stderr)

    def test_every_inventory_category_is_protected(self):
        for i, category in enumerate(CATEGORIES):
            def planned(p,r):
                add_register(p,r)
                row=p["redesign"]["inventory"][i]
                row.update(planned="change", target="adjusted", reason="clarity",
                           value="better legibility", risk="tradeoff", alternative="keep")
                r["redesign"][i].update(observed_delta="change", observed="adjusted")
            with self.subTest(category=category):
                self.assertEqual(self.run_case(planned).returncode,0)
                def unexpected_drop(p,r):
                    planned(p,r)
                    r["redesign"][i].update(observed_delta="drop")
                self.assertEqual(self.run_case(unexpected_drop).returncode,1)
                def missing_reason(p,r):
                    planned(p,r)
                    p["redesign"]["inventory"][i].pop("risk")
                self.assertEqual(self.run_case(missing_reason).returncode,1)

    def test_unapproved_drop_fails_without_flag_too(self):
        r = self.run_case(lambda p,r:drop(p,r,False), required=False)
        self.assertEqual(r.returncode,1,r.stdout+r.stderr)
        self.assertIn("HOLD", r.stderr)

if __name__=="__main__":
    unittest.main()
