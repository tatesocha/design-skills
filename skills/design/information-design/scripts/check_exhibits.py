#!/usr/bin/env python3
"""Structural exhibit ledger check, no network/rendering/source validation."""
import json
import re
import sys
from pathlib import Path

FAMILIES = {
    "chart": {"comparison-bar", "dot-plot", "trend", "distribution", "composition", "interval", "relationship", "waterfall", "measured-flow", "small-multiples", "other-chart"},
    "diagram": {"lineage", "hierarchy", "sequence", "swimlane", "state-transition", "decision", "conceptual-architecture", "conceptual-process", "other-diagram"},
    "table": {"matrix", "exact-values", "receipt", "decision-table", "other-table"},
    "stat": {"single-stat"},
    "text": {"text"},
}
EVIDENCE = {"observed", "derived", "hypothetical", "proposed", "unknown"}
MEASURES = {"count", "amount", "ratio", "rate", "duration", "distribution", "other"}
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

def nonempty(v):
    return isinstance(v, str) and bool(v.strip())

def require_text(record, keys, prefix, errors):
    for key in keys:
        if not nonempty(record.get(key)):
            errors.append(f"{prefix}: missing {key}")

def check(data):
    errors = []
    if not isinstance(data, dict):
        return ["ledger: expected object"]
    require_text(data, ("artifact_id", "revision"), "ledger", errors)
    exhibits = data.get("exhibits")
    if not isinstance(exhibits, list) or not exhibits:
        return errors + ["ledger: exhibits must be a nonempty list"]
    ids = set()
    window = []
    for i, row in enumerate(exhibits, 1):
        prefix = f"exhibit {i}"
        if not isinstance(row, dict):
            errors.append(f"{prefix}: expected object")
            window.clear()
            continue
        require_text(row, ("id","question","takeaway","form","family","reason","evidence","alt_or_equivalent"), prefix, errors)
        rid = row.get("id")
        if not nonempty(rid) or not ID.fullmatch(rid):
            errors.append(f"{prefix}: invalid id")
        elif rid in ids:
            errors.append(f"{prefix}: duplicate id {rid}")
        else:
            ids.add(rid)
        form, family, evidence = row.get("form"), row.get("family"), row.get("evidence")
        if not isinstance(form, str) or not isinstance(family, str) or family not in FAMILIES.get(form, set()):
            errors.append(f"{prefix}: family/form mismatch")
        if not isinstance(evidence, str) or evidence not in EVIDENCE:
            errors.append(f"{prefix}: invalid evidence class")
        elif evidence in {"hypothetical","proposed","unknown"}:
            require_text(row, ("evidence_label",), prefix, errors)
        sources = row.get("sources")
        if not isinstance(sources, list) or not sources:
            errors.append(f"{prefix}: missing sources")
        else:
            for source_i, source in enumerate(sources, 1):
                sp = f"{prefix} source {source_i}"
                if not isinstance(source, dict):
                    errors.append(f"{sp}: expected object")
                else:
                    require_text(source, ("label","reference","as_of"), sp, errors)
        if form in ("chart","stat") or "measure" in row:
            measure = row.get("measure")
            if not isinstance(measure, dict):
                errors.append(f"{prefix}: missing measure definition")
            else:
                require_text(measure, ("unit","population","grain","period","aggregation","missing","uncertainty","kind","scale"), f"{prefix} measure", errors)
                kind = measure.get("kind")
                if not isinstance(kind,str) or kind not in MEASURES:
                    errors.append(f"{prefix} measure: invalid kind")
                if kind in ("ratio","rate"):
                    require_text(measure, ("numerator","denominator"), f"{prefix} measure", errors)
                if family == "comparison-bar" and measure.get("scale") != "zero-baseline":
                    errors.append(f"{prefix} measure: comparison-bar must use zero-baseline")
            if evidence == "unknown":
                errors.append(f"{prefix}: unknown measure is not a quantitative chart/stat")
        if form == "text" or not isinstance(family,str):
            window.clear()
        else:
            if window and window[-1].get("family") != family:
                window.clear()
            window.append(row)
            window = window[-3:]
            if len(window) == 3:
                if not all(nonempty(r.get(k)) for r in window for k in ("comparison_group","repeat_reason","shared_encoding")) or any(
                    r.get(k) != window[0].get(k) for r in window for k in ("comparison_group","shared_encoding")
                ):
                    errors.append(f"{prefix}: three consecutive {family} exhibits need consistent comparison group, shared encoding and reason")
    return errors

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result

def invalid_constant(value):
    raise ValueError(f"non-finite JSON value: {value}")

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: check_exhibits.py ledger.json", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(argv[0]).read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=invalid_constant)
    except (OSError, ValueError) as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        return 1
    errors = check(data)
    if errors:
        print("HOLD: exhibit ledger structure", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(data['exhibits'])} exhibit ledger rows; structure ONLY. Source, numeric, visual, accessibility and independent review still required.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
