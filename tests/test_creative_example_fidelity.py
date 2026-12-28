"""Synthetic visual-fidelity receipt tests; no claim of image or human review."""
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
CHECK=ROOT/"skills/design/artifact-preflight/scripts/check_preflight.py"
spec=importlib.util.spec_from_file_location("creative_preflight",CHECK)
check=importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

def fixture(kind="pdf", mode="photographic-final", subject="product"):
    sha="a"*64
    p={"artifact_id":"fiction","revision":"r1","author":"author","outputs":[{"id":"asset","kind":kind,"path":"fixture","sha256":sha}],"checks":[]}
    r={"artifact_id":"fiction","revision":"r1","reviewer":"fresh reviewer","results":[]}
    for k in sorted(check.MINIMUM[kind]):
        p["checks"].append({"id":k,"output":"asset","kind":k,"required":True,"coverage":["fixture"]})
        r["results"].append({"id":k,"output":"asset","kind":k,"artifact_sha256":sha,"coverage":["fixture"],"outcome":"pass","method":"synthetic","environment":"fixture","evidence_ref":"fiction","observed":"fiction"})
    return p,r

def add(p,r,mode="photographic-final",subject="product"):
    row=dict(id="example",output="asset",mode=mode,subject=subject,surface="page 12 example",publication_size="612x792 pt / example crop",source_kind="owner-cleared-photo",source_ref="fictional photo",rights_ref="fictional owner clearance",cleared_photo_available=True)
    obs=dict(id="example",visual_reviewer="new visual reviewer",publication_size=row["publication_size"],final_size_capture_ref="fictional placement",observed="fixture only",crop_ok=True,placeholder_free=True,visual_form="photographic",natural_texture_lighting=True,proportions_ok=True,detail_view="100-percent-native-pixels",detail_crop_ref="fictional crop")
    if mode=="photographic-final":
        row.update(optical_brief="Everyday ambient exposure and practical focus",detail_targets=["lighting","fabric" if subject=="human" else "material"],detail_relevance="Actual relevant visible detail, not forced pores at small scale")
        obs.update(optical_context_ok=True,optical_observation="Fixture only, practical focus and natural edges")
        obs["detail_observations"]={k:"fixture observation" for k in row["detail_targets"]}
    else:
        row.update(source_kind="original-schematic",mechanics_reason="Explain sequence only",schematic_label="Illustrative mechanism")
        obs.update(visual_form="schematic",schematic_label_visible=True,mechanics_clear=True)
    p["creative_examples"]={"items":[row]};r["creative_examples"]={"items":[obs]}
    p["checks"].append(dict(id="creative",kind="creative-example-fidelity",output="asset",required=True,coverage=["example"]))
    rr=copy.deepcopy(r["results"][0]);rr.update(id="creative",kind="creative-example-fidelity",coverage=["example"]);r["results"].append(rr)

class CreativeExamples(unittest.TestCase):
    def cli(self,mutate=lambda p,r:None,*,kind="pdf",mode="photographic-final",subject="product",flag=True,present=True):
        p,r=fixture(kind)
        if present:add(p,r,mode,subject)
        mutate(p,r)
        raw=json.dumps(p).encode();pin=hashlib.sha256(raw).hexdigest();r["plan_sha256"]=pin
        files={"plan.json":raw,"receipt.json":json.dumps(r).encode()}
        out,err=io.StringIO(),io.StringIO()
        with patch.object(Path,"read_bytes",lambda path:files[str(path)]),redirect_stdout(out),redirect_stderr(err):
            rc=check.main(["plan.json","receipt.json","--expected-plan-sha256",pin]+(["--creative-examples"] if flag else []))
        return rc,out.getvalue(),err.getvalue()
    def assert_hold(self,result):
        self.assertEqual(result[0],1,result);self.assertIn("HOLD",result[2])
    def test_all_formats_and_ordinary_legacy(self):
        for kind in check.MINIMUM:
            self.assertEqual(self.cli(kind=kind)[0],0)
            self.assertEqual(self.cli(kind=kind,mode="mechanics-schematic")[0],0)
        self.assertIn("structure only",self.cli()[1])
        self.assertEqual(self.cli(present=False,flag=False)[0],0)
        self.assert_hold(self.cli(present=False))
    def test_finished_example_cannot_be_placeholder_or_cartoon(self):
        for visual in ("cartoon","wireframe","schematic","placeholder"):
            self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0].update(visual_form=visual)))
        for key in ("placeholder_free","natural_texture_lighting","proportions_ok","crop_ok","optical_context_ok"):
            self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0].update({key:False})))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(source_kind="original-schematic"),flag=False))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(cleared_photo_available=False)))
    def test_exact_publication_size_and_native_detail(self):
        for key,bad in (("final_size_capture_ref",""),("publication_size","other size"),("detail_view","interpolated zoom"),("detail_crop_ref",""),("observed",""),("optical_observation","")):
            self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0].update({key:bad})))
        self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0]["detail_observations"].pop("material")))
        self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0].update(visual_reviewer="AUTHOR")))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(rights_ref="")))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(optical_brief="")))
    def test_human_detail_relevance_and_legitimate_schematic(self):
        self.assertEqual(self.cli(subject="human")[0],0)
        def no_detail(p,r):
            p["creative_examples"]["items"][0].update(detail_targets=["lighting"])
            r["creative_examples"]["items"][0].update(detail_observations={"lighting":"fiction"})
        self.assert_hold(self.cli(no_detail,subject="human"))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(detail_relevance=""),subject="human"))
        self.assertEqual(self.cli(mode="mechanics-schematic")[0],0)
        for key in ("schematic_label_visible","mechanics_clear"):
            self.assert_hold(self.cli(lambda p,r:r["creative_examples"]["items"][0].update({key:False}),mode="mechanics-schematic"))
        self.assert_hold(self.cli(lambda p,r:p["creative_examples"]["items"][0].update(mechanics_reason=""),mode="mechanics-schematic"))
    def test_authorized_render_is_labeled_and_choice_explained(self):
        def render(p,r):
            p["creative_examples"]["items"][0].update(source_kind="authorized-photoreal-render",representation_label="Illustrative rendering",source_choice_reason="Approved alternate composition")
            r["creative_examples"]["items"][0].update(representation_label_visible=True)
        self.assertEqual(self.cli(render)[0],0)
        def unlabeled(p,r):
            render(p,r);r["creative_examples"]["items"][0].update(representation_label_visible=False)
        self.assert_hold(self.cli(unlabeled))
        def no_reason(p,r):
            render(p,r);p["creative_examples"]["items"][0].pop("source_choice_reason")
        self.assert_hold(self.cli(no_reason))
    def test_coverage_cannot_omit_or_reuse_output_observations(self):
        for fn in (
            lambda p,r:r["creative_examples"]["items"].clear(),
            lambda p,r:r["creative_examples"]["items"].append(copy.deepcopy(r["creative_examples"]["items"][0])),
            lambda p,r:p["checks"][-1].update(required=False),
            lambda p,r:r["results"][-1].update(coverage=[]),
            lambda p,r:p["creative_examples"]["items"][0].update(output="other")
        ):self.assert_hold(self.cli(fn))

if __name__=="__main__":unittest.main()
