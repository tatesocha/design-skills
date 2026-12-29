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

REDESIGN_CATEGORIES = {"motion", "color-tokens", "functionality", "platform-states",
                       "accessibility", "copy-seo", "assets"}
DELTAS = ("preserve", "change", "drop")

def validate_redesign(plan, receipt, checks, errors, required):
    if not (required or "redesign" in plan or "redesign" in receipt):
        return
    register = plan.get("redesign")
    if not isinstance(register, dict):
        errors.append("redesign: baseline register required")
        return
    baseline = register.get("baseline_revision")
    owner = register.get("owner")
    if not text(baseline) or baseline == plan.get("revision") or not text(owner):
        errors.append("redesign: distinct exact baseline revision and accountable owner required")
    inventory = objects(register.get("inventory"), "redesign inventory", errors)
    observed = objects(receipt.get("redesign"), "redesign observations", errors)
    categories = set()
    for rid, row in inventory.items():
        cat = row.get("category")
        if not isinstance(cat, str) or cat not in REDESIGN_CATEGORIES:
            errors.append(f"{rid}: invalid redesign category")
        else:
            categories.add(cat)
        for key in ("surface", "before", "baseline_evidence_ref", "target"):
            if not text(row.get(key)):
                errors.append(f"{rid}: missing redesign {key}")
        planned = row.get("planned")
        if planned not in DELTAS:
            errors.append(f"{rid}: invalid planned redesign delta")
        if planned in ("change", "drop"):
            for key in ("reason", "value", "risk", "alternative"):
                if not text(row.get(key)):
                    errors.append(f"{rid}: missing redesign tradeoff {key}")
        if planned == "drop":
            approval = row.get("approval")
            expected = {"owner": owner, "baseline_revision": baseline,
                        "candidate_revision": plan.get("revision"), "item_id": rid, "decision": "drop"}
            if (not isinstance(approval, dict)
                or any(approval.get(k) != v for k,v in expected.items())
                or not text(approval.get("evidence_ref"))):
                errors.append(f"{rid}: exact owner drop approval required; retain or HOLD")
        actual = observed.get(rid)
        if actual is None:
            errors.append(f"{rid}: missing redesign observation")
        else:
            if actual.get("observed_delta") != planned:
                errors.append(f"{rid}: planned versus observed redesign delta mismatch")
            for key in ("after_evidence_ref", "observed"):
                if not text(actual.get(key)):
                    errors.append(f"{rid}: missing redesign {key}")
    excluded = register.get("not_applicable", {})
    if not isinstance(excluded, dict) or any(
        key not in REDESIGN_CATEGORIES or key in categories or not text(value)
        for key, value in excluded.items()
    ):
        errors.append("redesign: invalid or overlapping category exclusions")
        excluded = {}
    if categories | set(excluded) != REDESIGN_CATEGORIES:
        errors.append("redesign: missing baseline categories")
    if observed.keys() - inventory.keys():
        errors.append("redesign: unplanned observed rows")
    # Same plan/receipt, not a second release authorization. Required check coverage
    # must contain each actual inventoried item exactly once across candidate outputs.
    units = [unit for row in checks.values()
             if row.get("kind") == "redesign-delta" and row.get("required") is True
             and coverage(row.get("coverage")) for unit in row["coverage"]]
    if len(units) != len(set(units)) or set(units) != set(inventory):
        errors.append("redesign: required redesign-delta coverage must match inventory exactly")


# Landing narrative is a reported comprehension/visual review, not a new renderer.
LANDING_ROLES = ("offer", "explanation", "proof", "action", "reference")
LANDING_VISUALS = ("product-ui", "diagram", "document", "comparison", "photo", "table", "none", "decorative")
LANDING_STATES = ("actual", "example", "proposed", "not-applicable")
LANDING_VIEWS = ("desktop-1440x900", "mobile-390x844")
LANDING_QUESTIONS = ("what", "who", "outcome", "next-action", "evidence-status")
LANDING_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
LANDING_PATH = re.compile(r"^/(?:[A-Za-z0-9_.~-]+/)*[A-Za-z0-9_.~-]*$")

def landing_path(value):
    return (isinstance(value, str) and LANDING_PATH.fullmatch(value) is not None
            and all(segment not in (".", "..") for segment in value.split("/")))

