"""Frozen synthetic owner-review manifests; no production, device or visual-quality claims."""
import base64
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/design/artifact-preflight/scripts/check_owner_review.py"
A = "a" * 40
B = "b" * 40
C = "c" * 40
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aPuoAAAAASUVORK5CYII=")


def h(raw):
    return hashlib.sha256(raw).hexdigest()


def frozen(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()


def request(i, title, kind="visual", compare=False, detail=False, boundary="local"):
    return {"id": f"r{i}", "number": i, "title": title, "ask": f"Review {title}",
            "kind": kind, "compare": compare, "detail": detail, "required_boundary": boundary,
            "capture_targets": [{"surface": "/demo", "steps": "Open sample", "viewport": "390×844",
                                 "type": "screenshot"}] if kind == "visual" else []}


def media(i, state, revision, crop="whole", whole=None):
    row = {"id": i, "src": "synthetic.png", "sha256": h(PNG), "type": "screenshot",
           "state": state, "representation": "actual", "revision": revision, "boundary": "local",
           "surface": "/demo", "steps": "Open sample", "viewport": "390×844", "crop": crop,
           "observed": "Synthetic fixture declaration, not product capture."}
    if whole:
        row["whole_id"] = whole
    return row


def item(ask, status, **kw):
    return dict({k: ask[k] for k in ("id", "number", "title", "ask")},
                status=status, now="Synthetic observed result", note="", limits=[], media=[], **kw)


def choice():
    return {"question": "Keep this?", "options": ["Keep", "Revert"], "recommendation": "Keep", "state": "pending"}


class OwnerReviewBoard(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.p = Path(self.temp.name)
        (self.p / "synthetic.png").write_bytes(PNG)
        self.plan = {"version": 1, "review_id": "fixture", "project": "Example <safe>", "baseline": A,
                     "head": B, "author": "author", "audience": "private-owner",
                     "requests": [request(2, "Visual change", compare=True, detail=True),
                                  request(3, "Nonvisual check", kind="nonvisual"),
                                  request(4, "Unfinished"), request(5, "Different approach")]}
        v, n, u, d = self.plan["requests"]
        visual = item(v, "done")
        visual["media"] = [media("before", "before", A), media("after", "after", B),
                           media("before-detail", "before", A, "label", "before"),
                           media("after-detail", "after", B, "label", "after")]
        nonvisual = item(n, "done")
        nonvisual["proof"] = {"revision": B, "boundary": "local", "ref": "fixture receipt", "observed": "Measured synthetic test passed"}
        unfinished = item(u, "not-done")
        unfinished.update(note="Not run", limits=["No hosted evidence"])
        differs = item(d, "differs")
        differs.update(note="Alternative behavior", media=[media("alternative", "after", B)],
                       decision=choice())
        extra = {"id": "extra-one", "number": 6, "title": "Additional change", "status": "extra",
                 "now": "Unrequested alternative", "note": "Proposed additional scope", "limits": ["not approved"],
                 "media": [], "decision": choice()}
        self.board = {"version": 1, "review_id": "fixture", "head": B, "plan_sha256": h(frozen(self.plan)),
                      "round": 1, "reviewer": "independent", "audience": "private-owner", "sanitized": True,
                      "limits": ["No live or physical device proof"],
                      "items": [visual, nonvisual, unfinished, differs, extra]}

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, plan=None, board=None, previous=None, expected=None, output=None):
        plan = self.plan if plan is None else plan
        board = copy.deepcopy(self.board if board is None else board)
        raw = frozen(plan)
        board["plan_sha256"] = h(raw)
        (self.p / "plan.json").write_bytes(raw)
        (self.p / "board.json").write_bytes(frozen(board))
        args = [sys.executable, str(CLI), str(self.p / "plan.json"), str(self.p / "board.json"),
                "--expected-plan-sha256", expected or h(raw), "--media-root", str(self.p)]
        if previous is not None:
            prev = frozen(previous)
            (self.p / "previous.json").write_bytes(prev)
            args += ["--previous", str(self.p / "previous.json"), "--expected-previous-sha256", h(prev)]
        if output:
            args += ["--output", str(self.p / output)]
        return subprocess.run(args, text=True, capture_output=True)

    def test_positive_and_private_render(self):
        r = self.run_cli(output="review.html")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = (self.p / "review.html").read_text()
        self.assertLess(out.index("Owner decisions"), out.index("Requested and additional work"))
        for row in ("2. Visual change", "3. Nonvisual check", "4. Unfinished", "5. Different approach", "6. Additional change",
                    "No hosted evidence", "No live or physical device proof", "Example &lt;safe&gt;", "before · actual · local"):
            self.assertIn(row, out)
        self.assertNotIn("http://", out)
        self.assertNotIn("https://", out)
        self.assertNotEqual(self.run_cli(output="review.html").returncode, 0)

    def test_coverage_and_status_fail_closed(self):
        for name, mutate in {
            "omitted": lambda b: b["items"].pop(2),
            "duplicated": lambda b: b["items"].append(copy.deepcopy(b["items"][0])),
            "renumbered": lambda b: b["items"][0].update(number=99),
            "wrong_ask": lambda b: b["items"][0].update(ask="different request"),
            "unrequested_as_done": lambda b: b["items"][-1].update(status="done"),
            "missing_reason": lambda b: b["items"][2].update(note=""),
            "missing_limits": lambda b: b["items"][2].update(limits=[]),
            "missing_choice": lambda b: b["items"][3].pop("decision"),
            "replayed_approval": lambda b: b["items"][3]["decision"].update(state="approved"),
            "duplicate_choice": lambda b: b["items"][3]["decision"].update(options=["Keep", "Keep"]),
        }.items():
            with self.subTest(name=name):
                b = copy.deepcopy(self.board)
                mutate(b)
                self.assertNotEqual(self.run_cli(board=b).returncode, 0)

    def test_real_capture_boundaries_and_comparisons(self):
        for name, mutate in {
            "missing_before": lambda b: b["items"][0]["media"].pop(0),
            "different_steps": lambda b: b["items"][0]["media"][1].update(steps="Other flow"),
            "different_crop": lambda b: b["items"][0]["media"][3].update(crop="other"),
            "different_size": lambda b: b["items"][0]["media"][1].update(viewport="1440×900"),
            "missing_detail": lambda b: b["items"][0]["media"].__setitem__(slice(2, 4), []),
            "detail_without_whole": lambda b: b["items"][0]["media"][3].pop("whole_id"),
            "mock_as_actual": lambda b: b["items"][0]["media"][1].update(representation="concept", boundary="proposed"),
            "wrong_revision": lambda b: b["items"][0]["media"][1].update(revision=A),
            "wrong_boundary": lambda b: b["items"][1]["proof"].update(boundary="live"),
            "wrong_proof": lambda b: b["items"][1]["proof"].update(revision=A),
            "differs_with_no_proof": lambda b: b["items"][3].update(media=[]),
        }.items():
            with self.subTest(name=name):
                b = copy.deepcopy(self.board)
                mutate(b)
                self.assertNotEqual(self.run_cli(board=b).returncode, 0)

    def test_frozen_capture_target_cannot_disappear(self):
        plan = copy.deepcopy(self.plan)
        plan["requests"][0]["capture_targets"].append(
            {"surface": "/demo", "steps": "Open sample", "viewport": "1440×900", "type": "screenshot"})
        self.assertNotEqual(self.run_cli(plan=plan).returncode, 0)

    def test_different_capture_boundary_requires_disclosure(self):
        b = copy.deepcopy(self.board)
        for m in b["items"][0]["media"]:
            if m["state"] == "before":
                m["boundary"] = "live"
        self.assertNotEqual(self.run_cli(board=b).returncode, 0)
        b["items"][0]["limits"] = ["Baseline live; after local, not production proof."]
        self.assertEqual(self.run_cli(board=b).returncode, 0)

    def test_positive_partial_concept_labeled_not_proof(self):
        b = copy.deepcopy(self.board)
        m = media("proposed", "after", B)
        m.update(representation="concept", boundary="proposed")
        b["items"][2].update(status="partial", media=[m], limits=["Concept only; actual output unavailable"])
        r = self.run_cli(board=b, output="concept.html")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("after · concept · proposed", (self.p / "concept.html").read_text())

    def test_privacy_pin_and_media_paths(self):
        for name, mutate in {
            "public": lambda b: b.update(audience="public"),
            "not_sanitized": lambda b: b.update(sanitized=False),
            "same_reviewer": lambda b: b.update(reviewer="AUTHOR"),
            "outside": lambda b: b["items"][0]["media"][0].update(src="../synthetic.png"),
            "remote": lambda b: b["items"][0]["media"][0].update(src="https://example.invalid/synthetic.png"),
            "encoded_path": lambda b: b["items"][0]["media"][0].update(src="%2e%2e/synthetic.png"),
            "wrong_hash": lambda b: b["items"][0]["media"][0].update(sha256="f" * 64),
        }.items():
            with self.subTest(name=name):
                b = copy.deepcopy(self.board)
                mutate(b)
                self.assertNotEqual(self.run_cli(board=b).returncode, 0)
        self.assertNotEqual(self.run_cli(expected="f" * 64).returncode, 0)
        b = copy.deepcopy(self.board)
        (self.p / "alias.png").symlink_to(self.p / "synthetic.png")
        b["items"][0]["media"][0]["src"] = "alias.png"
        self.assertNotEqual(self.run_cli(board=b).returncode, 0)

    def test_stable_round_and_fresh_choice(self):
        prev = copy.deepcopy(self.board)
        plan = copy.deepcopy(self.plan)
        plan["head"] = C
        plan["baseline"] = B
        plan["requests"].append(request(7, "New request", kind="nonvisual"))
        b = copy.deepcopy(self.board)
        b.update(round=2, head=C, previous_sha256=h(frozen(prev)))
        for i in b["items"]:
            for m in i["media"]:
                m["revision"] = B if m["state"] == "before" else C
            if i.get("proof"):
                i["proof"]["revision"] = C
        added = item(plan["requests"][-1], "not-done")
        added.update(note="Pending", limits=["No exact proof"])
        b["items"].append(added)
        r = self.run_cli(plan=plan, board=b, previous=prev)
        self.assertEqual(r.returncode, 0, r.stderr)
        for name, mutate in {
            "wrong_predecessor": lambda same: same.update(previous_sha256="f" * 64),
            "skipped_round": lambda same: same.update(round=3),
            "old_extra_omitted": lambda same: same["items"].pop(4),
            "old_item_rewritten": lambda same: same["items"][4].update(title="Replaced"),
            "stale_approval": lambda same: same["items"][4]["decision"].update(state="approved"),
        }.items():
            with self.subTest(name=name):
                changed = copy.deepcopy(b)
                mutate(changed)
                self.assertNotEqual(self.run_cli(plan=plan, board=changed, previous=prev).returncode, 0)


if __name__ == "__main__":
    unittest.main()
