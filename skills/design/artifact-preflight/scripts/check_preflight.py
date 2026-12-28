#!/usr/bin/env python3
"""Offline structural plan/receipt checker. Never renders or establishes release."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

SHA = re.compile(r"^[a-f0-9]{64}$")
MINIMUM = {
    "pdf": {"export-integrity","all-pages","font-glyph","links-reading-order","accessibility-manual"},
    "deck": {"export-integrity","all-slides","font-glyph","links-reading-order","accessibility-manual"},
    "web": {"export-integrity","actual-viewport","states","font-glyph","accessibility-manual","motion-preference"},
    "native": {"export-integrity","actual-viewport","states","font-glyph","accessibility-manual","motion-preference"},
    "image": {"export-integrity","visual-render","safe-crop","text-legibility","alt-equivalent"},
    "video": {"export-integrity","complete-timeline","captions-audio","accessibility-manual","motion-safety"},
}

def text(x):
    return isinstance(x,str) and bool(x.strip())

def sha(x):
    return isinstance(x,str) and SHA.fullmatch(x) is not None

def digest(data):
    return hashlib.sha256(data).hexdigest()

def file_digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def array(rows, what, errors):
    if not isinstance(rows,list) or not rows:
        errors.append(f"{what}: nonempty array required")
        return []
    return rows

def objects(rows, what, errors):
    found={}
    for row in array(rows,what,errors):
        if not isinstance(row,dict) or not text(row.get("id")):
            errors.append(f"{what}: row has no valid id")
            continue
        rid=row["id"]
        if rid in found:
            errors.append(f"{what}: duplicate id {rid}")
        else:
            found[rid]=row
    return found

def coverage(x, empty_ok=False):
    return isinstance(x,list) and (empty_ok or bool(x)) and all(text(v) for v in x) and len(set(x))==len(x)

def relative(x):
    if not text(x) or "\\" in x:
        return False
    p=PurePosixPath(x)
    return not p.is_absolute() and not ".." in p.parts and p.as_posix()!="."

def unique_json(pairs):
    obj={}
    for key,val in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key: "+key)
        obj[key]=val
    return obj

def invalid_constant(v):
    raise ValueError("nonfinite JSON value: "+v)

def read(raw):
    obj=json.loads(raw,object_pairs_hook=unique_json,parse_constant=invalid_constant)
    if not isinstance(obj,dict):
        raise ValueError("expected JSON object")
    return obj

def validate(plan, receipt, plan_sha, artifact_root=None):
    errors=[]; optional=[]
    for key in ("artifact_id","revision","author"):
        if not text(plan.get(key)):
            errors.append(f"plan: missing {key}")
    for key in ("artifact_id","revision"):
        if receipt.get(key)!=plan.get(key):
            errors.append(f"receipt: {key} mismatch")
    if receipt.get("plan_sha256")!=plan_sha:
        errors.append("receipt: plan digest mismatch")
    if not text(receipt.get("reviewer")) or (text(plan.get("author")) and receipt["reviewer"].strip().casefold()==plan["author"].strip().casefold()):
        errors.append("receipt: independent reviewer required")
    outputs=objects(plan.get("outputs"),"outputs",errors)
    kinds={}
    paths=set()
    for oid,row in outputs.items():
        kind=row.get("kind")
        if not isinstance(kind,str) or kind not in MINIMUM:
            errors.append(f"{oid}: invalid output kind")
        else:kinds[oid]=kind
        if not relative(row.get("path")):
            errors.append(f"{oid}: invalid output path")
        else:
            path=row["path"]
            if path in paths:errors.append(f"{oid}: duplicate output path")
            paths.add(path)
            if artifact_root is not None:
                root=Path(artifact_root).resolve()
                p=(root/path).resolve()
                if root not in p.parents or not p.is_file():
                    errors.append(f"{oid}: artifact outside root or missing")
                elif file_digest(p)!=row.get("sha256"):
                    errors.append(f"{oid}: actual artifact digest mismatch")
        if not sha(row.get("sha256")):
            errors.append(f"{oid}: invalid output digest")
    checks=objects(plan.get("checks"),"checks",errors)
    results=objects(receipt.get("results"),"results",errors)
    required_by_output={oid:set() for oid in outputs}
    for cid,row in checks.items():
        oid=row.get("output");kind=row.get("kind")
        if not isinstance(oid,str) or oid not in outputs:
            errors.append(f"{cid}: unknown output")
            continue
        if not text(kind) or type(row.get("required")) is not bool or not coverage(row.get("coverage")):
            errors.append(f"{cid}: invalid planned kind, requirement or coverage")
            continue
        if row["required"]: required_by_output[oid].add(kind)
        result=results.get(cid)
        if result is None:
            errors.append(f"{cid}: missing result")
            continue
        if result.get("output")!=oid or result.get("kind")!=kind or result.get("artifact_sha256")!=outputs[oid].get("sha256"):
            errors.append(f"{cid}: result output/kind/digest mismatch")
        outcome=result.get("outcome")
        if outcome not in ("pass","fail","hold","not-applicable"):
            errors.append(f"{cid}: invalid explicit outcome")
        units=result.get("coverage")
        if not coverage(units,empty_ok=outcome!="pass") or any(x not in row["coverage"] for x in units if isinstance(units,list)):
            errors.append(f"{cid}: invalid executed coverage")
        elif outcome=="pass" and units!=row["coverage"]:
            errors.append(f"{cid}: pass does not cover exact frozen units")
        for key in ("method","environment","evidence_ref","observed"):
            if not text(result.get(key)):
                errors.append(f"{cid}: missing {key}")
        if outcome!="pass":
            if row["required"]:
                errors.append(f"{cid}: required outcome {outcome!r} is HOLD")
            else:
                optional.append(f"{cid}: {outcome}")
    for oid,kind in kinds.items():
        missing=MINIMUM[kind]-required_by_output[oid]
        if missing: errors.append(f"{oid}: missing required check kinds {', '.join(sorted(missing))}")
    if plan.get("shared_publication") is True and len(outputs)>=2 and not any(row.get("kind")=="cross-format-parity" and row.get("required") is True for row in checks.values()):
        errors.append("plan: shared publication requires cross-format-parity check")
    for cid in results.keys()-checks.keys():
        errors.append(f"{cid}: unexpected result")
    return errors,optional

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("--expected-plan-sha256",required=True)
    parser.add_argument("--artifact-root",type=Path)
    args=parser.parse_args(argv)
    try:
        raw=args.plan.read_bytes()
        actual=digest(raw)
        if not sha(args.expected_plan_sha256) or actual!=args.expected_plan_sha256:
            raise ValueError("plan digest mismatch")
        errors,optional=validate(read(raw),read(args.receipt.read_bytes()),actual,args.artifact_root)
    except (OSError, ValueError, TypeError) as exc:
        errors=[str(exc)];optional=[]
    for val in optional:print("OPTIONAL NOT PASSED:",val)
    if errors:
        print("HOLD: preflight receipt structure",file=sys.stderr)
        for err in errors:print("- "+err,file=sys.stderr)
        return 1
    print("PASS: receipt structure only; "+("local artifact bytes matched." if args.artifact_root is not None else "artifact bytes NOT checked.")+" No rendering, accessibility, source, or release proof inferred.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