def validate_landing(plan, receipt, checks, outputs, errors, required):
    if not (required or "landing_narrative" in plan or "landing_narrative" in receipt):
        return
    spec = plan.get("landing_narrative")
    actual = receipt.get("landing_narrative")
    if not isinstance(spec, dict) or not isinstance(actual, dict):
        errors.append("landing: frozen narrative and actual observations required")
        return
    sections = objects(spec.get("sections"), "landing sections", errors)
    observed = objects(actual.get("sections"), "landing observations", errors)
    expected_units = {}
    routes = {}
    for sid, row in sections.items():
        oid, route = row.get("output"), row.get("route")
        if not (isinstance(oid, str) and LANDING_ID.fullmatch(oid) and LANDING_ID.fullmatch(sid)
                and oid in outputs and outputs[oid].get("kind") == "web" and landing_path(route)):
            errors.append(f"{sid}: landing section needs unambiguous IDs and absolute internal route")
            continue
        group = routes.setdefault((oid, route), [])
        group.append(row)
        for v in LANDING_VIEWS:
            expected_units.setdefault(oid, set()).add(f"{sid}/{v}")
        role, visual, status = row.get("role"), row.get("visual"), row.get("evidence_status")
        if role not in LANDING_ROLES or visual not in LANDING_VISUALS or status not in LANDING_STATES:
            errors.append(f"{sid}: invalid narrative role, visual or evidence status")
        for k in ("question", "takeaway", "next_step"):
            if not text(row.get(k)):
                errors.append(f"{sid}: missing landing {k}")
        if role == "proof" and (visual in ("none", "decorative") or status == "not-applicable"):
            errors.append(f"{sid}: proof requires meaningful evidence visual and explicit status")
        if status != "not-applicable" and not text(row.get("source_ref")):
            errors.append(f"{sid}: evidence source/context missing")
        if role == "reference" and not text(row.get("detail_destination")):
            errors.append(f"{sid}: reference destination required")
        item = observed.get(sid, {})
        views = objects(item.get("views"), f"{sid} landing views", errors)
        if set(views) != set(LANDING_VIEWS):
            errors.append(f"{sid}: exact desktop/mobile landing views required")
        for vid, view in views.items():
            for k in ("capture_ref", "density_report_ref"):
                if not text(view.get(k)):
                    errors.append(f"{sid}/{vid}: missing {k}")
            if view.get("takeaway_visible") is not True or view.get("qualification_visible") is not True:
                errors.append(f"{sid}/{vid}: hidden takeaway or required qualification")
            if view.get("next_step_reachable") is not True or view.get("density_stretched") is not False:
                errors.append(f"{sid}/{vid}: inaccessible next step or stretched density denominator")
            if role == "proof" and view.get("visual_supports_takeaway") is not True:
                errors.append(f"{sid}/{vid}: decorative/absent proof cannot pass")
            if view.get("density") not in ("within", "exception-reviewed"):
                errors.append(f"{sid}/{vid}: density finding unresolved")
            elif view.get("density") == "exception-reviewed" and not text(view.get("density_reason")):
                errors.append(f"{sid}/{vid}: density exception requires rationale")
    if observed.keys() != sections.keys():
        errors.append("landing: missing or unexpected section observations")
    readers = objects(actual.get("readers"), "landing route reviews", errors)
    route_specs = objects(spec.get("routes"), "landing route answer keys", errors)
    planned_routes = set()
    for (oid, route), rows in routes.items():
        rid = oid + ":" + route  # IDs/paths validated above; separator cannot occur within either.
        planned_routes.add(rid)
        if not all(any(r.get("role") == role for r in rows) for role in ("offer", "proof", "action")):
            errors.append(f"{rid}: route requires offer, meaningful proof and action")
        if sum(r.get("visual") in ("none", "decorative") and r.get("role") in ("offer", "explanation", "proof") for r in rows) >= 2:
            errors.append(f"{rid}: repeated selling sections without meaningful visual")
        key_answers = route_specs.get(rid, {}).get("expected_answers")
        if not isinstance(key_answers, dict) or set(key_answers) != set(LANDING_QUESTIONS) or not all(text(v) for v in key_answers.values()):
            errors.append(f"{rid}: frozen comprehension answer key required")
        # Redundant selling copy is not unique evidence; repeated navigation CTA labels are allowed.
        takeaways = [r["takeaway"].strip().casefold() for r in rows if text(r.get("takeaway")) and r.get("role") != "action"]
        if len(set(takeaways)) != len(takeaways):
            errors.append(f"{rid}: repeated section takeaway")
        expected_units[oid].update(f"{rid}/{v}" for v in ("outline", "reflow-320", "keyboard", "comprehension"))
        reader = readers.get(rid, {})
        for k in ("contact_sheet_ref", "outline_ref", "reflow_ref", "keyboard_ref", "reader_ref"):
            if not text(reader.get(k)):
                errors.append(f"{rid}: missing actual {k}")
        if reader.get("reflow_ok") is not True or reader.get("keyboard_ok") is not True or reader.get("outline_ok") is not True:
            errors.append(f"{rid}: accessible conversion path not established")
        answers = reader.get("answers")
        if not isinstance(answers, dict) or set(answers) != set(LANDING_QUESTIONS):
            errors.append(f"{rid}: exact independent reader questions required")
        else:
            for key, answer in answers.items():
                if not isinstance(answer, dict) or not text(answer.get("observed")) or answer.get("correct") is not True:
                    errors.append(f"{rid}: reader did not establish {key}")
        if not text(reader.get("reader")) or (isinstance(reader.get("reader"), str) and reader["reader"].strip().casefold() == str(plan.get("author")).strip().casefold()):
            errors.append(f"{rid}: fresh reader required")
    if route_specs.keys() != planned_routes:
        errors.append("landing: missing or unexpected route answer key")
    if readers.keys() != planned_routes:
        errors.append("landing: missing or unexpected route review")
    # Required check coverage remains bound to the frozen parent plan and output digest.
    actual_units = {}
    for row in checks.values():
        if row.get("kind") != "landing-narrative" or row.get("required") is not True or not coverage(row.get("coverage")):
            continue
        oid = row.get("output")
        if isinstance(oid, str):
            actual_units.setdefault(oid, []).extend(row["coverage"])
    if actual_units.keys() != expected_units.keys() or any(
        len(actual_units.get(oid, [])) != len(set(actual_units.get(oid, []))) or set(actual_units.get(oid, [])) != units
        for oid, units in expected_units.items()
    ):
        errors.append("landing: required landing-narrative coverage must match route/section observations")

