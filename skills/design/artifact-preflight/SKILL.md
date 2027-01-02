---
name: artifact-preflight
description: "Routes cross-format creative deliverables to the right existing design skill and checks actual PDF, deck, web, app, image and video exports. Use when preparing to publish, checking missing glyphs, accessibility, motion, crop or broken exports, or asking what was really verified. Builds a private numbered owner review when requested. Returns evidence-bound preflight receipts and explicit holds."
---

# Artifact preflight

This is the final delivery boundary, not a redesign skill. First pick the correct craft from the [routing matrix](references/routing.md), preserve the product/brand and source. If the user requests only a draft or idea, do not manufacture a final export or claim a release. When the deliverable is ready for review, pin its exact revision and output bytes before checking them. A passing source test, a screenshot of a different version, a tool success message or a convincing mock is not proof the actual export works.

For an owner-requested multi-item review or before/after handoff, use the [private numbered owner review board](references/owner-review-board.md) to present all asks, extras, differences, limitations, actual evidence and pending choices against an exact pinned revision. It is a presentation of existing verification, not a release gate. The optional offline builder requires no added dependencies, accounts or publication; use it only when useful. Concept-only views remain visibly labeled, and neither the board nor prior review replies authorize release.

## 1. Plan the real checks

For materially affected AI-assisted decision, approval, uncertainty or recovery interfaces or consequential AI creative outputs, include the [AI interaction review](references/ai-interaction-review.md) in the existing plan and receipt. Freeze affected states, human comprehension/recovery observations and separate hard eligibility from aesthetic/model review; no new global gate on unrelated artifact edits.

For a technical, commercial or product marketing landing-page launch or substantive redesign that explains the offer, complete the [landing narrative review](references/landing-narrative.md) and run the same checker with `--landing-narrative`. Route existing copy/density, visual evidence and actual responsive review checks into one frozen receipt; a decorative visual or a source-only report cannot establish comprehension. A scoped copy fix, application dashboard or long-form research article is not automatically a landing-page redesign.

For a redesign of an existing surface, complete the [redesign acceptance register](references/redesign-acceptance.md) before implementation. Use the baseline inventory, owner-approved exact drops and observed before/after deltas within this same plan/receipt. Invoke the checker with `--redesign` for this task; missing baseline coverage, unapproved drops and differences between planned and observed deltas are HOLD. A new artifact or narrow fix that retains existing behavior does not require the whole redesign register, but any proposed removal still requires specific acceptance.

For final campaign/product/human examples in any published format, use the [creative example fidelity review](references/creative-example-fidelity.md) and `--creative-examples`. Require actual publication-size inspection and useful native-pixel detail crops, distinguish cleared photography/illustrative photoreal renders from labeled mechanics, and hold generic placeholder/cartoon or smoothed human imagery presented as finished examples. For every final generated or composited photographic scene (including covers and backgrounds), apply the same review's [physical plausibility before placement](references/creative-example-fidelity.md#physical-plausibility-before-placement): inspect the source asset at delivery scale and story-critical native-pixel detail before typesetting, require a fresh independent look, reject or replace impossible or ambiguous structures, and repeat the check on the exact final crop/render.

For a reference-bound physical product, hardware or other final photographic example, complete the [creative geometry review](references/creative-geometry.md) with `--creative-geometry`. Compare the whole image, final placement crop and actual native detail with the approved reference; count named components and distinguish intentional asymmetry/perspective from errors. Critical unknown or hidden details are HOLD, not fabricated repairs.

For a new or modified web hero/display heading (copy, type, tracking, line height or available width), use [rendered display-heading review](references/rendered-heading-review.md) and `--heading-review`: semantic beats where they fit, responsive reflow, actual loaded face and visible glyph separation, clipping and representative widths/zoom. A narrow type fix can need this review without a full redesign.

For a changed stylesheet-dependent web template, guide or publication, use [served web-template integrity](references/served-web-template.md) and `--served-visual`. Actual served HTTP security headers, MIME and loaded assets plus computed styles, font faces and desktop/mobile layout are mandatory evidence; an HTTP 200 or local source does not prove the browser applied CSS.

Before substantial visual design and affected visual edits, use the authorized private [visual preference library](references/visual-preference-library.md) to recall the brand's applicable approved/rejected examples and reasons; compare actual candidate against frozen recall before release review. Do not conflate one-off selection with durable preference, or store private examples in public Git.

