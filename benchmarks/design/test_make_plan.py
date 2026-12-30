"""Structural proof for the allocation draft only; does not execute any slot."""
import copy
import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest
from collections import Counter, defaultdict

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("DESIGN_BENCHMARK_REPO", HERE.parents[1])).resolve()
spec = importlib.util.spec_from_file_location("make_plan", HERE / "make-plan.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def fixture_context(repo):
    return {"schema":"design-benchmark-context-v1",
            "repository_commit":subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip(),
            "model":"fictional-test-only", "harness":"fictional-harness", "runtime":sys.version,
            "browser":"fictional-browser", "max_model_tokens":1000, "max_agent_turns":4,
            "max_tool_calls":10, "max_wall_seconds":120, "token_accounting":"not_tested",
            "model_seed_support":"unsupported","reviewer_ids":["fictional-rater-1","fictional-rater-2"],
            "artifact_tools":"test-only", "network":"disabled","external_calls":"none","spend_authorized":False}

class Structure(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "repo"
        self.repo.mkdir()
        self.briefs = self.repo / "benchmarks/design/briefs.json"
        self.briefs.parent.mkdir(parents=True)
        shutil.copyfile(HERE / "briefs.json", self.briefs)
        shutil.copytree(HERE / "assets", self.briefs.parent / "assets")
        for brief in json.loads(self.briefs.read_text())["briefs"]:
            for relative in [brief["individual"], *brief["studio"]]:
                source = REPO / relative / "SKILL.md"
                target = self.repo / relative / "SKILL.md"
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
        def git(*args):
            subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)
        git("init", "-q")
        git("add", ".")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")

    def test_actual_cli_allocation_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); ctx=root/"context.json"; out=root/"output"
            ctx.write_text(json.dumps(fixture_context(self.repo)))
            cmd=[sys.executable,"-B",str(HERE/"make-plan.py"),"--briefs",str(self.briefs),
                 "--context",str(ctx),"--repo",str(self.repo),"--seed","1703","--output",str(out)]
            p=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            public=json.loads(p.stdout); stored=json.loads((out/"private-plan.json").read_text())
            plan=stored["plan"]; self.assertEqual(public["status"],"NOT_RUN")
            self.assertEqual(stored["plan_sha256"], mod.sha(mod.canonical(plan)))
            self.assertEqual(public["plan_sha256"],stored["plan_sha256"])
            slots=plan["slots"]; self.assertEqual(len(slots),90)
            self.assertEqual(Counter(s["arm"] for s in slots),dict.fromkeys(mod.ARMS,30))
            blocks=defaultdict(list)
            for s in slots:
                blocks[s["brief_id"],s["repeat"]].append(s)
                self.assertEqual(s["status"],"NOT_RUN")
            self.assertEqual(len(blocks),30)
            ids={x["blind_id"]:x for x in slots}
            for block in blocks.values(): self.assertEqual({x["arm"] for x in block},set(mod.ARMS))
            observed=defaultdict(set)
            for k in (1,2):
                r=json.loads((out/f"reviewer-{k}-schedule.json").read_text())
                self.assertEqual(len(r["comparisons"]),90)
                for p in r["comparisons"]:
                    self.assertNotIn("arm",p)
                    l,rr=ids[p["left_id"]],ids[p["right_id"]]
                    self.assertEqual((p["brief_id"],p["repeat"]),(l["brief_id"],l["repeat"]))
                    self.assertEqual((p["brief_id"],p["repeat"]),(rr["brief_id"],rr["repeat"]))
                    self.assertNotEqual(l["arm"],rr["arm"])
                    observed[p["reviewer_id"],p["brief_id"],p["repeat"]].add(frozenset((l["arm"],rr["arm"])))
            self.assertEqual(len(observed),60)
            wanted={frozenset(p) for p in itertools.combinations(mod.ARMS,2)}
            self.assertTrue(all(pairs==wanted for pairs in observed.values()))
            old=(out/"private-plan.json").read_bytes()
            again=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(again.returncode,0)
            self.assertEqual((out/"private-plan.json").read_bytes(),old)

    def test_context_rejects_incomplete_or_changed_boundaries(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"ctx.json"
            for k,v in (("repository_commit","0"*40),("model","REQUIRED_MODEL"),
                        ("harness",""),("max_model_tokens",True),("max_wall_seconds",0),
                        ("reviewer_ids",["same","same"]),("network","enabled"),("external_calls","allowed"),
                        ("spend_authorized",True),("model_seed_support","unverified")):
                with self.subTest(key=k):
                    context=fixture_context(self.repo);context[k]=v;path.write_text(json.dumps(context))
                    with self.assertRaises(ValueError):mod.plan(self.briefs,path,self.repo,1703)
            context=fixture_context(self.repo);context.pop("model");path.write_text(json.dumps(context))
            with self.assertRaises(ValueError):mod.plan(self.briefs,path,self.repo,1703)

    def test_rejects_uncommitted_evidence_input(self):
        context = Path(self.temp.name) / "ctx.json"
        context.write_text(json.dumps(fixture_context(self.repo)))
        package = json.loads(self.briefs.read_text())
        asset = self.briefs.parent / "assets/pacebook-01.svg"
        skill = self.repo / package["briefs"][0]["individual"] / "SKILL.md"
        for path in (self.briefs, asset, skill):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                try:
                    with self.assertRaises(ValueError):
                        mod.plan(self.briefs, context, self.repo, 1703)
                finally:
                    path.write_bytes(original)
        for path in (self.briefs, asset, skill):
            original = path.read_bytes()
            relative = path.relative_to(self.repo).as_posix()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True)
            git("update-index", "--assume-unchanged", relative)
            path.write_bytes(original + b"\n")
            try:
                self.assertEqual(git("status", "--porcelain"), "")
                with self.assertRaisesRegex(ValueError, "input bytes differ"):
                    mod.plan(self.briefs, context, self.repo, 1703)
            finally:
                path.write_bytes(original)
                git("update-index", "--no-assume-unchanged", relative)
        self.assertEqual(mod.plan(self.briefs, context, self.repo, 1703)[0]["status"], "NOT_RUN")

if __name__=="__main__":
    unittest.main()
