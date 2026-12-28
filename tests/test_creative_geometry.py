"""Synthetic ordinary geometry receipts through the actual preflight CLI callback."""
import copy
import hashlib
import io
import json
from pathlib import Path
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch
from tests import test_creative_example_fidelity as creative

check=creative.check

def add_geometry(p,r):
    component=dict(id="handles",name="paired handles",reference_location="approved front image",expected_count=2,intended_geometry="symmetric",relationship="paired sides",expected_attachment="fixed to base",expected_contact="base touches floor",expected_material="coated steel",critical=True,deliberate_occlusion=False)
    actual=dict(id="handles",disposition="pass",visibility="visible",observed_count=2,observed_geometry="symmetric",observed="fictional fixture comparison",attachment_ok=True,contact_ok=True,material_ok=True)
    p["creative_geometry"]={"items":[dict(id="product",example_id="example",output="asset",reference_ref="fictional approved reference",reference_sha256="b"*64,components=[component])]}
    r["creative_geometry"]={"items":[dict(id="product",reference_sha256="b"*64,reviewer="fresh geometry reviewer",whole_image_ref="fiction whole",placement_crop_ref="fiction crop",comparison_ref="fiction comparison",native_zoom_ref="fiction zoom",observed="fixture",identity_ok=True,crop_edge_ok=True,material_continuity_ok=True,components=[actual])]}
    p["checks"].append(dict(id="geometry",kind="creative-geometry",output="asset",required=True,coverage=["product/handles"]))
    rr=copy.deepcopy(r["results"][0]);rr.update(id="geometry",kind="creative-geometry",coverage=["product/handles"]);r["results"].append(rr)

def plan_item(p):return p["creative_geometry"]["items"][0]
def part(p):return plan_item(p)["components"][0]
def actual_item(r):return r["creative_geometry"]["items"][0]
def obs(r):return actual_item(r)["components"][0]

