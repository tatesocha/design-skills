"""Synthetic landing receipt fixtures through the real preflight CLI callback."""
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
spec=importlib.util.spec_from_file_location("landing_preflight",CHECK)
check=importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

def fixture():
    sha="a"*64
    p={"artifact_id":"fiction","revision":"r1","author":"author","outputs":[{"id":"web","kind":"web","path":"home.html","sha256":sha}],"checks":[]}
    r={"artifact_id":"fiction","revision":"r1","reviewer":"independent","results":[]}
    for k in ("export-integrity","actual-viewport","states","font-glyph","accessibility-manual","motion-preference"):
        p["checks"].append({"id":k,"output":"web","kind":k,"required":True,"coverage":["home"]})
        r["results"].append({"id":k,"output":"web","kind":k,"artifact_sha256":sha,"coverage":["home"],"outcome":"pass","method":"synthetic","environment":"fixture","evidence_ref":"fiction","observed":"fiction"})
    return p,r

def add(p,r):
    rows=[]
    for sid,role,visual,status in (
        ("hero","offer","product-ui","proposed"),
        ("example","proof","document","example"),
        ("learn","reference","table","actual"),
        ("close","action","none","not-applicable"),
    ):
        rows.append(dict(id=sid,output="web",route="/",role=role,visual=visual,evidence_status=status,
            question="question "+sid,takeaway="takeaway "+sid,next_step="action "+sid,
            source_ref="fictional source",detail_destination="/details"))
    p["landing_narrative"]={"sections":rows,"routes":[dict(id="web:/",expected_answers={q:"fictional "+q for q in ("what","who","outcome","next-action","evidence-status")})]}
    views=["desktop-1440x900","mobile-390x844"]
    r["landing_narrative"]={"sections":[{"id":row["id"],"views":[dict(id=v,capture_ref="fixture",density_report_ref="fixture",
        takeaway_visible=True,qualification_visible=True,next_step_reachable=True,density_stretched=False,
        visual_supports_takeaway=True,density="within") for v in views]} for row in rows],
        "readers":[dict(id="web:/",reader="fresh reader",contact_sheet_ref="fixture",outline_ref="fixture",reflow_ref="fixture",keyboard_ref="fixture",reader_ref="fixture",
        reflow_ok=True,keyboard_ok=True,outline_ok=True,answers={q:dict(observed="fiction",correct=True) for q in ("what","who","outcome","next-action","evidence-status")})]}
    units=[row["id"]+"/"+v for row in rows for v in views]+["web:/"+"/"+v for v in ("outline","reflow-320","keyboard","comprehension")]
    p["checks"].append(dict(id="narrative",output="web",kind="landing-narrative",required=True,coverage=units))
    rr=copy.deepcopy(r["results"][0]);rr.update(id="narrative",kind="landing-narrative",coverage=units);r["results"].append(rr)