# Creative example fidelity is declared manual review, not automated image classification.
CREATIVE_MODES = ("photographic-final", "mechanics-schematic")
CREATIVE_PHOTO_SOURCES = ("owner-cleared-photo", "rights-cleared-photo", "authorized-photoreal-render")
CREATIVE_SUBJECTS = ("product", "human", "other")
CREATIVE_DETAIL = {"lighting", "skin", "fine-hair", "fabric", "sweat", "material", "proportions", "other"}

def validate_creative_examples(plan, receipt, checks, outputs, errors, required):
    if not (required or "creative_examples" in plan or "creative_examples" in receipt):
        return
    spec, actual = plan.get("creative_examples"), receipt.get("creative_examples")
    if not isinstance(spec, dict) or not isinstance(actual, dict):
        errors.append("creative examples: frozen plan and actual visual observations required")
        return
    items = objects(spec.get("items"), "creative example items", errors)
    observed = objects(actual.get("items"), "creative example observations", errors)
    expected = {}
    for sid, row in items.items():
        oid, mode, subject, source = (row.get(k) for k in ("output", "mode", "subject", "source_kind"))
        if not isinstance(oid, str) or oid not in outputs:
            errors.append(f"{sid}: unknown creative output")
            continue
        expected.setdefault(oid, set()).add(sid)
        if mode not in CREATIVE_MODES or subject not in CREATIVE_SUBJECTS:
            errors.append(f"{sid}: invalid creative visual intent or subject")
        for key in ("surface", "publication_size", "source_ref", "rights_ref"):
            if not text(row.get(key)):
                errors.append(f"{sid}: missing creative {key}")
        if type(row.get("cleared_photo_available")) is not bool:
            errors.append(f"{sid}: cleared photographic availability must be declared")
        if mode == "photographic-final":
            if source not in CREATIVE_PHOTO_SOURCES:
                errors.append(f"{sid}: final example requires rights-cleared photographic source or authorized photoreal render")
            if source in ("owner-cleared-photo", "rights-cleared-photo") and row.get("cleared_photo_available") is not True:
                errors.append(f"{sid}: selected cleared photo contradicts unavailable declaration")
            if source == "authorized-photoreal-render" and not text(row.get("representation_label")):
                errors.append(f"{sid}: illustrative render must be explicitly identified")
            if row.get("cleared_photo_available") is True and source == "authorized-photoreal-render" and not text(row.get("source_choice_reason")):
                errors.append(f"{sid}: explain using a render instead of the available cleared photograph")
            if not text(row.get("optical_brief")):
                errors.append(f"{sid}: freeze appropriate exposure, focus, contrast and scene context")
            targets = row.get("detail_targets")
            if (not coverage(targets) or any(k not in CREATIVE_DETAIL for k in targets)
                    or "lighting" not in targets or not text(row.get("detail_relevance"))):
                errors.append(f"{sid}: freeze relevant detail targets and rationale")
            elif subject == "human" and not set(targets) & {"skin", "fine-hair", "fabric", "sweat"}:
                errors.append(f"{sid}: human detail review must include observable relevant skin, hair, fabric or sweat")
        elif mode == "mechanics-schematic":
            if source != "original-schematic" or not text(row.get("mechanics_reason")) or not text(row.get("schematic_label")):
                errors.append(f"{sid}: schematic requires deliberate mechanics, source and visible label")
        obs = observed.get(sid, {})
        reviewer = obs.get("visual_reviewer")
        if not text(reviewer) or reviewer.strip().casefold() == str(plan.get("author")).strip().casefold():
            errors.append(f"{sid}: fresh visual reviewer required")
        if obs.get("publication_size") != row.get("publication_size") or not text(obs.get("final_size_capture_ref")):
            errors.append(f"{sid}: exact publication-size capture required")
        if obs.get("crop_ok") is not True or obs.get("placeholder_free") is not True or not text(obs.get("observed")):
            errors.append(f"{sid}: unresolved crop/placeholder or missing actual visual finding")
        if mode == "photographic-final":
            if obs.get("visual_form") != "photographic" or obs.get("natural_texture_lighting") is not True or obs.get("proportions_ok") is not True:
                errors.append(f"{sid}: cartoon, wireframe, plastic retouch or unresolved photographic fidelity is HOLD")
            if obs.get("optical_context_ok") is not True or not text(obs.get("optical_observation")):
                errors.append(f"{sid}: unresolved focus, exposure, contrast or edge/background transitions")
            if source == "authorized-photoreal-render" and obs.get("representation_label_visible") is not True:
                errors.append(f"{sid}: illustrative render label not visible")
            if obs.get("detail_view") != "100-percent-native-pixels" or not text(obs.get("detail_crop_ref")):
                errors.append(f"{sid}: useful native-pixel detail crop required")
            targets = row.get("detail_targets")
            details = obs.get("detail_observations")
            if (not coverage(targets) or not isinstance(details, dict) or set(details) != set(targets)
                    or not all(text(v) for v in details.values())):
                errors.append(f"{sid}: exact relevant detail observations required")
        elif mode == "mechanics-schematic":
            if (obs.get("visual_form") != "schematic" or obs.get("schematic_label_visible") is not True
                    or obs.get("mechanics_clear") is not True):
                errors.append(f"{sid}: schematic must explain mechanics and be visibly identified")
    if observed.keys() != items.keys():
        errors.append("creative examples: missing or unexpected observations")
    units = {}
    for row in checks.values():
        if row.get("kind") != "creative-example-fidelity" or row.get("required") is not True or not coverage(row.get("coverage")):
            continue
        oid = row.get("output")
        if isinstance(oid, str):
            units.setdefault(oid, []).extend(row["coverage"])
    if units.keys() != expected.keys() or any(
        len(units.get(oid, [])) != len(set(units.get(oid, []))) or set(units.get(oid, [])) != ids
        for oid, ids in expected.items()
    ):
        errors.append("creative examples: required fidelity coverage must match frozen items and outputs")