class CreativeGeometry(unittest.TestCase):
    def cli(self,mutate=lambda p,r:None,*,flag=True,present=True,kind="pdf"):
        p,r=creative.fixture(kind);creative.add(p,r)
        if present:add_geometry(p,r)
        mutate(p,r)
        raw=json.dumps(p).encode();pin=hashlib.sha256(raw).hexdigest();r["plan_sha256"]=pin
        files={"plan.json":raw,"receipt.json":json.dumps(r).encode()};out,err=io.StringIO(),io.StringIO()
        with patch.object(Path,"read_bytes",lambda path:files[str(path)]),redirect_stdout(out),redirect_stderr(err):
            rc=check.main(["plan.json","receipt.json","--expected-plan-sha256",pin]+(["--creative-geometry"] if flag else []))
        return rc,out.getvalue(),err.getvalue()
    def hold(self,result):
        self.assertEqual(result[0],1,result);self.assertIn("HOLD",result[2])
    def test_all_formats_and_legacy(self):
        for kind in check.MINIMUM:self.assertEqual(self.cli(kind=kind)[0],0)
        self.assertEqual(self.cli(present=False,flag=False)[0],0)
        self.hold(self.cli(present=False))
        self.assertIn("structure only",self.cli()[1])
    def test_reference_count_and_genuine_asymmetry_or_perspective(self):
        self.hold(self.cli(lambda p,r:obs(r).update(observed_count=1)))
        self.hold(self.cli(lambda p,r:obs(r).update(observed_geometry="asymmetric")))
        def intended_asymmetry(p,r):
            part(p).update(intended_geometry="asymmetric");obs(r).update(observed_geometry="asymmetric")
        self.assertEqual(self.cli(intended_asymmetry)[0],0)
        def foreshortened(p,r):
            obs(r).update(observed_geometry="perspective-foreshortened",perspective_reason="Fixture oblique view",projection_consistent=True)
        self.assertEqual(self.cli(foreshortened)[0],0)
        def unexplained(p,r):
            foreshortened(p,r);obs(r).update(projection_consistent=False)
        self.hold(self.cli(unexplained))
        def missing(p,r):
            part(p).update(expected_count=0,intended_geometry="not-paired");obs(r).update(observed_count=0,observed_geometry="not-paired")
        self.assertEqual(self.cli(missing)[0],0)
    def test_no_fabricated_attachment_contact_material_or_identity(self):
        for key in ("attachment_ok","contact_ok","material_ok"):
            self.hold(self.cli(lambda p,r:obs(r).update({key:False})))
        for key in ("identity_ok","crop_edge_ok","material_continuity_ok"):
            self.hold(self.cli(lambda p,r:actual_item(r).update({key:False})))
        for key in ("reference_location","expected_attachment","expected_contact","expected_material"):
            self.hold(self.cli(lambda p,r:part(p).update({key:""})))
    def test_critical_unknown_vs_deliberate_noncritical_occlusion(self):
        self.hold(self.cli(lambda p,r:part(p).update(expected_count=None)))
        self.hold(self.cli(lambda p,r:part(p).update(intended_geometry="unknown")))
        self.hold(self.cli(lambda p,r:obs(r).update(visibility="occluded")))
        self.hold(self.cli(lambda p,r:obs(r).update(visibility="unknown")))
        def occluded(p,r):
            part(p).update(critical=False,deliberate_occlusion=True,occlusion_reason="Approved lower edge crop")
            obs(r).update(disposition="not-applicable",visibility="occluded",observed_count=None,observed_geometry="unknown",occlusion_reason="Fixture edge crop")
            for k in ("attachment_ok","contact_ok","material_ok","projection_consistent"):obs(r).pop(k,None)
        self.assertEqual(self.cli(occluded)[0],0)
        def critical(p,r):
            occluded(p,r);part(p).update(critical=True)
        self.hold(self.cli(critical))
        def fabricated(p,r):
            occluded(p,r);obs(r).update(observed_count=2)
        self.hold(self.cli(fabricated))
        def fabricated_contact(p,r):
            occluded(p,r);obs(r).update(contact_ok=True)
        self.hold(self.cli(fabricated_contact))
        def unknown_noncritical(p,r):
            occluded(p,r);part(p).update(expected_count=None,intended_geometry="unknown")
        self.assertEqual(self.cli(unknown_noncritical)[0],0)
    def test_exact_parent_reference_capture_and_observation(self):
        for key in ("whole_image_ref","placement_crop_ref","comparison_ref","native_zoom_ref","observed"):
            self.hold(self.cli(lambda p,r:actual_item(r).update({key:""})))
        self.hold(self.cli(lambda p,r:actual_item(r).update(reference_sha256="c"*64)))
        self.hold(self.cli(lambda p,r:plan_item(p).update(reference_ref="")))
        self.hold(self.cli(lambda p,r:plan_item(p).update(reference_sha256="bad")))
        self.hold(self.cli(lambda p,r:plan_item(p).update(example_id="other")))
        self.hold(self.cli(lambda p,r:plan_item(p).update(output="other")))
        self.hold(self.cli(lambda p,r:p.pop("creative_examples")))
        self.hold(self.cli(lambda p,r:actual_item(r).update(reviewer="AUTHOR")))
    def test_exact_component_cover_and_declared_gate(self):
        self.hold(self.cli(lambda p,r:p["checks"][-1].update(required=False)))
        self.hold(self.cli(lambda p,r:r["results"][-1].update(coverage=[])))
        self.hold(self.cli(lambda p,r:actual_item(r)["components"].clear()))
        self.hold(self.cli(lambda p,r:actual_item(r)["components"].append(copy.deepcopy(obs(r)))))
        self.hold(self.cli(lambda p,r:obs(r).update(observed_count=5),flag=False))
        self.assertEqual(self.cli(flag=False)[0],0)

if __name__=="__main__":unittest.main()