class LandingNarrative(unittest.TestCase):
    def cli(self,mutate=lambda p,r:None,*,flag=True,present=True):
        p,r=fixture()
        if present:add(p,r)
        mutate(p,r)
        raw=json.dumps(p).encode();pin=hashlib.sha256(raw).hexdigest();r["plan_sha256"]=pin
        files={"plan.json":raw,"receipt.json":json.dumps(r).encode()}
        out,err=io.StringIO(),io.StringIO()
        with patch.object(Path,"read_bytes",lambda path:files[str(path)]),redirect_stdout(out),redirect_stderr(err):
            rc=check.main(["plan.json","receipt.json","--expected-plan-sha256",pin]+(["--landing-narrative"] if flag else []))
        return rc,out.getvalue(),err.getvalue()
    def test_valid_and_legacy(self):
        self.assertEqual(self.cli()[0],0)
        self.assertIn("No rendering",self.cli()[1])
        self.assertEqual(self.cli(flag=False,present=False)[0],0)
        self.assertEqual(self.cli(present=False)[0],1)
    def test_meaningful_proof_not_decoration_and_truth(self):
        for bad in ("none","decorative"):
            self.assertEqual(self.cli(lambda p,r:p["landing_narrative"]["sections"][1].update(visual=bad))[0],1)
        cases=[
            lambda p,r:p["landing_narrative"]["sections"][1].update(evidence_status="not-applicable"),
            lambda p,r:p["landing_narrative"]["sections"][1].update(source_ref=""),
            lambda p,r:p["landing_narrative"]["sections"][2].update(detail_destination=""),
            lambda p,r:p["landing_narrative"]["sections"][2].update(takeaway="takeaway hero"),
            lambda p,r:p["landing_narrative"]["sections"][1].update(role="explanation"),
            lambda p,r:(p["landing_narrative"]["sections"][0].update(visual="decorative"),p["landing_narrative"]["sections"][2].update(role="explanation",visual="decorative")),
            lambda p,r:p["landing_narrative"]["routes"][0]["expected_answers"].pop("what"),
            lambda p,r:r["landing_narrative"]["sections"][1]["views"][0].update(visual_supports_takeaway=False),
        ]
        for i,fn in enumerate(cases):
            with self.subTest(i=i):self.assertEqual(self.cli(fn)[0],1)
    def test_holds_every_rendered_view(self):
        for i in (0,1):
            for key,bad in (("takeaway_visible",False),("qualification_visible",False),("next_step_reachable",False),("density_stretched",True),("density","hold"),("density_report_ref",""),("capture_ref","")):
                with self.subTest(view=i,key=key):self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["sections"][1]["views"][i].update({key:bad}))[0],1)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["sections"][1]["views"].pop())[0],1)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["sections"].pop())[0],1)
        self.assertEqual(self.cli(lambda p,r:p["checks"][-1].update(required=False))[0],1)
        self.assertEqual(self.cli(lambda p,r:r["results"][-1]["coverage"].pop())[0],1)
    def test_density_exception_preserves_reference_or_data(self):
        def exception(p,r):
            r["landing_narrative"]["sections"][2]["views"][0].update(density="exception-reviewed",density_reason="legible source table; actual caption and context retained")
        self.assertEqual(self.cli(exception)[0],0)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["sections"][2]["views"][0].update(density="exception-reviewed"))[0],1)
    def test_reader_questions_and_accessibility(self):
        for key in ("what","who","outcome","next-action","evidence-status"):
            with self.subTest(question=key):
                self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["readers"][0]["answers"][key].update(correct=False))[0],1)
        for key in ("reflow_ok","keyboard_ok","outline_ok"):
            self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["readers"][0].update({key:False}))[0],1)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["readers"][0].update(reader="AUTHOR"))[0],1)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["readers"].clear())[0],1)
        self.assertEqual(self.cli(lambda p,r:r["landing_narrative"]["readers"][0]["answers"].pop("what"),flag=False)[0],1)

    def test_unambiguous_route_and_output_ids(self):
        for value in ("https://example.test/", "home", "//example.test", "/x?query=y", "/x#frag", "/a/../x", "/a/./x", "/a//b", "/a:b", "/a%2fb", "/a\\b", "/a b"):
            with self.subTest(route=value):
                self.assertEqual(self.cli(lambda p,r:p["landing_narrative"]["sections"][0].update(route=value))[0],1)
        for value in ("web:other", "web/other", "web other"):
            with self.subTest(output=value):
                self.assertEqual(self.cli(lambda p,r:(p["outputs"][0].update(id=value),p["landing_narrative"]["sections"][0].update(output=value)))[0],1)
        self.assertEqual(self.cli(lambda p,r:p["landing_narrative"]["sections"][0].update(id="hero/variant"))[0],1)
    def test_multiple_routes_and_outputs_exact_coverage(self):
        def multi(p,r):
            for oid,route,prefix in (("web","/enterprise/","ent"),("other","/enterprise/","other")):
                if oid=="other":
                    out=copy.deepcopy(p["outputs"][0]);out.update(id=oid,path="other.html");p["outputs"].append(out)
                    for checkrow,resultrow in zip(list(p["checks"][:6]),list(r["results"][:6])):
                        q=copy.deepcopy(checkrow);q.update(id=oid+"-"+q["id"],output=oid);p["checks"].append(q)
                        a=copy.deepcopy(resultrow);a.update(id=q["id"],output=oid);r["results"].append(a)
                first=p["landing_narrative"]["sections"][:4];first_actual=r["landing_narrative"]["sections"][:4]
                ids=[]
                for x,y in zip(first,first_actual):
                    a=copy.deepcopy(x);a.update(id=prefix+"-"+x["id"],output=oid,route=route)
                    b=copy.deepcopy(y);b.update(id=a["id"]);ids.append(a["id"])
                    p["landing_narrative"]["sections"].append(a);r["landing_narrative"]["sections"].append(b)
                route_id=oid+":"+route
                route_spec=copy.deepcopy(p["landing_narrative"]["routes"][0]);route_spec.update(id=route_id);p["landing_narrative"]["routes"].append(route_spec)
                reader=copy.deepcopy(r["landing_narrative"]["readers"][0]);reader.update(id=route_id);r["landing_narrative"]["readers"].append(reader)
                units=[sid+"/"+v for sid in ids for v in ("desktop-1440x900","mobile-390x844")]+[route_id+"/"+v for v in ("outline","reflow-320","keyboard","comprehension")]
                q=copy.deepcopy(p["checks"][6]);q.update(id=prefix+"-narrative",output=oid,coverage=units);p["checks"].append(q)
                a=copy.deepcopy(r["results"][6]);a.update(id=q["id"],output=oid,coverage=units);r["results"].append(a)
        self.assertEqual(self.cli(multi)[0],0)
        def wrong_output(p,r):
            multi(p,r)
            p["checks"][-1]["output"]="web"
            r["results"][-1]["output"]="web"
        self.assertEqual(self.cli(wrong_output)[0],1)
        def conflated_readers(p,r):
            multi(p,r)
            r["landing_narrative"]["readers"][-1]["id"]="web:/enterprise/"
        self.assertEqual(self.cli(conflated_readers)[0],1)
