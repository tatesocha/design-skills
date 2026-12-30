#!/usr/bin/env python3
"""Create a private, unrun, three-arm design experiment plan; never runs a model."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import secrets
import subprocess

ARMS = ("base", "individual", "studio")
CONTEXT_FIELDS = {"schema", "repository_commit", "model", "harness", "runtime", "browser",
                  "max_model_tokens", "max_agent_turns", "max_tool_calls", "max_wall_seconds",
                  "token_accounting", "model_seed_support", "reviewer_ids", "artifact_tools",
                  "network", "external_calls", "spend_authorized"}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def read(path):
    def pairs(items):
        obj = {}
        for k, v in items:
            require(k not in obj, "duplicate JSON key")
            obj[k] = v
        return obj
    return json.loads(path.read_bytes(), object_pairs_hook=pairs)

def meaningful(value):
    return isinstance(value, str) and bool(value.strip()) and not value.startswith("REQUIRED_")

def plan(briefs_path, context_path, repo, seed):
    briefs_path = briefs_path.resolve()
    require(briefs_path.is_relative_to(repo.resolve()), "briefs must be inside pinned source repository")
    source = briefs_path.read_bytes()
    package = read(briefs_path)
    context = read(context_path)
    require(type(context) is dict and set(context) == CONTEXT_FIELDS and
            context["schema"] == "design-benchmark-context-v1", "context schema mismatch")
    require(re.fullmatch(r"[0-9a-f]{40}", str(context["repository_commit"])) is not None,
            "exact repository commit required")
    for k in ("model", "harness", "runtime", "browser", "token_accounting", "artifact_tools"):
        require(meaningful(context[k]), k + " must be filled")
    for k in ("max_model_tokens", "max_agent_turns", "max_tool_calls", "max_wall_seconds"):
        require(type(context[k]) is int and context[k] > 0, k + " must be a positive integer cap")
    require(context["model_seed_support"] in ("supported", "unsupported"), "declare seed support")
    reviewers = context["reviewer_ids"]
    require(type(reviewers) is list and len(reviewers) == 2 and all(map(meaningful, reviewers)) and
            reviewers[0] != reviewers[1], "two distinct reviewer pseudonyms required")
    require(context["network"] == "disabled" and context["external_calls"] == "none" and
            context["spend_authorized"] is False, "offline and no-spend constraints required")
    actual = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    require(actual == context["repository_commit"], "source checkout differs from pinned commit")
    status = subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=all"], text=True)
    require(not status.strip(), "source checkout is not clean; use exact pinned commit")
    def pinned(path):
        real = path.resolve()
        require(real.is_relative_to(repo.resolve()), "input not inside pinned repository")
        relative = real.relative_to(repo.resolve()).as_posix()
        try:
            tracked = subprocess.check_output(["git", "-C", str(repo), "show", f"{actual}:{relative}"], stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError as exc:
            raise ValueError("input not tracked by pinned commit") from exc
        require(tracked == real.read_bytes(), "input bytes differ from pinned source")
        return tracked
    require(source == pinned(briefs_path), "briefs differ from pinned source")
    require(package.get("schema") == "design-benchmark-briefs-v1" and package.get("status") == "not_run",
            "brief schema/status mismatch")
    briefs = package["briefs"]
    require(type(briefs) is list and len(briefs) == 10 and
            {b["id"] for b in briefs} == {f"B{i:02}" for i in range(1, 11)}, "ten frozen brief IDs required")
    refs = {}
    for b in briefs:
        require(len(b["checks"]) == 5 and all(map(meaningful, b["checks"])), "five checks per brief required")
        require(type(b["studio"]) is list and len(b["studio"]) >= 2 and len(set(b["studio"])) == len(b["studio"]),
                "Studio routing must name distinct registered skills")
        for relative in [b["individual"], *b["studio"]]:
            require(isinstance(relative, str) and relative.startswith("skills/") and
                    ".." not in Path(relative).parts, "invalid local skill path")
            path = (repo / relative / "SKILL.md").resolve()
            require(path.is_relative_to(repo) and path.is_file(), "missing pinned skill " + relative)
            refs[relative + "/SKILL.md"] = sha(pinned(path))
    asset_dir = briefs_path.parent / "assets"
    assets = {f"assets/pacebook-0{i}.svg": sha(pinned(asset_dir / f"pacebook-0{i}.svg"))
              for i in range(1, 4)}
    # Private allocation IDs are deliberately independent of the public order seed.
    rng = random.Random(seed)
    blocks = list(itertools.product(sorted(b["id"] for b in briefs), range(1, 4)))
    rng.shuffle(blocks)
    slots, pair_rows = [], []
    for bid, rep in blocks:
        order = list(ARMS)
        rng.shuffle(order)
        by_arm = {}
        for arm in order:
            opaque = secrets.token_hex(12)
            by_arm[arm] = opaque
            slots.append({"blind_id": opaque, "brief_id": bid, "repeat": rep, "arm": arm,
                          "allocation_index": len(slots) + 1, "status": "NOT_RUN"})
        for a, b in itertools.combinations(ARMS, 2):
            pair_id = secrets.token_hex(12)
            for reviewer in reviewers:
                lr = [by_arm[a], by_arm[b]]
                rng.shuffle(lr)
                pair_rows.append({"pair_id": pair_id, "brief_id": bid, "repeat": rep,
                                  "reviewer_id": reviewer, "left_id": lr[0], "right_id": lr[1]})
    rng.shuffle(pair_rows)
    require(len(slots) == 90 and len({s["blind_id"] for s in slots}) == 90 and
            len(pair_rows) == 180 and len({(p["reviewer_id"], p["pair_id"]) for p in pair_rows}) == 180,
            "plan allocation mismatch")
    full = {"schema": "design-benchmark-plan-v1", "status": "NOT_RUN", "context": context,
            "allocation_seed": seed, "briefs_sha256": sha(source), "asset_sha256": assets,
            "registered_skill_entry_sha256": refs, "slots": slots, "pair_schedule": pair_rows,
            "expected_slots": 90, "expected_pairs": 90, "expected_human_judgments": 180}
    return full, sha(canonical(full))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--briefs", required=True, type=Path)
    p.add_argument("--context", required=True, type=Path)
    p.add_argument("--repo", default=Path.cwd(), type=Path)
    p.add_argument("--seed", required=True, type=int)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    repo, out = args.repo.resolve(), args.output.resolve()
    require(not out.is_relative_to(repo), "private results must be outside source repository")
    require(not out.exists(), "fresh output directory required; will not overwrite results")
    full, digest = plan(args.briefs.resolve(), args.context.resolve(), repo, args.seed)
    out.mkdir(mode=0o700, parents=False)
    (out / "private-plan.json").write_text(json.dumps({"plan_sha256": digest, "plan": full}, indent=2) + "\n")
    for reviewer in full["context"]["reviewer_ids"]:
        # The filename is a neutral index, not an unsanitized user-supplied identifier.
        index = full["context"]["reviewer_ids"].index(reviewer) + 1
        blind = {"schema": "design-benchmark-reviewer-schedule-v1", "plan_sha256": digest,
                 "status": "NOT_RUN", "comparisons": [x for x in full["pair_schedule"] if x["reviewer_id"] == reviewer]}
        (out / f"reviewer-{index}-schedule.json").write_text(json.dumps(blind, indent=2) + "\n")
    print(json.dumps({"status": "NOT_RUN", "plan_sha256": digest, "slots": 90,
                      "comparisons": 90, "human_judgments": 180}))

if __name__ == "__main__":
    main()
