#!/usr/bin/env python3
"""Validate and optionally render a private owner-review board. No visual/release proof."""
import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path

STATUSES = {"done", "differs", "partial", "not-done", "extra"}
BOUNDARIES = {"local", "simulator", "device", "hosted", "live", "synthetic"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
REVISION = re.compile(r"(?:sha256:)?[0-9a-f]{64}\Z|[0-9a-f]{40}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
STILL = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO = {".mp4", ".webm"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value):
    return isinstance(value, list) and all(text(v) for v in value)


def unique_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path, expected=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if expected is not None:
        require(SHA.fullmatch(expected) and digest == expected,
                f"pinned digest mismatch: {path.name}")
    data = json.loads(raw, object_pairs_hook=unique_json_pairs)
    require(isinstance(data, dict), f"{path.name} must be an object")
    return data, digest


def number(value):
    return type(value) is int and value > 0


def stable_fields(row, keys):
    return tuple(row.get(k) for k in keys)


def media_file(src, root, typ, digest):
    require(text(src) and "\\" not in src and not src.startswith("/")
            and ":" not in src and "?" not in src and "#" not in src,
            "media src must be a relative local file")
    parts = src.split("/")
    require(all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", p) for p in parts),
            "invalid local media path (use safe ASCII filenames)")
    cur = root
    for p in parts:
        cur = cur / p
        require(not cur.is_symlink(), "media symlinks are not allowed")
    require(cur.resolve().is_relative_to(root) and cur.is_file(), "media outside root or missing")
    require(cur.suffix.lower() in (STILL if typ == "screenshot" else VIDEO),
            "media extension does not match capture type")
    require(text(digest) and SHA.fullmatch(digest), "invalid media digest")
    with cur.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(actual == digest, "media digest mismatch")


def validate(plan, board, plan_sha, root, previous=None, previous_sha=None):
    require(all(isinstance(x, dict) for x in (plan, board)), "invalid plan or board")
    require(type(plan.get("version")) is int and type(board.get("version")) is int
            and plan["version"] == board["version"] == 1, "version must be 1")
    require(text(plan.get("review_id")) and ID.fullmatch(plan["review_id"])
            and board.get("review_id") == plan["review_id"], "review ID mismatch")
    require(text(plan.get("project")) and text(plan.get("author")), "project and author required")
    for key in ("baseline", "head"):
        require(text(plan.get(key)) and REVISION.fullmatch(plan[key]), f"{key} must be immutable digest")
    require(board.get("head") == plan["head"] and board.get("plan_sha256") == plan_sha,
            "board does not match exact pinned revision/plan")
    require(plan.get("audience") == board.get("audience") == "private-owner" and board.get("sanitized") is True,
            "private owner and sanitized material are required")
    require(text(board.get("reviewer")) and board["reviewer"].strip().casefold()
            != plan["author"].strip().casefold(), "fresh reviewer required")
    require(strings(board.get("limits")), "explicit board limits list required")
    round_number = board.get("round")
    require(number(round_number), "round must be a positive integer")
    require(isinstance(plan.get("requests"), list) and plan["requests"], "no frozen requests")
    asks = {}
    ask_numbers = set()
    for ask in plan["requests"]:
        require(isinstance(ask, dict), "request must be an object")
        aid = ask.get("id")
        require(text(aid) and ID.fullmatch(aid) and aid not in asks, "invalid or duplicate request ID")
        require(number(ask.get("number")) and ask["number"] not in ask_numbers, "invalid or duplicate number")
        require(text(ask.get("title")) and text(ask.get("ask")), "request title and ask required")
        require(ask.get("kind") in {"visual", "nonvisual"}, "unknown request kind")
        require(type(ask.get("compare")) is bool and type(ask.get("detail")) is bool,
                "comparison and detail flags must be explicit")
        require(ask["kind"] == "visual" or not (ask["compare"] or ask["detail"]),
                "nonvisual request cannot demand visual pairing")
        require(ask.get("required_boundary") in BOUNDARIES, "required evidence boundary missing")
        targets = ask.get("capture_targets")
        require(isinstance(targets, list), "capture_targets list required")
        if ask["kind"] == "visual":
            require(targets, "visual request requires named capture targets")
        else:
            require(not targets, "nonvisual request must not specify captures")
        target_keys = set()
        for target in targets:
            require(isinstance(target, dict) and all(text(target.get(k)) for k in ("surface", "steps", "viewport"))
                    and target.get("type") in {"screenshot", "recording"},
                    "invalid frozen capture target")
            tup = stable_fields(target, ("surface", "steps", "viewport", "type"))
            require(tup not in target_keys, "duplicate frozen capture target")
            target_keys.add(tup)
        asks[aid] = ask
        ask_numbers.add(ask["number"])

    require(isinstance(board.get("items"), list), "items list missing")
    items = {}
    numbers = set()
    for item in board["items"]:
        require(isinstance(item, dict), "item must be an object")
        iid = item.get("id")
        require(text(iid) and ID.fullmatch(iid) and iid not in items, "invalid or duplicate item ID")
        require(number(item.get("number")) and item["number"] not in numbers, "invalid or duplicate item number")
        require(text(item.get("title")) and text(item.get("now")), "title and observed description required")
        st = item.get("status")
        require(st in STATUSES, "invalid status")
        ask = asks.get(iid)
        if ask:
            require(st != "extra" and stable_fields(item, ("number", "title", "ask"))
                    == stable_fields(ask, ("number", "title", "ask")), "request identity/number/title mismatch")
        elif previous and iid in {v.get("id") for v in previous.get("items", [])}:
            require(st == "extra" and item.get("ask") is None, "prior extra cannot become a different request")
        else:
            require(st == "extra" and item.get("ask") is None and item["number"] > max(ask_numbers),
                    "unrequested work must be a numbered extra at the end")
        require(st == "done" or text(item.get("note")), "non-done status requires reason")
        require(strings(item.get("limits")), "item limits list required")
        if st in {"partial", "not-done"}:
            require(item["limits"], "partial/not-done item requires explicit limitation")
        dec = item.get("decision")
        if st in {"differs", "extra"}:
            require(isinstance(dec, dict), "different/extra work requires pending owner decision")
        if dec is not None:
            require(isinstance(dec, dict) and dec.get("state") == "pending"
                    and text(dec.get("question")), "decisions must be current and pending")
            opts = dec.get("options")
            require(strings(opts) and 2 <= len(opts) <= 4 and len(set(opts)) == len(opts),
                    "decision requires two to four distinct options")
            require("recommendation" not in dec or dec["recommendation"] in opts,
                    "recommendation must be a current choice")
        proof = item.get("proof")
        if proof is not None:
            require(isinstance(proof, dict) and proof.get("revision") == plan["head"]
                    and proof.get("boundary") in BOUNDARIES
                    and text(proof.get("ref")) and text(proof.get("observed")),
                    "nonvisual proof must bind exact head and observed boundary")
        require(isinstance(item.get("media"), list), "media must be a list")
        captures = {}
        for m in item["media"]:
            require(isinstance(m, dict), "media entry must be an object")
            mid = m.get("id")
            require(text(mid) and ID.fullmatch(mid) and mid not in captures, "invalid or duplicate capture ID")
            require(m.get("type") in {"screenshot", "recording"} and m.get("state") in {"before", "after"},
                    "capture type/state invalid")
            mode = m.get("representation")
            require(mode in {"actual", "concept"}, "capture representation must be explicit")
            if mode == "actual":
                revision = plan["baseline"] if m["state"] == "before" else plan["head"]
                require(m.get("revision") == revision and m.get("boundary") in BOUNDARIES,
                        "actual capture revision/boundary mismatch")
            else:
                require(m.get("revision") == plan["head"] and m.get("boundary") == "proposed",
                        "concept must be labeled proposed and bound to candidate")
            require(all(text(m.get(key)) for key in ("surface", "steps", "viewport", "crop", "observed")),
                    "capture requires actual surface, steps, size/crop and observation")
            media_file(m.get("src"), root, m["type"], m.get("sha256"))
            captures[mid] = m

        actual = [m for m in captures.values() if m["representation"] == "actual"]
        key = ("state", "representation", "revision", "boundary", "surface", "steps", "viewport", "type")
        for m in captures.values():
            if m["crop"] != "whole":
                whole = captures.get(m.get("whole_id"))
                require(whole and whole["crop"] == "whole" and stable_fields(whole, key) == stable_fields(m, key),
                        "detail capture requires matching whole view")
        if st in {"done", "differs"} and ask:
            boundary = ask["required_boundary"]
            if ask["kind"] == "nonvisual":
                require(proof is not None and proof["boundary"] == boundary,
                        "done/differs nonvisual item needs observed exact-boundary proof")
            else:
                after = [m for m in actual if m["state"] == "after" and m["boundary"] == boundary]
                require(after and any(m["crop"] == "whole" for m in after),
                        "done/differs visual item requires actual after whole capture at requested boundary")
                require(not any(m["representation"] == "concept" and m["state"] == "after"
                                for m in captures.values()),
                        "concept cannot be represented as done/differs")
                target_fields = ("surface", "steps", "viewport", "type")
                for target in ask["capture_targets"]:
                    matching_after = [m for m in after
                                      if stable_fields(m, target_fields) == stable_fields(target, target_fields)]
                    require(any(m["crop"] == "whole" for m in matching_after),
                            "frozen capture target missing actual after whole view")
                    if ask["detail"]:
                        require(any(m["crop"] != "whole" for m in matching_after), "required detail capture missing")
                if ask["compare"]:
                    before = [m for m in actual if m["state"] == "before"]
                    comparison = ("surface", "steps", "viewport", "crop", "type")
                    for m in after:
                        matching = [b for b in before if stable_fields(b, comparison) == stable_fields(m, comparison)]
                        require(matching, "missing same-step, size and crop before/after")
                        if not any(b["boundary"] == m["boundary"] for b in matching):
                            require(item["limits"], "different before/after boundaries need explicit limit")
        items[iid] = item
        numbers.add(item["number"])
    require(set(asks) <= set(items), "missing frozen request item(s)")

    if round_number == 1:
        require(previous is None and previous_sha is None and "previous_sha256" not in board,
                "first round has no predecessor")
    else:
        require(isinstance(previous, dict) and text(previous_sha) and board.get("previous_sha256") == previous_sha,
                "later round requires independently pinned prior board")
        require(previous.get("review_id") == board["review_id"] and previous.get("round") == round_number - 1,
                "prior board identity or round mismatch")
        old = previous.get("items")
        require(isinstance(old, list) and old and all(isinstance(v, dict) for v in old), "invalid prior items")
        old_ids = [v.get("id") for v in old]
        require(all(text(v) for v in old_ids) and len(set(old_ids)) == len(old_ids)
                and all(number(v.get("number")) for v in old)
                and len({v["number"] for v in old}) == len(old), "invalid prior item identities")
        max_old = max(v["number"] for v in old)
        for v in old:
            curr = items.get(v["id"])
            require(curr is not None and stable_fields(curr, ("number", "title", "ask"))
                    == stable_fields(v, ("number", "title", "ask")), "prior item missing or renumbered/rewritten")
        require(all(i["id"] in old_ids or i["number"] > max_old for i in items.values()),
                "new requests/extras must append without reusing old numbers")
    return sorted(items.values(), key=lambda v: v["number"])


def render(plan, board, items):
    esc = lambda value: html.escape(str(value), quote=True)
    pieces = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
              '<title>Private owner review</title><style>body{margin:0 auto;padding:24px;max-width:1100px;color:#18343d;background:#f6f8f8;font:16px system-ui,sans-serif}h1,h2,h3{line-height:1.2}article,section{background:white;border:1px solid #b6c7c9;padding:16px;margin:14px 0}figure{margin:14px 0}img,video{display:block;max-width:100%;height:auto}figcaption,small{overflow-wrap:anywhere}strong{font-weight:700}code{overflow-wrap:anywhere} .hold{border-left:4px solid #986400} @media(min-width:800px){.media{display:grid;grid-template-columns:1fr 1fr;gap:12px}}</style>',
              f'<header><p>Private owner review · round {board["round"]}</p><h1>{esc(plan["project"])}</h1><p>Baseline <code>{esc(plan["baseline"])}</code><br>Candidate <code>{esc(plan["head"])}</code></p>',
              '<p>' + ' · '.join(f'{sum(i["status"] == s for i in items)} {esc(s)}' for s in sorted(STATUSES)) + '</p></header>',
              '<section class="hold"><h2>Owner decisions — pending</h2>']
    decisions = [i for i in items if i.get("decision")]
    if not decisions:
        pieces.append('<p>No pending choice recorded. This is not release approval.</p>')
    for i in decisions:
        d = i["decision"]
        pieces.append(f'<h3>{i["number"]}. {esc(d["question"])}</h3><ol>')
        pieces.extend(f'<li>{esc(o)}</li>' for o in d["options"])
        pieces.append('</ol>')
        if d.get("recommendation"):
            pieces.append(f'<p>Recommendation: {esc(d["recommendation"])}</p>')
    pieces.append('</section><main><h2>Requested and additional work</h2>')
    for i in items:
        pieces.append(f'<article><h3>{i["number"]}. {esc(i["title"])} — {esc(i["status"])}</h3>')
        if i.get("ask"):
            pieces.append(f'<p><strong>Asked:</strong> {esc(i["ask"])}</p>')
        pieces.append(f'<p><strong>Now:</strong> {esc(i["now"])}</p>')
        if i.get("note"):
            pieces.append(f'<p><strong>Reason:</strong> {esc(i["note"])}</p>')
        if i.get("proof"):
            p = i["proof"]
            pieces.append(f'<p><strong>Evidence ({esc(p["boundary"])}):</strong> {esc(p["observed"])} · {esc(p["ref"])}</p>')
        pieces.append('<div class="media">')
        for m in i["media"]:
            label = f'{m["state"]} · {m["representation"]} · {m["boundary"]} · {m["viewport"]} · {m["crop"]}'
            pieces.append(f'<figure><figcaption><strong>{esc(label)}</strong><br>{esc(m["surface"])} · {esc(m["steps"])}<br>{esc(m["observed"])}</figcaption>')
            src = esc(m["src"])
            if m["type"] == "screenshot":
                pieces.append(f'<img src="{src}" alt="{esc(m["observed"])}" loading="lazy">')
            else:
                pieces.append(f'<video src="{src}" controls preload="metadata" aria-label="{esc(label)}"></video>')
            pieces.append('</figure>')
        pieces.append('</div>')
        for limit in i["limits"]:
            pieces.append(f'<p class="hold">Limit: {esc(limit)}</p>')
        pieces.append('</article>')
    pieces.append('</main><section><h2>Verification boundaries</h2>')
    if not board["limits"]:
        pieces.append('<p>No additional limitation declared; this is not independent release proof.</p>')
    for limit in board["limits"]:
        pieces.append(f'<p>{esc(limit)}</p>')
    pieces.append('<p>Manifest checks do not verify pixels, identities, privacy, accessibility or release authority. Respond by item number in the authorized private conversation.</p></section></html>')
    return "\n".join(pieces)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("board", type=Path)
    parser.add_argument("--expected-plan-sha256", required=True)
    parser.add_argument("--media-root", type=Path, required=True)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--expected-previous-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        root = args.media_root.resolve(strict=True)
        require(root.is_dir(), "media root must be a private directory")
        review_repo = Path(__file__).resolve().parents[4]
        require(not root.is_relative_to(review_repo), "private media root must be outside the skills repository")
        plan, digest = load(args.plan, args.expected_plan_sha256)
        board, _ = load(args.board)
        prev = prevsha = None
        require(bool(args.previous) == bool(args.expected_previous_sha256), "provide both previous and pinned digest")
        if args.previous:
            prev, prevsha = load(args.previous, args.expected_previous_sha256)
        items = validate(plan, board, digest, root, prev, prevsha)
        if args.output:
            target = args.output
            require(target.parent.resolve() == root and target.suffix.lower() == ".html"
                    and not target.is_symlink(), "HTML output must be directly inside private media root")
            require(not target.exists(), "refusing to overwrite existing review output; use a new round filename")
            target.write_text(render(plan, board, items), encoding="utf-8")
        print(f"PASS manifest coverage: {len(items)} items; no visual proof or release authority")
        return 0
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
