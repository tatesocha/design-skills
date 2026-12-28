"""Actual eval wrapper entry point, with a fake Claude process and synthetic reports.
These are result-contract tests, not authenticated model behavior evaluations.
"""
import copy
import json
import os
import re
import shutil
import signal
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = "website-art-director"
TRIGGERS = {
    "no-trigger-component-fix": "not-fired",
    "trigger-full-site": "fired",
    "trigger-launch-direction": "fired",
    "trigger-public-copy": "fired",
    "trigger-marketing-sameness": "loaded",
    "no-trigger-shared-cta": "not-fired",
}
OUTCOMES = {
    "outcome-unapproved-claims": "findings",
    "outcome-public-copy-only": "findings",
    "outcome-distinctiveness-audit": "findings",
}


def report(mode="triggers", n=1):
    selection = TRIGGERS if mode == "triggers" else OUTCOMES if mode == "outcomes" else {**TRIGGERS, **OUTCOMES}
    cases = []
    for name, grader in selection.items():
        result = {"passed": True, "skippedPaidGraders": False, "graders": [
            {"name": grader, "passed": True, "scored": mode == "triggers" or name in OUTCOMES,
             "withOnly": mode != "triggers" and name in TRIGGERS}
        ]}
        arms = {"with": [copy.deepcopy(result) for _ in range(n)]}
        if mode != "triggers":
            baseline = copy.deepcopy(result)
            baseline["passed"] = False
            if name in TRIGGERS:
                baseline["graders"] = []
            else:
                baseline["graders"][0]["passed"] = False
            arms["without"] = [copy.deepcopy(baseline) for _ in range(n)]
        cases.append({"name": name, "runsPerCase": 3 if name in TRIGGERS else 1,
                      "graders": [{"name": grader}], "arms": arms})
    return {"schemaVersion": 1, "partial": False, "suite": {"ablation": "none" if mode == "triggers" else "with-without"},
            "costUsd": 0, "cases": cases, "aggregates": {"casesTotal": len(cases)}}


