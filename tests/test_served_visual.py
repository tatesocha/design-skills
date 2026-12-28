"""Synthetic served-template receipt tests; no actual network/browser execution."""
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
spec=importlib.util.spec_from_file_location("served_preflight",CHECK)
check=importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

def fixture():
    sha="a"*64
    p={"artifact_id":"fiction","revision":"r1","author":"author","outputs":[{"id":"web","kind":"web","path":"fixture.html","sha256":sha}],"checks":[]}
    r={"artifact_id":"fiction","revision":"r1","reviewer":"independent","results":[]}
    for k in sorted(check.MINIMUM["web"]):
        p["checks"].append({"id":k,"output":"web","kind":k,"required":True,"coverage":["fixture"]})
        r["results"].append({"id":k,"output":"web","kind":k,"artifact_sha256":sha,"coverage":["fixture"],"outcome":"pass","method":"synthetic","environment":"fixture","evidence_ref":"fiction","observed":"fiction"})
    return p,r

def add(p,r,boundary="production"):
    origin="http://localhost:8080" if boundary=="local-preview" else "https://example.test"
    assets=[dict(id="css",url=origin+"/guide.css",mime="text/css",origin_relation="same-origin"),dict(id="font",url=origin+"/guide.woff2",mime="font/woff2",origin_relation="same-origin")]
    computed=[dict(id="font",selector="main",property="font-family",expected="Example Sans"),dict(id="hero",selector=".hero",property="display",expected="grid")]
    specs=[dict(id=v,viewport=size,expected_fonts=["Example Sans"],document_overflow_expected=False,computed_checks=copy.deepcopy(computed)) for v,size in (("desktop","1440x900"),("mobile","390x844"))]
    p["served_visual"]={"routes":[dict(id="guide",output="web",entry_url=origin+"/guide/",boundary=boundary,document_sha256="b"*64,baseline_template_ref="fictional template",security_baseline_ref="fictional approved policy",csp_expected=True,assets=assets,views=specs)]}
    observed_assets=[dict(id=a["id"],url=a["url"],mime=a["mime"],status=200,response_ref="fictional cold response") for a in assets]
    views=[dict(id=v["id"],viewport=v["viewport"],browser="Synthetic Browser 1.0",capture_ref="fictional screenshot",template_comparison_ref="fiction",console_ref="fiction",computed_style_ref="fiction",font_evidence_ref="fiction",browser_errors=[],blocking_errors=[],critical_csp_blocked=False,loaded_css_ids=["css"],loaded_fonts=["Example Sans"],font_faces_verified=True,computed_checks=[dict(id=k["id"],selector=k["selector"],property=k["property"],observed=k["expected"]) for k in v["computed_checks"]],document_overflow=False,layout_ok=True,template_match=True) for v in specs]
    r["served_visual"]={"routes":[dict(id="guide",entry_url=origin+"/guide/",boundary=boundary,revision="r1",artifact_sha256="a"*64,document_sha256="b"*64,document_status=200,document_mime="text/html",document_response_ref="fictional response",effective_csp_headers=["default-src 'self'; style-src 'self'"],unrelated_directives_preserved=True,security_contract_ok=True,policy_comparison_ref="fictional comparison",assets=observed_assets,views=views)]}
    p["checks"].append(dict(id="served",kind="served-visual",output="web",required=True,coverage=["guide/http","guide/desktop","guide/mobile"]))
    rr=copy.deepcopy(r["results"][0]);rr.update(id="served",kind="served-visual",coverage=["guide/http","guide/desktop","guide/mobile"]);r["results"].append(rr)

def plan_route(p):return p["served_visual"]["routes"][0]
def actual_route(r):return r["served_visual"]["routes"][0]
def view(r,i=0):return actual_route(r)["views"][i]