# Reference-bound physical fidelity: manual comparison, never automated geometry detection.
GEOMETRY_INTENTS = ("symmetric", "asymmetric", "not-paired", "unknown")

def validate_creative_geometry(plan, receipt, checks, outputs, errors, required):
    if not (required or "creative_geometry" in plan or "creative_geometry" in receipt):
        return
    spec, actual = plan.get("creative_geometry"), receipt.get("creative_geometry")
    if not isinstance(spec, dict) or not isinstance(actual, dict):
        errors.append("creative geometry: frozen reference inventory and actual observations required")
        return
    parent = plan.get("creative_examples")
    if not isinstance(parent, dict):
        errors.append("creative geometry: parent creative example plan required")
        return
    parents = objects(parent.get("items"), "creative example items", errors)
    items = objects(spec.get("items"), "creative geometry items", errors)
    observed = objects(actual.get("items"), "creative geometry observations", errors)
    expected = {}
    used_refs = set()
    for gid, row in items.items():
        parent_id, oid = row.get("example_id"), row.get("output")
        if (not LANDING_ID.fullmatch(gid) or not isinstance(parent_id, str) or parent_id not in parents
                or not isinstance(oid, str) or oid not in outputs
                or parents[parent_id].get("output") != oid or parents[parent_id].get("mode") != "photographic-final"):
            errors.append(f"{gid}: geometry must bind one exact photographic parent example and output")
            continue
        ref_digest = row.get("reference_sha256")
        if not text(row.get("reference_ref")) or not sha(ref_digest):
            errors.append(f"{gid}: pinned approved reference bytes and provenance required")
        elif (parent_id, ref_digest) in used_refs:
            errors.append(f"{gid}: duplicate geometry inventory for same parent/reference")
        else:
            used_refs.add((parent_id, ref_digest))
        comps = objects(row.get("components"), f"{gid} components", errors)
        obs = observed.get(gid, {})
        reviewer = obs.get("reviewer")
        if not text(reviewer) or reviewer.strip().casefold() == str(plan.get("author")).strip().casefold():
            errors.append(f"{gid}: fresh geometry reviewer required")
        if obs.get("reference_sha256") != row.get("reference_sha256"):
            errors.append(f"{gid}: geometry reference digest mismatch")
        for k in ("whole_image_ref", "placement_crop_ref", "comparison_ref", "native_zoom_ref", "observed"):
            if not text(obs.get(k)):
                errors.append(f"{gid}: missing actual {k}")
        if any(obs.get(k) is not True for k in ("identity_ok", "crop_edge_ok", "material_continuity_ok")):
            errors.append(f"{gid}: identity, crop edge or material continuity unresolved")
        actual_comps = objects(obs.get("components"), f"{gid} component observations", errors)
        if actual_comps.keys() != comps.keys():
            errors.append(f"{gid}: missing or unexpected component observations")
        for cid, part in comps.items():
            unit = f"{gid}/{cid}"
            if not LANDING_ID.fullmatch(cid):
                errors.append(f"{unit}: component ID must be unambiguous")
            expected.setdefault(oid, set()).add(unit)
            critical, count, intent = part.get("critical"), part.get("expected_count"), part.get("intended_geometry")
            planned_occlusion = part.get("deliberate_occlusion")
            if (type(critical) is not bool or type(planned_occlusion) is not bool
                    or intent not in GEOMETRY_INTENTS):
                errors.append(f"{unit}: declare criticality, occlusion and intended geometry")
            for k in ("name", "reference_location", "relationship", "expected_attachment", "expected_contact", "expected_material"):
                if not text(part.get(k)):
                    errors.append(f"{unit}: missing reference-bound {k}")
            if planned_occlusion is True and (critical is not False or not text(part.get("occlusion_reason"))):
                errors.append(f"{unit}: only noncritical deliberate explained occlusion can be excluded")
            if ((type(count) is not int or count < 0 or intent == "unknown")
                    and not (critical is False and planned_occlusion is True and (count is None or type(count) is int and count >= 0))):
                errors.append(f"{unit}: unknown or invalid reference count/geometry is HOLD")
            item = actual_comps.get(cid, {})
            disp, visibility = item.get("disposition"), item.get("visibility")
            if not text(item.get("observed")):
                errors.append(f"{unit}: missing actual component finding")
            if disp == "not-applicable":
                if (critical is not False or planned_occlusion is not True or visibility != "occluded"
                        or item.get("observed_count") is not None or item.get("observed_geometry") != "unknown"
                        or not text(item.get("occlusion_reason"))
                        or any(item.get(k) is not None for k in ("attachment_ok", "contact_ok", "material_ok", "projection_consistent"))):
                    errors.append(f"{unit}: only noncritical deliberate occlusion is N/A; never fabricate component observation")
                continue
            if disp != "pass" or visibility != "visible":
                errors.append(f"{unit}: critical hidden/unknown or unverified component is HOLD")
                continue
            if type(item.get("observed_count")) is not int or item["observed_count"] != count:
                errors.append(f"{unit}: reference component count differs")
            seen = item.get("observed_geometry")
            if seen == "perspective-foreshortened":
                if intent not in ("symmetric", "asymmetric", "not-paired") or not text(item.get("perspective_reason")) or item.get("projection_consistent") is not True:
                    errors.append(f"{unit}: explain actual perspective and consistency with reference")
            elif seen != intent or seen == "unknown":
                errors.append(f"{unit}: intended paired geometry differs or remains unknown")
            if any(item.get(k) is not True for k in ("attachment_ok", "contact_ok", "material_ok")):
                errors.append(f"{unit}: attachment, contact or material mismatch unresolved")
    if observed.keys() != items.keys():
        errors.append("creative geometry: missing or unexpected example observations")
    units = {}
    for row in checks.values():
        if row.get("kind") != "creative-geometry" or row.get("required") is not True or not coverage(row.get("coverage")):
            continue
        oid = row.get("output")
        if isinstance(oid, str):
            units.setdefault(oid, []).extend(row["coverage"])
    if units.keys() != expected.keys() or any(
        len(units.get(oid, [])) != len(set(units.get(oid, []))) or set(units.get(oid, [])) != ids
        for oid, ids in expected.items()
    ):
        errors.append("creative geometry: required component coverage must match frozen examples and outputs")