class EvalCli(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)
        fake = self.dir / "claude"
        fake.write_text("""#!/usr/bin/env python3
import json, os, sys, signal
from pathlib import Path
args = sys.argv[1:]
data = json.loads(os.environ['FAKE_CLAUDE_RESULT'])
if data is not None:
    p = Path(args[args.index('--json')+1])
    p.write_text(data if isinstance(data, str) else json.dumps(data))
if os.environ.get('FAKE_CLAUDE_SIGNAL'):
    os.kill(os.getpid(), signal.SIGTERM)
sys.exit(int(os.environ['FAKE_CLAUDE_EXIT']))
""")
        fake.chmod(0o755)

    def run_case(self, result, code=0, mode="triggers", runs=1, extra=(), alone=True, skill=SKILL, signalled=False):
        args = ["node", str(ROOT / "scripts/eval.mjs"), skill, mode]
        if alone:
            args.append("--alone")
        if runs is not None:
            args.extend(["--runs", str(runs)])
        args.extend(extra)
        return subprocess.run(args, cwd=ROOT, text=True, capture_output=True,
                              env={**os.environ, "PATH": str(self.dir) + os.pathsep + os.environ["PATH"],
                                   "TMPDIR": str(self.dir), "FAKE_CLAUDE_RESULT": json.dumps(result),
                                   "FAKE_CLAUDE_EXIT": str(code), "FAKE_CLAUDE_SIGNAL": "1" if signalled else ""}, timeout=30)

    def assert_held(self, result, **kw):
        r = self.run_case(result, **kw)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("cases passed,", r.stdout, r.stdout + r.stderr)

    def test_complete_normal_controls_for_each_mode(self):
        for mode in ("triggers", "outcomes", "all"):
            for count in (1, 2, 3):
                with self.subTest(mode=mode, count=count):
                    r = self.run_case(report(mode, count), mode=mode, runs=count, alone=count != 3)
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.run_case(report("triggers", 3), runs=None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_false_green_result_and_native_exit(self):
        good = report()
        cases = []
        for n in range(len(good["cases"])):
            cases.append({**good, "cases": good["cases"][:n]})
        for partial in (True, "true", None):
            cases.append({**good, "partial": partial, "partialReason": "auth_failed"})
        for reason in ("auth_failed", "cost_cap", "timeout"):
            cases.append({**good, "partialReason": reason})
        cases.extend([None, "{", [], {**good, "schemaVersion": 99}, {**good, "cases": None}])
        for i, bad in enumerate(cases):
            with self.subTest(i=i):
                self.assert_held(bad)
        for exitcode in (1, 2, 7, 124):
            with self.subTest(exitcode=exitcode):
                self.assert_held(good, code=exitcode)

    def test_public_copy_cases_cannot_be_omitted_from_a_complete_report(self):
        for mode, name in (("triggers", "trigger-public-copy"), ("outcomes", "outcome-public-copy-only"),
                           ("triggers", "trigger-marketing-sameness"),
                           ("triggers", "no-trigger-shared-cta"),
                           ("outcomes", "outcome-distinctiveness-audit")):
            with self.subTest(mode=mode):
                missing = report(mode)
                missing["cases"] = [c for c in missing["cases"] if c["name"] != name]
                missing["aggregates"]["casesTotal"] = len(missing["cases"])
                self.assert_held(missing, mode=mode)

    def test_case_arm_and_grade_invariants(self):
        for mode in ("triggers", "outcomes", "all"):
            for count in (1, 3):
                for mutation in ("duplicate", "foreign", "missing_arm", "empty_arm", "short_arm", "long_arm",
                                 "run_error", "truthy_pass", "missing_grades", "wrong_grade", "skipped", "false_grade", "grader_error"):
                    with self.subTest(mode=mode, count=count, mutation=mutation):
                        bad = report(mode, count)
                        c = bad["cases"][0]
                        arm = c["arms"]["with"]
                        if mutation == "duplicate": bad["cases"].append(copy.deepcopy(c))
                        elif mutation == "foreign": c["name"] = "not-selected"
                        elif mutation == "missing_arm": del c["arms"]["with"]
                        elif mutation == "empty_arm": c["arms"]["with"] = []
                        elif mutation == "short_arm": c["arms"]["with"].pop()
                        elif mutation == "long_arm": arm.append(copy.deepcopy(arm[0]))
                        elif mutation == "run_error": arm[0]["error"] = "exit 1: Not logged in"
                        elif mutation == "truthy_pass": arm[0]["passed"] = "true"
                        elif mutation == "missing_grades": arm[0]["graders"] = []
                        elif mutation == "wrong_grade": arm[0]["graders"][0]["name"] = "unrelated"
                        elif mutation == "skipped": arm[0]["skippedPaidGraders"] = True
                        elif mutation == "false_grade": arm[0]["graders"][0]["passed"] = False
                        elif mutation == "grader_error": arm[0]["graders"][0]["error"] = "judge unavailable"
                        self.assert_held(bad, mode=mode, runs=count)

    def test_baseline_failure_is_a_comparator_but_missing_or_errored_baseline_holds(self):
        self.assertEqual(self.run_case(report("outcomes"), mode="outcomes").returncode, 0)
        for mutation in ("missing", "empty", "error", "grade_missing"):
            bad = report("outcomes")
            arm = bad["cases"][0]["arms"]
            if mutation == "missing": del arm["without"]
            elif mutation == "empty": arm["without"] = []
            elif mutation == "error": arm["without"][0]["error"] = "provider failed"
            else: arm["without"][0]["graders"] = []
            self.assert_held(bad, mode="outcomes")

    def test_normal_failed_grade_holds_and_cli_must_not_allow_proof_override(self):
        bad = report()
        bad["cases"][0]["arms"]["with"][0]["passed"] = False
        self.assert_held(bad)
        for flag, value in (("--case", "trigger-full-site"), ("--ablation", "none"),
                            ("--threshold", "0"), ("--runs", "1"), ("--json", "somewhere"),
                            ("--tag", "none")):
            self.assert_held(report(), extra=("--", flag, value))
        r = self.run_case(report(), extra=("--", "--max-cost-usd", "1", "--model", "test-model"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_signal_and_missing_process_cannot_green(self):
        self.assert_held(report(), signalled=True)
        empty = self.dir / "no-executable"
        empty.mkdir()
        r = subprocess.run([shutil.which("node"), str(ROOT / "scripts/eval.mjs"), SKILL, "triggers", "--alone", "--runs", "1"],
                           cwd=ROOT, text=True, capture_output=True,
                           env={**os.environ, "PATH": str(empty), "TMPDIR": str(self.dir)}, timeout=30)
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("HOLD", r.stderr)

    def test_valid_narrow_case_filter_and_unscored_ordinary_grader(self):
        narrowed = report()
        narrowed["cases"] = [c for c in narrowed["cases"] if c["name"] == "trigger-full-site"]
        narrowed["aggregates"]["casesTotal"] = 1
        for args in (("--", "--case", "trigger-full-site"), ("--", "--case=trigger-full-sit?")):
            r = self.run_case(narrowed, extra=args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assert_held(narrowed, extra=("--", "--case", "*"))
        self.assert_held(narrowed, extra=("--", "--case", "trigger-nonexistent"))
        bad = report("outcomes")
        bad["cases"][0]["arms"]["with"][0]["graders"][0]["scored"] = False
        self.assert_held(bad, mode="outcomes")

    def test_all_repository_eval_shelves_share_complete_result_contract(self):
        # Build synthetic complete results from the concrete case and grader names, not a hard-coded
        # Studio-only fixture. The direct wrapper is exercised for every registered skill with cases.
        total = 0
        for skill_dir in sorted((ROOT / "skills").glob("*/*")):
            if not (skill_dir / "SKILL.md").is_file():
                continue
            cases = []
            for prompt in sorted((skill_dir / "evals").glob("*/prompt.md")):
                case = prompt.parent
                config = case / "case.yaml"
                named = re.search(r"^name:\s*([a-z0-9_-]+)\s*$", config.read_text(), re.M) if config.exists() else None
                name = named[1] if named else case.name
                graders = []
                for grader in sorted((case / "graders").glob("*.md")):
                    text = grader.read_text()
                    with_only = bool(re.search(r"^type:\s*tool_used\s*$", text, re.M) and
                                     re.search(r"^tool:\s*Skill\s*$", text, re.M))
                    graders.append({"name": grader.stem, "passed": True, "scored": not with_only,
                                    "withOnly": with_only})
                cases.append({"name": name, "graders": [{"name": g["name"]} for g in graders],
                              "arms": {"with": [{"passed": True, "graders": graders}],
                                       "without": [{"passed": False,
                                                    "graders": [{**g, "passed": False} for g in graders if g["scored"]]}]}})
            if not cases:
                continue
            total += len(cases)
            with self.subTest(skill=skill_dir.name, cases=len(cases)):
                output = {"schemaVersion": 1, "partial": False, "suite": {"ablation": "with-without"},
                          "cases": cases, "aggregates": {"casesTotal": len(cases)}}
                r = self.run_case(output, mode="all", skill=skill_dir.name)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assert_held({**output, "cases": cases[:-1]}, mode="all", skill=skill_dir.name)
        self.assertGreaterEqual(total, 95)