class ServedVisual(unittest.TestCase):
    def cli(self,mutate=lambda p,r:None,*,flag=True,present=True,boundary="production"):
        p,r=fixture()
        if present:add(p,r,boundary)
        mutate(p,r)
        raw=json.dumps(p).encode();pin=hashlib.sha256(raw).hexdigest();r["plan_sha256"]=pin
        files={"plan.json":raw,"receipt.json":json.dumps(r).encode()};out,err=io.StringIO(),io.StringIO()
        with patch.object(Path,"read_bytes",lambda path:files[str(path)]),redirect_stdout(out),redirect_stderr(err):
            rc=check.main(["plan.json","receipt.json","--expected-plan-sha256",pin]+(["--served-visual"] if flag else []))
        return rc,out.getvalue(),err.getvalue()
    def hold(self,result):
        self.assertEqual(result[0],1,result);self.assertIn("HOLD",result[2])
    def test_normal_explicit_boundaries_and_legacy(self):
        for boundary in check.SERVED_BOUNDARIES:self.assertEqual(self.cli(boundary=boundary)[0],0)
        self.assertEqual(self.cli(present=False,flag=False)[0],0)
        self.assertIn("structure only",self.cli()[1])
        self.hold(self.cli(present=False))
        self.hold(self.cli(lambda p,r:actual_route(r).update(boundary="local-preview")))
    def test_css_200_blocked_or_font_fallback_is_not_success(self):
        def blocked(p,r):
            actual_route(r).update(effective_csp_headers=["default-src 'self'; style-src 'unsafe-inline'"])
            view(r).update(critical_csp_blocked=True,loaded_css_ids=[],blocking_errors=["stylesheet blocked"],browser_errors=["stylesheet blocked"])
            # CSS response is still HTTP 200; the actual browser evidence must HOLD.
        self.hold(self.cli(blocked))
        self.hold(self.cli(blocked,flag=False))
        self.hold(self.cli(lambda p,r:view(r).update(loaded_css_ids=[])))
        self.hold(self.cli(lambda p,r:view(r).update(loaded_fonts=[])))
        self.hold(self.cli(lambda p,r:view(r).update(font_faces_verified=False)))
        self.hold(self.cli(lambda p,r:view(r)["computed_checks"][0].update(observed="Times New Roman")))
        self.hold(self.cli(lambda p,r:view(r)["computed_checks"][1].update(observed="block")))
        self.hold(self.cli(lambda p,r:view(r,1).update(document_overflow=True)))
    def test_actual_http_mime_and_security_contract(self):
        for k,bad in (("document_status",404),("document_mime","text/plain"),("document_sha256","c"*64),("artifact_sha256","c"*64),("document_response_ref",""),("effective_csp_headers",[]),("security_contract_ok",False),("unrelated_directives_preserved",False),("policy_comparison_ref","")):
            self.hold(self.cli(lambda p,r:actual_route(r).update({k:bad})))
        for k,bad in (("status",404),("mime","text/html"),("url","https://example.test/other.css"),("response_ref","")):
            self.hold(self.cli(lambda p,r:actual_route(r)["assets"][0].update({k:bad})))
        self.hold(self.cli(lambda p,r:plan_route(p)["assets"][0].update(url="https://other.test/style.css")))
        def approved_cross(p,r):
            plan_route(p)["assets"][0].update(url="https://assets.test/style.css",origin_relation="approved-cross-origin",approval_ref="fictional approved asset")
            actual_route(r)["assets"][0].update(url="https://assets.test/style.css")
        self.assertEqual(self.cli(approved_cross)[0],0)
    def test_actual_layout_template_and_coverage(self):
        for k,bad in (("capture_ref",""),("template_comparison_ref",""),("console_ref",""),("computed_style_ref",""),("font_evidence_ref",""),("viewport","other size"),("layout_ok",False),("template_match",False),("blocking_errors",["failed asset"])):
            self.hold(self.cli(lambda p,r:view(r,1).update({k:bad})))
        self.hold(self.cli(lambda p,r:actual_route(r)["views"].pop()))
        self.hold(self.cli(lambda p,r:view(r)["computed_checks"].pop()))
        self.hold(self.cli(lambda p,r:r["results"][-1].update(coverage=["guide/http"])))
        self.hold(self.cli(lambda p,r:p["checks"][-1].update(required=False)))
        def duplicate_route(p,r):
            a=copy.deepcopy(plan_route(p));a["id"]="duplicate";p["served_visual"]["routes"].append(a)
            b=copy.deepcopy(actual_route(r));b["id"]="duplicate";r["served_visual"]["routes"].append(b)
            p["checks"][-1]["coverage"].extend(["duplicate/http","duplicate/desktop","duplicate/mobile"])
            r["results"][-1]["coverage"].extend(["duplicate/http","duplicate/desktop","duplicate/mobile"])
        self.hold(self.cli(duplicate_route))
    def test_explicit_system_fonts_and_document_overflow(self):
        def intended(p,r):
            plan_route(p)["views"][0].update(expected_fonts=[],system_font_reason="Fixture intentionally uses system font",system_face="System Sans",document_overflow_expected=True,overflow_reason="Approved wide fixture")
            plan_route(p)["views"][0]["computed_checks"][0].update(expected="System Sans")
            view(r).update(loaded_fonts=[],system_face="System Sans",document_overflow=True,overflow_observation="Fixture actual wide region")
            view(r)["computed_checks"][0].update(observed="System Sans")
        self.assertEqual(self.cli(intended)[0],0)
        self.hold(self.cli(lambda p,r:(plan_route(p)["views"][0].update(expected_fonts=[]),view(r).update(loaded_fonts=[]))))
        self.hold(self.cli(lambda p,r:(plan_route(p)["views"][0].update(document_overflow_expected=True),view(r).update(document_overflow=True))))
        self.hold(self.cli(lambda p,r:view(r).update(browser_errors=["unclassified fixture warning"])))
        self.assertEqual(self.cli(lambda p,r:view(r).update(browser_errors=["unrelated fixture warning"],error_review_ref="fixture reason nonblocking"))[0],0)
        def expected_no_csp(p,r):
            plan_route(p).update(csp_expected=False);actual_route(r).update(effective_csp_headers=[])
        self.assertEqual(self.cli(expected_no_csp)[0],0)

if __name__=="__main__":unittest.main()
