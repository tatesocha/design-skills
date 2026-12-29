---
name: information-design
description: "Plans truthful charts, maps, evidence graphs, tables and long-form exhibits for reports, decks, dashboards and sites. Use for operating views, forecast versus actual, metric audits or repetitive exhibit cards. Routes UI polish to unslop and polish; keeps sources, uncertainty and accessibility explicit."
---

# Information design

A reader should understand what a figure proves, what it does not prove, and why this particular form makes the answer easier to see. The job is evidence communication, not filling pages with visuals. This is a cross-format gate: apply it whenever a research paper, report, presentation, dashboard or website contains data, metrics, or explanatory exhibits. Keep the established identity, typography and source material.

## 1. Frame before styling

- Identify the audience, decision and question. State the specific conclusion (or open question) without upgrading its certainty. If the question can be answered with a sentence, do not draw a figure.
- Recover the source and definitions. For observed or derived data establish unit, population, numerator/denominator where applicable, period, grain, aggregation, missingness, uncertainty and comparison basis. Mark proposed, hypothetical and unknown states distinctly; zero is not missing, a forecast is not an observation, acceptance is not deployment and correlation is not causation.
- Write a figure ledger before generating the artifact. One row per exhibit, with stable ID, reader question, evidence class, sources and as-of dates, quantitative semantics (when there are quantities), chosen form/family and rationale. [Ledger format](references/exhibit-ledger.md). Use the same IDs in the manuscript and figure captions. An unknown metric is not a numerical chart; present the gap or planned test instead.

## 2. Choose the visual language by the relationship

Use the [decision table](references/decision-table.md) for chart, diagram, exact table, statement or no figure. Pick the smallest encoding that explains the evidence. For comparison prefer common-position marks; bars use a zero baseline. For trend use meaningful time intervals. For exact lookup or exceptions use a table; for uncertainty use intervals and method; for relationship or lineage choose labeled edges, for ordered interactions a sequence/swimlane, for state/permission a transition or decision table. Do not use a pie for unrelated totals, a funnel for unrelated populations, or an arrow to claim causation without evidence.

For operating evidence views (territories/floorplans, forecast versus observed, relationship graphs or exception trace), read [operating evidence views](references/operating-evidence-views.md). Start with the same-record native table or SVG and choose a library only when interaction serves the decision; preserve independent readback, scope, missingness and authorization.

Apply existing [unslop](../unslop/SKILL.md), especially identical card kits and decorative chart marks. Use [polish](../polish/SKILL.md) for legibility, spacing and state checks. Where necessary labels, focal relationship or contrast are the observed problem, apply [visual hierarchy](../artifact-preflight/references/visual-hierarchy.md) with [color-analysis](../color-analysis/SKILL.md) and keep shared scales, meaningful equal-weight comparisons, units and source notes. In repository/whole-marketplace contexts the social-media infographic-and-data-viz skill has chart integrity guidance and taste-skill has diagram patterns for marketing pages; if installed, consult them, but do not require those packages or import marketing rules that contradict research citations and figure captions. See [source guide](references/source-guide.md) for additional primary references. Do not install tools or send datasets to external chart services without explicit authorization.

## 3. Treat the document as a sequence

Map the entire page sequence, not just one panel. Establish a hero exhibit or opening takeaway, then alternate evidence forms when questions change: model/structure, observed data, exact exception, worked record, method, and reader action. Use spacing and narrative rhythm instead of adding decoration. Do not default to rows of equal boxes or dashboard cards for prose, data or architecture. Repetition is legitimate when shared scales or identical fields make a comparison easier (for example small multiples); otherwise the third consecutive same-family exhibit is a review hold until the sequence is reconsidered. Do not swap a true comparison into arbitrary forms merely for variety.

Build every figure from actual sourced data or explicit conceptual/hypothetical material; distinguish visual grammar (what geometry encodes) from decorative chrome. Retain editable SVG/chart/diagram source or the underlying data and reproducible calculation. Keep units/denominators, labels, source/date, compact captions and qualifications at the figure. Place broad methods once, rather than crowding every footer.

## 4. Review before publication

- Content proof: re-read each figure against its exact claim and source; verify arithmetic, scale, units, missing/unknown state, comparator, uncertainty and dates. Reject invented figures, unsupported causal arrows and unlabelled illustrative examples. A source link is not proof of the claim; check the source and scope. Keep detailed data or described values available to assistive technologies for complex images. Use contrast and redundant encodings; color alone cannot carry status.
- Artifact proof: render the actual document or screen at intended size, inspect every exhibit at readable scale, then inspect a full page contact sheet/document sequence. On responsive web check narrow and wide views for clipped text, legibility, keyboard access and local overflow; on PDF/decks inspect every page/slide and links, not just the first. The checklist catches layout repetition even when exhibit family names differ. No image-only guess can substitute for the actual output.
- Fresh reviewer: give the artifact, ledger and source references to someone who did not design it. Ask what claim each exhibit makes and which evidence they can verify, check the whole shape, challenge min/max, uncertainty and status, and capture their result against the exact revision. Fix failures and repeat. When the renderer, actual data, source, independent reviewer or device cannot be accessed, report that boundary as HOLD; never call a static check a visual pass.

## Deliver

Return the artifact plus the exhibit ledger, editable source, data/source references and review evidence (what was actually rendered/reviewed, what remains held). The optional offline script `python3 scripts/check_exhibits.py ledger.json` from this skill folder checks structural completeness and repeated-family warning gates; it does not inspect visual output, validate source facts, decide causality, or authorize release. Do not claim completion from a validator alone.

For final PDF, deck, web, image or video exports, use [artifact-preflight](../artifact-preflight/SKILL.md) for exact artifact/coverage, font/glyph, accessibility and motion receipt boundaries. Do not substitute it for the exhibit ledger.
