# Preflight receipt

Keep plan and receipt separate. Freeze a plan digest outside the receipt and pass it as expected value to the checker. The plan may include a real output SHA from a generated candidate export, before verification. A changed export gets a new plan/review. Use a private record; keep customer data and local evidence paths out of public docs.

Plan fields:

For applicable [AI interaction review](ai-interaction-review.md), add named required comprehension, recovery-state and/or human creative-review checks using the existing arbitrary check kinds and exact coverage; record actual reviewer/participant and outcome, or required HOLD. No standalone validator or claim that a structural pass saw a user.

For substantive marketing landing surfaces, add the [landing narrative review](landing-narrative.md) to the same plan and receipt, and invoke `--landing-narrative`. Required `landing-narrative` check coverage binds the mapped sections, routes and actual view/reader observations to the existing output digest and plan pin. It does not establish that screenshots or reader reports are genuine.

For redesigns of existing surfaces, add the [redesign acceptance register](redesign-acceptance.md) to the plan and matching observed delta rows to the receipt. Run the same checker with `--redesign`. The required redesign-delta check(s) cover exactly the inventory IDs across the applicable existing outputs. A plan with a redesign register is checked even without that flag. The checker cannot detect an unreported redesign, authenticate an owner, discover missing real-world features or verify the referenced observations.

For published creative examples, use the [creative example fidelity review](creative-example-fidelity.md) in the same plan/receipt and `--creative-examples`; the required check binds every final example, source/rights reference and actual publication-size/detail observation to its output. Structural PASS cannot establish realism, image rights or review authenticity.

For reference-bound physical examples, add [creative geometry](creative-geometry.md) to the same parent example and invoke `--creative-geometry`. Freeze exact source digest, named components and observed geometry/attachment/contact/material and crop checks; required coverage is per component and exact output. Structural validation is not visual or product authentication.

For a changed stylesheet-dependent web template, [served web-template integrity](served-web-template.md) extends the same frozen plan/receipt with `--served-visual` and exact actual HTTP/browser route/view coverage. Record effective CSP, MIME, loaded assets/font faces, computed properties, errors and template comparison, preserving unrelated security directives. No structural PASS claims browser proof.

For applicable hero/display heading edits, use [rendered display-heading review](rendered-heading-review.md) and `--heading-review` on the same frozen plan/receipt. Actual line text, representative widths/zoom, glyph fit, face and evidence references are required. This validates reported evidence, not visual quality.

- `artifact_id`, `revision`, `author` (nonempty strings).
- `outputs` (nonempty objects: unique id, kind, relative local path, exact lowercase SHA-256). Kind is pdf, deck, web, native, image or video; web/native may be an exported build artifact or archive. A deployed route is a separate actual verification boundary.
- `checks` (unique check id, output id, kind, required boolean, nonempty ordered coverage list of unique strings) describing actual expected units. For PDF pages/slides use physical indexes; for UI use explicit route/state/viewport/device/normal/reduced mode; for media time ranges/placements. Include all applicable extra checks beyond the minimum.
- Minimum required check kinds by output: PDF and deck `export-integrity`, `all-pages` or `all-slides`, `font-glyph`, `links-reading-order`, `accessibility-manual`; web/native `export-integrity`, `actual-viewport`, `states`, `font-glyph`, `accessibility-manual`, `motion-preference`; image `export-integrity`, `visual-render`, `safe-crop`, `text-legibility`, `alt-equivalent`; video `export-integrity`, `complete-timeline`, `captions-audio`, `accessibility-manual`, `motion-safety`. Add explicit cross-format parity when same publication exists in more than one surface. The validator checks the categories and frozen listed units, not whether you chose the right real denominator.

Receipt fields:

- `artifact_id`, `revision`, `plan_sha256` (exact plan bytes), `reviewer` (not the author).
- `results`: one row for each planned check (including optional), same id/output/kind, exact output sha256, ordered executed coverage list, explicit outcome (pass/fail/hold/not-applicable), method, environment, evidence_ref, observed. PASS must cover all planned units. FAIL or HOLD may report observed subset only (do not pretend missing coverage ran); required FAIL/HOLD/not-applicable prevents structural pass. Optional missing results are still invalid, optional non-pass visible. Use actual observations, not hypothetical "we would do X". Never fabricate evidence references. A source-only check cannot replace a planned actual-render or assistive check.
- Evidence artifacts: saved source and final digest, reports/logs, complete contact sheet and details, actual browser/device/assistive results/motion frames, independent reviewer note and any gaps. Re-use the engineering playbook's technical verification receipt for production/build/provider boundaries.

Use the checker with a separately pinned expected plan SHA and optional authorized artifact root. With no artifact root it only checks reported metadata, and explicitly reports that output byte verification was not performed. When verifying with an artifact root, relative paths must resolve inside it and content must match each plan output digest. This does not inspect the format; the actual evidence still needs human independent review. A checker that prints PASS only means the supplied structure and declared results are consistent with frozen coverage, not that the evidence is true, sufficient, accessible or released. Optional holds must stay visible. The [example plan](../examples/plan.json) and [receipt](../examples/receipt.json) are synthetic and deliberately NOT a publishable report; they demonstrate HOLD.