# Served template evidence is a declared real HTTP/browser review, not a browser runner.
SERVED_BOUNDARIES = ("local-preview", "hosted-preview", "production")
SERVED_LAYOUT_PROPERTIES = {"display", "position", "grid-template-columns", "flex-direction", "width", "max-width"}

def served_origin(value):
    if not text(value):
        return None
    try:
        from urllib.parse import urlsplit
        parsed = urlsplit(value)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username
                or parsed.password or parsed.fragment or not parsed.path):
            return None
        return (parsed.scheme, parsed.hostname.lower(), parsed.port or (443 if parsed.scheme == "https" else 80))
    except ValueError:
        return None

def served_ok_status(value):
    return type(value) is int and 200 <= value < 300

def validate_served_visual(plan, receipt, checks, outputs, errors, required):
    if not (required or "served_visual" in plan or "served_visual" in receipt):
        return
    spec, actual = plan.get("served_visual"), receipt.get("served_visual")
    if not isinstance(spec, dict) or not isinstance(actual, dict):
        errors.append("served visual: frozen route expectations and actual HTTP/browser observations required")
        return
    routes = objects(spec.get("routes"), "served visual routes", errors)
    observed = objects(actual.get("routes"), "served visual observations", errors)
    expected = {}
    route_keys = set()
    for rid, row in routes.items():
        oid, boundary, url = row.get("output"), row.get("boundary"), row.get("entry_url")
        origin = served_origin(url)
        if (not LANDING_ID.fullmatch(rid) or not isinstance(oid, str) or oid not in outputs
                or outputs[oid].get("kind") != "web" or not origin or boundary not in SERVED_BOUNDARIES
                or boundary != "local-preview" and origin[0] != "https"):
            errors.append(f"{rid}: exact web output, HTTP entry point and served boundary required")
            continue
        route_key = (oid, boundary, url)
        if route_key in route_keys:
            errors.append(f"{rid}: duplicate served route/boundary/output")
        route_keys.add(route_key)
        expected.setdefault(oid, set()).update(f"{rid}/{v}" for v in ("http", "desktop", "mobile"))
        if not sha(row.get("document_sha256")) or not text(row.get("baseline_template_ref")) or not text(row.get("security_baseline_ref")):
            errors.append(f"{rid}: pinned expected document bytes, established template and security baseline required")
        if type(row.get("csp_expected")) is not bool:
            errors.append(f"{rid}: effective CSP expectation must be explicit")
        assets = objects(row.get("assets"), f"{rid} critical served assets", errors)
        css_ids = set()
        for aid, asset in assets.items():
            asset_origin = served_origin(asset.get("url"))
            if not asset_origin or not text(asset.get("mime")):
                errors.append(f"{rid}/{aid}: exact critical asset URL and MIME required")
            if asset.get("mime") == "text/css":
                css_ids.add(aid)
            if asset_origin != origin and (asset.get("origin_relation") != "approved-cross-origin" or not text(asset.get("approval_ref"))):
                errors.append(f"{rid}/{aid}: cross-origin dependency needs deliberate approval")
            if asset_origin == origin and asset.get("origin_relation") != "same-origin":
                errors.append(f"{rid}/{aid}: same-origin dependency declaration mismatches")
        if not css_ids:
            errors.append(f"{rid}: stylesheet-dependent template requires critical CSS asset inventory")
        views = objects(row.get("views"), f"{rid} planned views", errors)
        if set(views) != {"desktop", "mobile"}:
            errors.append(f"{rid}: exact desktop and mobile review targets required")
        obs = observed.get(rid, {})
        if (obs.get("entry_url") != url or obs.get("boundary") != boundary or obs.get("revision") != plan.get("revision")
                or obs.get("artifact_sha256") != outputs[oid].get("sha256") or obs.get("document_sha256") != row.get("document_sha256")):
            errors.append(f"{rid}: served route, revision, boundary or document/artifact digest mismatch")
        if not served_ok_status(obs.get("document_status")) or obs.get("document_mime") != "text/html" or not text(obs.get("document_response_ref")):
            errors.append(f"{rid}: actual successful HTML response and response evidence required")
        policies = obs.get("effective_csp_headers")
        if (not isinstance(policies, list) or not all(text(p) for p in policies)
                or isinstance(row.get("csp_expected"), bool) and bool(policies) != row["csp_expected"]):
            errors.append(f"{rid}: observed effective CSP headers do not match expectation")
        if (obs.get("unrelated_directives_preserved") is not True or obs.get("security_contract_ok") is not True
                or not text(obs.get("policy_comparison_ref"))):
            errors.append(f"{rid}: effective security policy comparison unresolved")
        served_assets = objects(obs.get("assets"), f"{rid} actual served assets", errors)
        if served_assets.keys() != assets.keys():
            errors.append(f"{rid}: missing or unexpected critical asset responses")
        for aid, asset in assets.items():
            seen = served_assets.get(aid, {})
            if (seen.get("url") != asset.get("url") or not served_ok_status(seen.get("status"))
                    or seen.get("mime") != asset.get("mime") or not text(seen.get("response_ref"))):
                errors.append(f"{rid}/{aid}: actual asset response URL/status/MIME evidence mismatch")
        actual_views = objects(obs.get("views"), f"{rid} actual browser views", errors)
        if actual_views.keys() != views.keys():
            errors.append(f"{rid}: missing or unexpected browser views")
        for vid, v in views.items():
            view = actual_views.get(vid, {})
            if not text(v.get("viewport")) or view.get("viewport") != v.get("viewport"):
                errors.append(f"{rid}/{vid}: exact viewport mismatch")
            for k in ("browser", "capture_ref", "template_comparison_ref", "console_ref", "computed_style_ref", "font_evidence_ref"):
                if not text(view.get(k)):
                    errors.append(f"{rid}/{vid}: missing actual {k}")
            errors_seen, blocking = view.get("browser_errors"), view.get("blocking_errors")
            if not coverage(errors_seen, empty_ok=True) or blocking != [] or view.get("critical_csp_blocked") is not False:
                errors.append(f"{rid}/{vid}: unresolved browser errors or stylesheet/CSP block")
            if isinstance(errors_seen, list) and errors_seen and not text(view.get("error_review_ref")):
                errors.append(f"{rid}/{vid}: nonblocking browser errors require actual disposition evidence")
            loaded = view.get("loaded_css_ids")
            if not coverage(loaded) or set(loaded) != css_ids:
                errors.append(f"{rid}/{vid}: CSS HTTP success is not loaded stylesheet proof")
            fonts = v.get("expected_fonts")
            seen_fonts = view.get("loaded_fonts")
            if (not coverage(fonts, empty_ok=True) or not coverage(seen_fonts, empty_ok=True)
                    or set(seen_fonts) != set(fonts) or view.get("font_faces_verified") is not True):
                errors.append(f"{rid}/{vid}: actual loaded font faces/fallback not verified")
            if fonts == [] and (not text(v.get("system_font_reason")) or not text(v.get("system_face"))
                    or view.get("system_face") != v.get("system_face")):
                errors.append(f"{rid}/{vid}: intentional system face and actual named face required")
            styles = objects(v.get("computed_checks"), f"{rid}/{vid} frozen computed styles", errors)
            seen_styles = objects(view.get("computed_checks"), f"{rid}/{vid} actual computed styles", errors)
            props = [r.get("property") for r in styles.values() if isinstance(r.get("property"), str)]
            if "font-family" not in props or not SERVED_LAYOUT_PROPERTIES.intersection(props):
                errors.append(f"{rid}/{vid}: freeze expected font and layout computed properties")
            if seen_styles.keys() != styles.keys():
                errors.append(f"{rid}/{vid}: missing or unexpected computed-style checks")
            for cid, check in styles.items():
                seen = seen_styles.get(cid, {})
                if (not all(text(check.get(k)) for k in ("selector", "property", "expected"))
                        or seen.get("selector") != check.get("selector") or seen.get("property") != check.get("property")
                        or seen.get("observed") != check.get("expected")):
                    errors.append(f"{rid}/{vid}/{cid}: actual computed style differs from frozen expectation")
            if v.get("document_overflow_expected") is True and (not text(v.get("overflow_reason")) or not text(view.get("overflow_observation"))):
                errors.append(f"{rid}/{vid}: intentional document overflow requires rationale and actual observation")
            if (type(v.get("document_overflow_expected")) is not bool
                    or view.get("document_overflow") is not v.get("document_overflow_expected")
                    or view.get("layout_ok") is not True or view.get("template_match") is not True):
                errors.append(f"{rid}/{vid}: actual layout, document overflow or template comparison unresolved")
    if observed.keys() != routes.keys():
        errors.append("served visual: missing or unexpected actual route observations")
    units = {}
    for row in checks.values():
        if row.get("kind") != "served-visual" or row.get("required") is not True or not coverage(row.get("coverage")):
            continue
        oid = row.get("output")
        if isinstance(oid, str):
            units.setdefault(oid, []).extend(row["coverage"])
    if units.keys() != expected.keys() or any(
        len(units.get(oid, [])) != len(set(units.get(oid, []))) or set(units.get(oid, [])) != ids
        for oid, ids in expected.items()
    ):
        errors.append("served visual: required route/view coverage must match frozen web output")

