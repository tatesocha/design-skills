"""Fictional visual preference recall and review through actual offline CLI callback."""
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/"skills/design/artifact-preflight"
spec=importlib.util.spec_from_file_location("visual_preferences",SKILL/"scripts/check_visual_preferences.py")
check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
LEDGER=json.loads((SKILL/"examples/visual-preference-ledger.example.json").read_text())
CONTEXT=json.loads((SKILL/"examples/visual-preference-context.example.json").read_text())

def raw(obj):return json.dumps(obj,sort_keys=True).encode()
def sha(data):return hashlib.sha256(data).hexdigest()

class VisualPreferences(unittest.TestCase):
    def invoke(self,ledger=None,context=None,*,previous=None,command="recall",recall=None,review=None,wrong_pin=False):
        ledger=copy.deepcopy(LEDGER if ledger is None else ledger);context=copy.deepcopy(CONTEXT if context is None else context)
        files={"ledger.json":raw(ledger),"context.json":raw(context)}
        args=[command,"--ledger","ledger.json","--expected-ledger-sha256","0"*64 if wrong_pin else sha(files["ledger.json"]),"--context","context.json","--expected-context-sha256",sha(files["context.json"])]
        if previous is not None:
            files["previous.json"]=raw(previous);args+=["--previous-ledger","previous.json","--expected-previous-ledger-sha256",sha(files["previous.json"])]
        if command=="review":
            files["recall.json"]=raw(recall);files["review.json"]=raw(review)
            args+=["--recall","recall.json","--expected-recall-sha256",sha(files["recall.json"]),"--review","review.json","--expected-candidate-revision","3"*40,"--expected-artifact-sha256","4"*64,"--expected-preflight-plan-sha256","5"*64]
        out,err=io.StringIO(),io.StringIO()
        with patch.object(Path,"read_bytes",lambda p:files[str(p)]),redirect_stdout(out),redirect_stderr(err):
            rc=check.main(args)
        return rc,json.loads(out.getvalue()) if rc==0 else err.getvalue()
    def hold(self,result):
        self.assertEqual(result[0],1,result);self.assertIn("HOLD:",result[1])
    def recalled(self,ledger=None,context=None,previous=None):
        rc,data=self.invoke(ledger,context,previous=previous);self.assertEqual(rc,0,data);return data
    def advance(self,l):
        n=copy.deepcopy(l);n["revision"]+=1;n["previous_sha256"]=sha(raw(l));return n
    def receipt(self,d):
        return dict(schema="visual-preference-review/v1",brand_id=d["brand_id"],recall_sha256=sha(raw(d)),candidate_revision="3"*40,artifact_sha256="4"*64,preflight_plan_sha256="5"*64,reviewer="fictional-reviewer",observations=[dict(id=x["id"],outcome="aligned",observed="Fictional visual comparison",evidence_ref="Fictional capture",acceptance=None) for x in d["applicable"]],empty_reason=None if d["applicable"] else "No applicable fictional preferences")
    def test_recall_exact_brand_format_surface_and_one_off(self):
        d=self.recalled();self.assertEqual([x["id"] for x in d["applicable"]],["calm-type","dense-cards","single-cover"])
        self.assertEqual({x["verdict"] for x in d["applicable"]},{"approved","rejected"})
        c=copy.deepcopy(CONTEXT);c["work_revision"]="9"*40
        self.assertEqual([x["id"] for x in self.recalled(context=c)["applicable"]],["calm-type","dense-cards"])
        c["format"]="web";self.assertEqual(self.recalled(context=c)["status"],"NO_APPLICABLE_PREFERENCES")
        c["brand_id"]="other-brand";self.hold(self.invoke(context=c))
        self.hold(self.invoke(wrong_pin=True))
    def test_versioned_supersession_retirement_and_no_history_rewrite(self):
        l=copy.deepcopy(LEDGER);n=self.advance(l);row=copy.deepcopy(n["entries"][0]);row.update(id="calm-type-v2",supersedes="calm-type",why="Fictional owner reconfirmed updated spacing")
        n["entries"].append(row)
        self.assertNotIn("calm-type",[x["id"] for x in self.recalled(n,previous=l)["applicable"]])
        self.hold(self.invoke(n)) # predecessor required
        bad=copy.deepcopy(n);bad["entries"][0]["why"]="rewritten";self.hold(self.invoke(bad,previous=l))
        bad=copy.deepcopy(n);bad["entries"][-1]["scope"]["formats"]=["web"];self.hold(self.invoke(bad,previous=l))
        bad=copy.deepcopy(n);bad["entries"][-1]["decision_scope"]="one-off";bad["entries"][-1]["scope"].update(project_id="fictional-project",work_revision="c"*40);self.hold(self.invoke(bad,previous=l))
        n2=self.advance(n);t=copy.deepcopy(row);t.update(id="retire-calm",verdict="retired",example_ref=None,example_sha256=None,supersedes="calm-type-v2",why="Fictional retirement")
        n2["entries"].append(t);self.assertNotIn("calm-type-v2",[x["id"] for x in self.recalled(n2,previous=n)["applicable"]])
    def test_explicit_narrower_override_not_implicit_global_change(self):
        l=copy.deepcopy(LEDGER);n=self.advance(l);row=copy.deepcopy(l["entries"][0]);row.update(id="narrow-calm",verdict="rejected",override_ids=["calm-type"],override_reason="Fictional brand exception for project",why="Fictional tighter layout for this one guide")
        row["scope"]["project_id"]="fictional-project";n["entries"].append(row)
        d=self.recalled(n,previous=l);self.assertIn({"id":"calm-type","by":"narrow-calm"},d["overridden"])
        self.assertNotIn("calm-type",[x["id"] for x in d["applicable"]])
        c=copy.deepcopy(CONTEXT);c["project_id"]="different-project";self.assertIn("calm-type",[x["id"] for x in self.recalled(n,c,previous=l)["applicable"]])
        bad=copy.deepcopy(n);bad["entries"][-1]["override_reason"]=None;self.hold(self.invoke(bad,previous=l))
        bad=copy.deepcopy(n);bad["entries"][-1]["scope"]["project_id"]="*";self.hold(self.invoke(bad,previous=l))
        n2=self.advance(n);new=copy.deepcopy(l["entries"][0]);new.update(id="calm-new",supersedes="calm-type");n2["entries"].append(new)
        self.hold(self.invoke(n2,previous=n)) # stale override cannot silently target new preference
        bad=self.advance(l);opposed=copy.deepcopy(l["entries"][0]);opposed.update(id="opposed-example",verdict="rejected");bad["entries"].append(opposed)
        self.hold(self.invoke(bad,previous=l)) # same exact criterion/example contradicts active verdict
        opposed["example_sha256"]="9"*64;self.assertEqual(self.invoke(bad,previous=l)[0],0) # different approved/rejected examples may complement
    def test_constraint_update_and_general_override_scope(self):
        l=copy.deepcopy(LEDGER);c=copy.deepcopy(CONTEXT);c["brand_constraints_sha256"]="8"*64;self.hold(self.invoke(l,c))
        n=self.advance(l);n["brand_constraints_sha256"]="8"*64
        self.hold(self.invoke(n,c,previous=l)) # previously approved notes need revalidation
        bad=copy.deepcopy(l);bad["entries"][0]["general_override_refs"]=["Fictional general rule"];self.hold(self.invoke(bad))
        bad["entries"][0]["override_reason"]="Fictional explicit approved exception";self.assertEqual(self.invoke(bad)[0],0)
    def test_review_exact_recall_artifact_revision_current_choice(self):
        d=self.recalled();r=self.receipt(d);self.assertEqual(self.invoke(command="review",recall=d,review=r)[0],0)
        for key,bad in (("artifact_sha256","9"*64),("candidate_revision","9"*40),("preflight_plan_sha256","9"*64),("reviewer","FICTIONAL-AUTHOR"),("recall_sha256","9"*64)):
            x=copy.deepcopy(r);x[key]=bad;self.hold(self.invoke(command="review",recall=d,review=x))
        x=copy.deepcopy(r);x["observations"].pop();self.hold(self.invoke(command="review",recall=d,review=x))
        x=copy.deepcopy(r);x["observations"][0]["evidence_ref"]="";self.hold(self.invoke(command="review",recall=d,review=x))
        x=copy.deepcopy(r);x["observations"][0].update(outcome="accepted-exception",acceptance=None);self.hold(self.invoke(command="review",recall=d,review=x))
        x["observations"][0]["acceptance"]=dict(brand_id=d["brand_id"],entry_id=x["observations"][0]["id"],recall_sha256=sha(raw(d)),candidate_revision="3"*40,artifact_sha256="4"*64,preflight_plan_sha256="5"*64,decision_ref="Fictional current owner exception")
        self.assertEqual(self.invoke(command="review",recall=d,review=x)[0],0)
        x["observations"][0]["acceptance"]["preflight_plan_sha256"]="7"*64;self.hold(self.invoke(command="review",recall=d,review=x))
        x["observations"][0]["acceptance"]["preflight_plan_sha256"]="5"*64
        x["observations"][0]["acceptance"]["candidate_revision"]="7"*40;self.hold(self.invoke(command="review",recall=d,review=x))
        c=copy.deepcopy(CONTEXT);c["work_revision"]="9"*40;self.hold(self.invoke(context=c,command="review",recall=d,review=r))
    def test_empty_scope_is_explicit_and_no_authority(self):
        c=copy.deepcopy(CONTEXT);c["surface"]="other-surface";d=self.recalled(context=c);r=self.receipt(d);self.assertEqual(self.invoke(context=c,command="review",recall=d,review=r)[0],0)
        r["empty_reason"]=None;self.hold(self.invoke(context=c,command="review",recall=d,review=r))

if __name__=="__main__":unittest.main()
