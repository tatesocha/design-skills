# Redesign acceptance: preserve, change, drop

Use for an existing site, app, view, media sequence or other redesigned artifact, not for a wholly new artifact or a scoped copy/bug fix that preserves behavior. A small fix that would remove an existing visible behavior still needs specific owner acceptance of that drop. A request to make something cleaner, or approval of a visual option, does not authorize silent feature loss.

## Before designing

1. Pin the actual baseline revision, reachable routes/artifacts, normal and reduced-motion states, platform/breakpoints and approved product/brand references. Capture actual screenshots, interaction/motion frames or recordings and relevant regression evidence. If a baseline cannot be seen, label the absent proof and hold claims of redesign parity; do not infer behavior from a still.
2. Inventory meaningful baseline items individually. Include visible motion/transitions (easing, trigger, color changes, reduced equivalent), color/tokens, functionality and actions, mobile/platform/loading/error/empty states, accessibility including focus and keyboard, copy/SEO including URLs/metadata, and assets (rights, crop, fidelity). Identify each item/surface and real baseline evidence. A category that genuinely does not apply needs a specific reason; do not use it to conceal an untested surface.
3. Classify each item **preserve**, **change**, or **drop**. Write the target behavior and, for modifications/removals, what improves, the reason, downside, alternative (including retaining the baseline), and owner tradeoff. Split a partial removal into its own drop row; a replacement that loses a behavior is not just a restyle. New functionality gets a separate scope and test, never invented as existing.
4. Present the tradeoff before implementing a drop. Specific owner acceptance must bind the baseline revision, exact candidate revision/spec and the item/decision, with the actual decision reference. No inferred agreement, stale approval or approval of a neighboring item. Default to preserve if no approval. If the candidate revision changes, recheck the exact decision; do not silently replay permission. The record does not authorize unsafe, inaccessible or unauthorized production changes.

For a website refresh, inventory signature illustration/photo or cityscape as an individual asset (not a generic “assets preserved” row), and the header fade, scroll reveal and each independent signature transition as separate motion rows including trigger, threshold, before/during/settled frames, reduced-motion fallback and interaction. A loss of one is a drop even if a neighboring animation survives. Keep the existing artwork unless an authorized change/drop is documented. Compare the actual route including the first heading and downstream states; use [rendered display-heading review](rendered-heading-review.md) for affected headings. A styling edit cannot justify clipping or substitute a source CSS change for visual proof.

Example (fictional): preserving a color transition on desktop and its reduced-motion equivalent preserves identity; replacing the easing is a change and needs a clear benefit/regression check; eliminating the meaningful transition altogether is a drop requiring acceptance. A static preview alone cannot establish any of these outcomes.

## Actual comparison and one receipt

After building, inspect the same baseline/candidate states and viewport/device/motion modes. For an existing operational UI,
record a matched-state setup before comparing: exact fixture/data revision, ordering, active filters, role,
selection, scroll position and viewport, including the relevant platform and motion mode. Replay the same
setup on both builds; deliberately changed inputs or behavior need an explained task impact and the existing
approved change/drop decision where applicable. Do not make the candidate look better by choosing a different
dataset, role, scroll point or convenient viewport. Repeat with a second relevant state (for example another
filter, role or selected item) and verify the approved cue or interaction still works. If the state cannot be
matched or the secondary path cannot be observed, record the discrepancy and HOLD the parity claim.
The [pinned reference checklist](https://github.com/LeoStehlik/no-slop-ui/blob/50a6a729f009597b3d1b992af475c455bec777ba/examples/review-checklist.md)
informed this comparison refinement; the existing register, not a new gate, owns the evidence.

Reconcile every frozen item as observed preserve/change/drop (unobserved is HOLD, never synthetic "same"). Record actual before/after screenshots or frame/video links, applicable behavior tests and mismatch. Any unexpected drop or mismatch returns to fix or explicit re-planning/acceptance. Retain prior tests and reproduce regressions at entry points; audit equivalent surfaces. Distinguish source, renderer, device, assistive, release and live verification boundaries. Neither source comparison nor a screenshot proves interactive parity.

Extend the existing [preflight plan and receipt](receipt.md) rather than creating a new release authority:

- Plan `redesign`: `baseline_revision` distinct from plan `revision`, accountable `owner`, `inventory` rows with unique `id`, `category` (motion, color-tokens, functionality, platform-states, accessibility, copy-seo, assets), `surface`, `before`, real `baseline_evidence_ref`, `planned` (preserve/change/drop), `target`. Include `reason`, `value`, `risk`, `alternative` for change/drop. Drops also include `approval` with `owner`, `baseline_revision`, `candidate_revision` matching plan revision, `item_id`, `decision: "drop"`, and actual `evidence_ref`. For nonapplicable categories only, optional `not_applicable` maps category to specific reason. Freeze after owner decision, before final verification; missing prior acceptance means retain.
- Required check(s) named by kind `redesign-delta` link to actual candidate output(s) with frozen coverage of each inventory ID exactly once, and the usual preflight result evidence. Receipt `redesign` contains one row per inventory ID: `id`, `observed_delta`, `after_evidence_ref` and actual `observed` description. No missing, duplicate or extra rows. Result must be PASS on exact required coverage; mismatch or HOLD is not accepted.
- Invoke existing checker with `--redesign` and the separately pinned plan SHA. A register also activates structural checks without that switch. The switch is required for known redesigns; a validator cannot discover that a task omitted its redesign classification. It cannot independently authenticate approval or inspect screenshots, determine completeness of inventory or infer authorization to merge/deploy. A fresh reviewer must compare actual baseline and candidate to the scope and documented owner decision. Preserve independently valid accessibility and safety requirements even if a drop was accepted.

Communicate in brief: what improved, what stayed, what changed or was dropped and why, owner decision reference, before/after evidence and unresolved boundaries. Do not imply completeness from partial observations.