# For affected display headings, freeze actual type review in the same receipt.
# This validates reported evidence, not pixels or the authenticity of captures.
HEADING_ROLES = {"wide", "narrow", "zoom", "intermediate"}

def heading_text(value):
    return " ".join(value.split()) if text(value) else None

def heading_lines(value):
    return isinstance(value, list) and bool(value) and all(text(v) for v in value)

def compact_heading(values):
    return "".join("".join(v.split()) for v in values)

def validate_heading_review(plan, receipt, checks, outputs, errors, required):
    if not (required or "heading_review" in plan or "heading_review" in receipt):
        return
    items = objects(plan.get("heading_review"), "heading review plan", errors)
    observations = objects(receipt.get("heading_review"), "heading review observations", errors)
    by_output = {}
    for hid, row in items.items():
        oid, route, copy = row.get("output"), row.get("route"), heading_text(row.get("text"))
        if (not LANDING_ID.fullmatch(hid) or not isinstance(oid, str) or oid not in outputs
                or outputs[oid].get("kind") != "web" or not landing_path(route)
                or not text(row.get("heading_ref")) or copy is None):
            errors.append(f"{hid}: exact web heading identity and copy required")
            continue
        beats = row.get("beats")
        if not heading_lines(beats) or compact_heading(beats) != compact_heading([copy]):
            errors.append(f"{hid}: planned semantic beats must retain full copy")
            beats = []
        views = objects(row.get("views"), f"{hid} frozen heading views", errors)
        actual = observations.get(hid, {})
        seen = objects(actual.get("views"), f"{hid} actual heading views", errors)
        if seen.keys() != views.keys():
            errors.append(f"{hid}: missing or unexpected heading renders")
        roles = set()
        wide, narrow = [], []
        semantic_view = False
        for vid, spec in views.items():
            role, mode, width, height, zoom = (spec.get(k) for k in ("role", "wrap", "width", "height", "zoom_percent"))
            unit = f"{hid}/{vid}"
            if (not LANDING_ID.fullmatch(vid) or not isinstance(role, str) or role not in HEADING_ROLES
                    or mode not in ("semantic-beats", "reflow")
                    or any(type(v) is not int or v <= 0 for v in (width, height, zoom))):
                errors.append(f"{unit}: invalid heading viewport, zoom, role or wrap policy")
                continue
            roles.add(role)
            if role in ("wide", "narrow", "intermediate") and zoom != 100 or role == "zoom" and zoom < 200:
                errors.append(f"{unit}: normal review at 100%, zoom review at least 200%")
            if role == "wide":
                wide.append(width)
                semantic_view = semantic_view or mode == "semantic-beats"
            if role == "narrow":
                narrow.append(width)
            if role in ("narrow", "zoom") and mode != "reflow":
                errors.append(f"{unit}: narrow/zoom review must allow accessible reflow")
            by_output.setdefault(oid, set()).add(unit)
            obs = seen.get(vid, {})
            if any(obs.get(k) != spec.get(k) or type(obs.get(k)) is not type(spec.get(k))
                   for k in ("width", "height", "zoom_percent")):
                errors.append(f"{unit}: actual heading viewport or zoom differs")
            if heading_text(obs.get("reading_text")) != copy:
                errors.append(f"{unit}: reading order or heading copy changed")
            lines = obs.get("rendered_lines")
            if not heading_lines(lines) or compact_heading(lines) != compact_heading([copy]):
                errors.append(f"{unit}: rendered lines must account for all heading text")
            elif mode == "semantic-beats" and [heading_text(v) for v in lines] != [heading_text(v) for v in beats]:
                errors.append(f"{unit}: rendered lines do not match frozen semantic beats")
            for key in ("browser", "font_face", "computed_type_ref", "capture_ref", "detail_crop_ref", "observed"):
                if not text(obs.get(key)):
                    errors.append(f"{unit}: missing actual {key}")
            if (obs.get("meaningful_breaks") is not True or obs.get("glyph_collision") is not False
                    or obs.get("clipped") is not False or obs.get("reflow_ok") is not True):
                errors.append(f"{unit}: line rhythm, glyph collision, clipping or reflow unresolved")
        if not {"wide", "narrow", "zoom"} <= roles or not wide or not narrow or min(wide) <= max(narrow):
            errors.append(f"{hid}: representative wide, narrow and zoom evidence required")
        if len(beats) > 1 and not semantic_view:
            errors.append(f"{hid}: multiple meaningful beats require a declared wide semantic-beat view")
    if observations.keys() != items.keys():
        errors.append("heading review: missing or unexpected heading observations")
    covered = {}
    for row in checks.values():
        if row.get("kind") == "heading-review" and row.get("required") is True and coverage(row.get("coverage")):
            oid = row.get("output")
            if isinstance(oid, str):
                covered.setdefault(oid, []).extend(row["coverage"])
    if covered.keys() != by_output.keys() or any(
        len(covered.get(oid, [])) != len(set(covered.get(oid, []))) or set(covered.get(oid, [])) != units
        for oid, units in by_output.items()
    ):
        errors.append("heading review: required rendered heading/view coverage must match frozen web outputs")