Write the artifact/format, audience, target delivery path, revision, expected outputs and full coverage (all pages/slides, named breakpoints and states, motion modes, language/symbol sets, captions, destinations). Freeze the plan digest separately, before results. A changed source, export or published destination gets new proof. The [format-specific checks](references/preflight-checks.md) distinguish tests that inspect files, rendered appearance, user interaction, assistive technology, and final delivery. The [receipt contract](references/receipt.md) records evidence without claiming that a structural validator saw the artifact.

Use existing tools in the established workflow; do not install or send private content to an external renderer merely because examples mention a library. Keep private paths/data in private evidence. Route to information-design for figures, unslop for repetitive visual structure, polish for real interface captures and motion measurement, ux-animation for meaningful state changes, and existing media/design studio roles for their craft. Apply the portfolio's engineering verification receipt separately for production/source/hosted/device boundaries.

## 2. Review the actual output

- For paginated PDF/slide/report: count physical pages/slides from actual file, reconcile expected order, render **every** page or slide at delivery size, inspect contact sheet plus details, check fonts embedded or deliberate permitted fallbacks, glyph coverage and text extraction (punctuation, math, currency, non-Latin), test all links and reading order, compare PDF and HTML claims/figures if both exist. A glyph mapping, extraction test or PDF header check alone cannot catch an invisible/dropped glyph or clipping. Record whether the PDF is tagged and what accessibility evidence actually exists; never claim PDF/UA or accessible merely because a parser opened it.
- For web/app: run actual page/state at target widths/devices, inspect pixels and semantic tree, keyboard focus/interaction, zoom/reflow/contrast, accessible names and source equivalents. Validate no horizontal clipping, awkward long text, confusing held/loading states. Test normal and reduced-motion behavior on actual output; the reduced variant must preserve information, focus and interaction. Cite actual device/simulator/browser/route and version, not a generic promise.
- For images/video: decode final output with intended size/aspect, inspect all still panels or full timeline (not only thumbnails), crop/safe area, readable text, glyphs and fidelity. For video check audio/captions where relevant, pause/flash/motion safety and exact export format. Do not claim platform acceptance without actual observed readback.

No visual checker or automatic accessibility scan can stand in for manual review. A motion code flag is not a viewed reduced-motion path. For hearing/vision/accessibility tests and actual devices, record untested requirements as HOLD. Never claim conformance to WCAG, PDF/UA or another standard from these limited checks alone.

## 3. Fresh review and receipt

Have a fresh reviewer inspect the pinned deliverable against the plan (not merely the author’s source or claims), verify critical paths, and capture the exact outputs and observations. Each check records actual tool/runtime/viewport/device, evidence location, which coverage units were reviewed, explicit outcome and unresolved boundary. Re-run changed checks and retained regressions after fixes. A failed or missing required check remains HOLD, and optional unverified checks stay visible.

When a verified design failure or repeated review friction warrants a reusable improvement, follow the engineering
playbook's [evidence-gated learning loop](https://github.com/tatesocha/engineering-playbook/blob/main/skills/evidence-gated-learning/SKILL.md) from the existing
preflight receipt. Record the precise failure, compare the exact current before/after renders and interactions with the
approved baseline, and test a proposed skill change on untouched representative artifacts. Include applicable visual
quality, responsive layout, keyboard/accessibility, normal and reduced motion, retained behavior and actual delivery
checks; a faster or prettier result does not waive any of them. An independent reviewer may promote the tested skill
revision as a learning, not authorize release. Keep private captures and owner feedback in the existing private record.

Use the included standard-library structural checker only if helpful:
`python3 scripts/check_preflight.py plan.json receipt.json --expected-plan-sha256 <pinned-sha> --artifact-root /path/to/exports`
It verifies byte digests when an authorized local artifact root is supplied, plan coverage and required check reports. It does **not** render, test assistive tech, measure motion, judge visual quality, validate sources, or authorize publication. A structural pass is not release permission.

Return actual artifact and private proof receipt, preview where useful, and explicit open boundaries. If there is no actual render, do not describe the output as visually checked. Share the final URL/file only when the requested delivery is verified; report publish/upload/device gaps precisely.
