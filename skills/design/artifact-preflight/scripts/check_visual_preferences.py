#!/usr/bin/env python3
"""Offline per-brand preference recall/review. Declared structure, never design or action authority."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "visual-preferences/v1"
CONTEXT = "visual-preference-context/v1"
RECALL = "visual-preference-recall/v1"
REVIEW = "visual-preference-review/v1"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
REV = re.compile(r"(?:sha256:)?[0-9a-f]{64}\Z|[0-9a-f]{40}\Z")
FORMATS = {"web", "native", "pdf", "deck", "image", "video"}
MAX_BYTES = 1_000_000

def require(ok, message):
    if not ok: raise ValueError(message)

def string(x, where):
    require(type(x) is str and 0 < len(x) <= 2048 and x.strip() == x and all(c.isprintable() for c in x), where + ": nonblank bounded text required")
    return x

def pattern(x, p, where):
    require(type(x) is str and p.fullmatch(x), where + ": invalid identifier or digest")
    return x

def fields(row, keys, where):
    require(type(row) is dict and set(row) == set(keys.split()), where + ": missing or extra field")

def texts(x, where, nonempty=False):
    require(type(x) is list and len(x) <= 5000 and (not nonempty or x), where + ": invalid list")
    v = [string(a, where) for a in x]
    require(len(v) == len(set(v)), where + ": duplicate entry")
    return v

def choice(x, options, where):
    require(type(x) is str and x in options, where + ": invalid choice")
    return x

def pairs(pairs_):
    d = {}
    for k, v in pairs_:
        require(k not in d, "duplicate JSON key")
        d[k] = v
    return d

def no_constant(_):
    raise ValueError("nonfinite JSON constant")

def load(path, pin=None):
    raw = path.read_bytes()
    require(len(raw) <= MAX_BYTES, "input too large")
    actual = hashlib.sha256(raw).hexdigest()
    if pin is not None:
        require(pattern(pin, SHA, "expected digest") == actual, path.name + ": pinned digest mismatch")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=no_constant)
    require(type(data) is dict, path.name + ": object required")
    return data, actual

def selector(vals, known, where):
    v = texts(vals, where, True)
    require(v == ["*"] or ("*" not in v and all(x in known if known else ID.fullmatch(x) for x in v)), where + ": invalid scope")
    return set(v)

def scope(s, mode):
    fields(s, "formats surfaces project_id work_revision", "scope")
    f = selector(s["formats"], FORMATS, "formats")
    t = selector(s["surfaces"], None, "surfaces")
    if s["project_id"] != "*": pattern(s["project_id"], ID, "scope project")
    if mode == "one-off":
        require(s["project_id"] != "*", "one-off requires exact project")
        pattern(s["work_revision"], REV, "one-off work revision")
    else:
        require(s["work_revision"] is None, "durable preference cannot bind a one-off revision")
    return f, t

def narrower(a, b):
    # explicit scoped override only; wildcard applies broadly, never to other brands
    def subset(x, y):
        return y == ["*"] or x != ["*"] and set(x) <= set(y)
    if not (subset(a["formats"], b["formats"]) and subset(a["surfaces"], b["surfaces"])
            and (b["project_id"] == "*" or a["project_id"] == b["project_id"])
            and (b["work_revision"] is None or a["work_revision"] == b["work_revision"])):
        return False
    return any(set(a[k]) != set(b[k]) for k in ("formats","surfaces")) or any(a[k] != b[k] for k in ("project_id","work_revision"))

def validate_ledger(l):
    fields(l, "schema brand_id revision previous_sha256 brand_constraints_ref brand_constraints_sha256 entries", "ledger")
    require(l["schema"] == SCHEMA, "ledger schema mismatch")
    pattern(l["brand_id"], ID, "brand ID")
    require(type(l["revision"]) is int and l["revision"] > 0, "ledger revision invalid")
    if l["revision"] == 1: require(l["previous_sha256"] is None, "initial ledger has no predecessor")
    else: pattern(l["previous_sha256"], SHA, "prior ledger digest")
    string(l["brand_constraints_ref"], "brand constraints reference")
    pattern(l["brand_constraints_sha256"], SHA, "brand constraints digest")
    require(type(l["entries"]) is list and len(l["entries"]) <= 5000, "ledger entry list invalid")
    entries, inactive = {}, set()
    for row in l["entries"]:
        fields(row, "id criterion decision_scope verdict why example_ref example_sha256 source_revision owner_decision_ref scope constraint_sha256 linked_constraints general_override_refs override_ids override_reason supersedes", "entry")
        eid = pattern(row["id"], ID, "entry ID")
        require(eid not in entries, "duplicate preference ID")
        pattern(row["criterion"], ID, eid + " criterion")
        mode = choice(row["decision_scope"], {"durable", "one-off"}, eid + " decision scope")
        verdict = choice(row["verdict"], {"approved", "rejected", "retired"}, eid + " verdict")
        string(row["why"], eid + " specific reason")
        pattern(row["source_revision"], REV, eid + " source revision")
        string(row["owner_decision_ref"], eid + " owner decision reference")
        scope(row["scope"], mode)
        pattern(row["constraint_sha256"], SHA, eid + " reviewed brand constraint digest")
        texts(row["linked_constraints"], eid + " linked constraints", True)
        general = texts(row["general_override_refs"], eid + " general overrides")
        overrides = texts(row["override_ids"], eid + " scoped overrides")
        if general or overrides: string(row["override_reason"], eid + " explicit override reason")
        else: require(row["override_reason"] is None, eid + " unexpected override reason")
        prior = row["supersedes"]
        if verdict == "retired":
            require(prior is not None and row["example_ref"] is None and row["example_sha256"] is None and not general and not overrides, eid + " retirement cannot add an example or override")
        else:
            string(row["example_ref"], eid + " authorized private example reference")
            pattern(row["example_sha256"], SHA, eid + " example digest")
        if prior is not None:
            pattern(prior, ID, eid + " supersedes")
            require(prior in entries and prior not in inactive, eid + " supersedes must name earlier unsuperseded entry")
            old = entries[prior]
            require(old["verdict"] != "retired" and old["criterion"] == row["criterion"]
                    and old["decision_scope"] == mode and old["scope"] == row["scope"],
                    eid + " supersession cannot change criterion, decision class or scope")
            inactive.add(prior)
        for target in overrides:
            require(target in entries and target not in inactive and target != prior, eid + " override target missing/stale")
            old = entries[target]
            require(old["verdict"] != "retired" and old["criterion"] == row["criterion"] and narrower(row["scope"], old["scope"]),
                    eid + " scoped override must be strictly narrower, same criterion")
        entries[eid] = row
    return entries, inactive

def validate_transition(current, previous, previous_sha):
    if current["revision"] == 1:
        require(previous is None and previous_sha is None, "initial ledger cannot claim prior")
        return
    require(previous is not None and previous_sha == current["previous_sha256"], "latest ledger requires exact pinned predecessor")
    validate_ledger(previous)
    require(previous["brand_id"] == current["brand_id"] and previous["revision"] + 1 == current["revision"], "prior brand or revision mismatch")
    require(current["entries"][:len(previous["entries"])] == previous["entries"], "prior preference history rewritten or shortened")

def validate_context(c, l):
    fields(c, "schema brand_id project_id work_revision format surface author brand_constraints_sha256 task_constraints_ref task_constraints_sha256", "context")
    require(c["schema"] == CONTEXT and c["brand_id"] == l["brand_id"], "brand scope mismatch")
    pattern(c["project_id"], ID, "project ID")
    pattern(c["work_revision"], REV, "exact work revision")
    choice(c["format"], FORMATS, "format")
    pattern(c["surface"], ID, "surface")
    string(c["author"], "context author")
    require(c["brand_constraints_sha256"] == l["brand_constraints_sha256"], "current brand constraints differ; refresh ledger")
    string(c["task_constraints_ref"], "current task constraints reference")
    pattern(c["task_constraints_sha256"], SHA, "task constraints digest")

def matches(row, c):
    s = row["scope"]
    return ((s["formats"] == ["*"] or c["format"] in s["formats"])
            and (s["surfaces"] == ["*"] or c["surface"] in s["surfaces"])
            and (s["project_id"] == "*" or c["project_id"] == s["project_id"])
            and (s["work_revision"] is None or s["work_revision"] == c["work_revision"]))

def recall(l, c, ledger_sha, context_sha):
    entries, inactive = validate_ledger(l)
    validate_context(c, l)
    applicable = {eid: row for eid, row in entries.items() if eid not in inactive and row["verdict"] != "retired" and matches(row, c)}
    for eid,row in applicable.items():
        require(row["constraint_sha256"] == l["brand_constraints_sha256"], eid + " existing preference uses older brand constraints; explicit revalidation needed")
    suppressed = {}
    for eid,row in applicable.items():
        for target in row["override_ids"]:
            require(target in applicable, eid + " applicable override target superseded, retired or not in current scope; revalidate")
            require(target not in suppressed, "ambiguous multiple scoped overrides; resolve explicitly")
            suppressed[target] = eid
    require(not (set(suppressed) & set(suppressed.values())), "nested scoped override ambiguous; resolve explicitly")
    chosen = [row for eid,row in applicable.items() if eid not in suppressed]
    exact_examples = {}
    for row in chosen:
        key = (row["criterion"], row["example_sha256"])
        require(key not in exact_examples or exact_examples[key] == row["verdict"], "same applicable criterion/example has conflicting approved and rejected verdicts; resolve explicitly")
        exact_examples[key] = row["verdict"]
    return {"schema": RECALL, "brand_id": l["brand_id"], "ledger_sha256": ledger_sha, "context_sha256": context_sha,
            "applicable": chosen, "overridden": [{"id": k, "by": v} for k,v in sorted(suppressed.items())],
            "status": "RECALLED" if chosen else "NO_APPLICABLE_PREFERENCES", "limits": "Private declared preference references only; current approved task, rights, accessibility, brand and authorization prevail."}

def check_review(r, recalled, recall_sha, context, candidate, artifact, preflight):
    fields(r, "schema brand_id recall_sha256 candidate_revision artifact_sha256 preflight_plan_sha256 reviewer observations empty_reason", "review")
    require(r["schema"] == REVIEW and r["brand_id"] == recalled["brand_id"] and r["recall_sha256"] == recall_sha, "review brand/recall mismatch")
    require(r["candidate_revision"] == pattern(candidate, REV, "pinned candidate revision") and r["artifact_sha256"] == pattern(artifact, SHA, "pinned artifact digest") and r["preflight_plan_sha256"] == pattern(preflight, SHA, "pinned preflight plan digest"), "review candidate/artifact/preflight mismatch")
    require(string(r["reviewer"], "reviewer").casefold() != context["author"].casefold(), "fresh reviewer required")
    planned = {x["id"]: x for x in recalled["applicable"]}
    require(type(r["observations"]) is list and len(r["observations"]) <= 5000, "observations invalid")
    actual = set()
    for row in r["observations"]:
        fields(row, "id outcome observed evidence_ref acceptance", "preference observation")
        eid = pattern(row["id"], ID, "observed ID")
        require(eid in planned and eid not in actual, "missing/extra/duplicate review preference")
        actual.add(eid)
        string(row["observed"], eid + " actual visual comparison finding")
        string(row["evidence_ref"], eid + " actual rendered comparison reference")
        outcome = choice(row["outcome"], {"aligned", "accepted-exception"}, eid + " disposition")
        if outcome == "aligned":
            require(row["acceptance"] is None, eid + " unexpected exception approval")
        else:
            a = row["acceptance"]
            fields(a, "brand_id entry_id recall_sha256 candidate_revision artifact_sha256 preflight_plan_sha256 decision_ref", "current owner exception")
            require(all(a[k] == v for k,v in {"brand_id": r["brand_id"], "entry_id": eid, "recall_sha256": recall_sha, "candidate_revision": candidate, "artifact_sha256": artifact, "preflight_plan_sha256": preflight}.items()), eid + " exception decision is not bound to exact current scope")
            string(a["decision_ref"], eid + " current owner decision reference")
    require(actual == set(planned), "review omitted applicable preference")
    if planned: require(r["empty_reason"] is None, "unexpected empty-scope explanation")
    else: string(r["empty_reason"], "explicit no-applicable-preference reason")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["recall", "review"])
    for name in ("ledger", "context"): 
        parser.add_argument("--"+name, type=Path, required=True)
        parser.add_argument("--expected-"+name+"-sha256", required=True)
    parser.add_argument("--previous-ledger", type=Path)
    parser.add_argument("--expected-previous-ledger-sha256")
    parser.add_argument("--recall", type=Path)
    parser.add_argument("--expected-recall-sha256")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--expected-candidate-revision")
    parser.add_argument("--expected-artifact-sha256")
    parser.add_argument("--expected-preflight-plan-sha256")
    a=parser.parse_args(argv)
    try:
        l,lh=load(a.ledger,a.expected_ledger_sha256);c,ch=load(a.context,a.expected_context_sha256)
        require(bool(a.previous_ledger)==bool(a.expected_previous_ledger_sha256), "previous ledger and pin must be supplied together")
        previous,ph=load(a.previous_ledger,a.expected_previous_ledger_sha256) if a.previous_ledger else (None,None)
        validate_ledger(l);validate_transition(l,previous,ph)
        result=recall(l,c,lh,ch)
        review_args=(a.recall,a.expected_recall_sha256,a.review,a.expected_candidate_revision,a.expected_artifact_sha256,a.expected_preflight_plan_sha256)
        if a.command=="recall":
            require(not any(review_args), "review arguments do not apply to recall")
            print(json.dumps(result,indent=2,ensure_ascii=False))
        else:
            require(all(review_args), "review requires actual pinned recall, receipt, candidate/artifact/preflight identities")
            saved,sh=load(a.recall,a.expected_recall_sha256)
            require(saved==result, "saved recall does not match exact current ledger and context; recall again")
            r,_=load(a.review)
            check_review(r,saved,sh,c,a.expected_candidate_revision,a.expected_artifact_sha256,a.expected_preflight_plan_sha256)
            print(json.dumps({"status":"STRUCTURE_CONSISTENT","reviewed":len(result["applicable"]),"limits":"No visual, source, rights, reviewer, owner decision or release authority inferred."}))
        return 0
    except OSError:
        print("HOLD: private input could not be read",file=sys.stderr)
        return 1
    except (ValueError, TypeError, KeyError) as exc:
        # Diagnostics use field and item identifiers; never output raw input on failure.
        print("HOLD: " + str(exc),file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