def validate(plan, receipt, plan_sha, artifact_root=None, redesign=False, landing_narrative=False, creative_examples=False, creative_geometry=False, served_visual=False, heading_review=False):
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
    validate_redesign(plan, receipt, checks, errors, redesign)
    validate_landing(plan, receipt, checks, outputs, errors, landing_narrative)
    validate_creative_examples(plan, receipt, checks, outputs, errors, creative_examples or creative_geometry or "creative_geometry" in plan or "creative_geometry" in receipt)
    validate_creative_geometry(plan, receipt, checks, outputs, errors, creative_geometry)
    validate_served_visual(plan, receipt, checks, outputs, errors, served_visual)
    validate_heading_review(plan, receipt, checks, outputs, errors, heading_review)
    return errors,optional

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("--expected-plan-sha256",required=True)
    parser.add_argument("--artifact-root",type=Path)
    parser.add_argument("--redesign",action="store_true",help="Require baseline redesign register and exact observed deltas.")
    parser.add_argument("--landing-narrative",action="store_true",help="Require landing narrative and actual comprehension report.")
    parser.add_argument("--creative-examples",action="store_true",help="Require final creative example fidelity and manual publication-size evidence.")
    parser.add_argument("--creative-geometry",action="store_true",help="Require reference-bound component geometry and actual comparison evidence.")
    parser.add_argument("--served-visual",action="store_true",help="Require actual served HTTP and browser style/layout review.")
    parser.add_argument("--heading-review",action="store_true",help="Require actual display-heading line rhythm and glyph fit evidence.")
    args=parser.parse_args(argv)
    try:
        raw=args.plan.read_bytes()
        actual=digest(raw)
        if not sha(args.expected_plan_sha256) or actual!=args.expected_plan_sha256:
            raise ValueError("plan digest mismatch")
        errors,optional=validate(read(raw),read(args.receipt.read_bytes()),actual,args.artifact_root,args.redesign,args.landing_narrative,args.creative_examples,args.creative_geometry,args.served_visual,args.heading_review)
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
