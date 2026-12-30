# Component selection and motion adoption

Read this when selecting an external UI primitive, component registry, animation engine or example for a real
interaction. It is an opt-in companion to [UX & Animation](../SKILL.md) and [Website motion developer](../../../studio/website-motion-developer/SKILL.md),
not another skill, a dependency list to install, a permission to pay, or a substitute for the project's own design system.

## 1. Pick the smallest tool that earns its place

1. Start from the user's task, current route and working component. Name the missing capability and the behavior,
   semantics, input paths, states, accessible names, focus, typography, spacing, colors and motion to preserve.
   Capture an actual baseline for the affected state and layout. For a redesign, use the existing
   [redesign acceptance register](../../artifact-preflight/references/redesign-acceptance.md); never drop a behavior
   because a different library cannot reproduce it.
2. Use native HTML/CSS, the existing UI framework and existing animation engine first. A static value, simple
   transition, already-installed primitive or native SwiftUI/UIKit/React Native control is the comparator.
   A browser-oriented React effect is not a native iOS component; do not add React, Tailwind, a canvas, or a
   second motion engine to a static site or native app just to import an example.
3. Select one exact interaction and at most one external alternative. The comparison must isolate its value:
   fewer task errors, lower review burden, reliable keyboard/touch behavior, clearer state or a meaningful
   signature scene. If the native comparator meets the need with less maintenance, retain it.
4. Check the exact repository, release/tag/commit, component file and dependency/peer-dependency tree, license
   and third-party asset notices; distinguish free library, source-available restriction and paid Pro tier.
   The public catalog below is reference only. Pin and review the license in the actual source before any copy,
   install or product integration. Keep required notices with the copied source and check compatibility with
   target repo visibility, redistribution, distribution channel, license and intended product. Unknown rights:
   HOLD. Do not copy component code, port restricted components, or auto-run a remote registry installer/MCP.
   Do not download paid source or acquire access without authorization.

## 2. Choose by interaction, not visual novelty

Official references checked 29 December 2026. License descriptions apply to these cited public upstreams and
not every fork, example, font, icon, premium asset or later version. The ordering is an adoption recommendation,
not a universal ranking or evidence that any package passed our product tests.

| Reference | Best-fit use and candidate priority | When to pass |
| --- | --- | --- |
| [affectUI](https://github.com/flohoeller/affectui) ([MIT free repository license](https://github.com/flohoeller/affectui/blob/main/LICENSE), [paid Pro/mobile](https://www.affectui.com/pricing)) | **High for AI product UI.** Single-file React examples for agent steps, costs, activity histories, tool calls and decisions. Reference status layout, evidence and error states before selecting one compatible free component. | This is a visual pattern, not an agent runtime, permission system, approved action or proof of execution. Keep the existing trusted records; no Pro imports without entitlement. |
| [NumberFlow](https://number-flow.barvian.me/) ([MIT license](https://github.com/barvian/number-flow/blob/main/LICENSE.md)) | **High for a rare, meaningful settled numeric change.** React/Vue/Svelte/JS display alternatives, locale-aware formatting and motion controls. | Don't animate active finance inputs, uncertain values, frequent metrics, or numbers read while comparing evidence. Native formatting and stable text win whenever clarity does. |
| [dnd-kit](https://github.com/clauderic/dnd-kit) ([MIT license](https://github.com/clauderic/dnd-kit/blob/master/LICENSE)) | **High when reordering independent items is a genuine user task.** Sensors and sortable behaviors with keyboard and screen-reader support to test, not presume. | Preserve the current native move controls. Dragging alone is not a complete interaction; no drag on approvals, irreversible transfer, or anything whose destination changes authority without a separate review. |
| [Motion](https://github.com/motiondivision/motion) ([MIT library license](https://github.com/motiondivision/motion/blob/main/LICENSE.md), [paid Motion+](https://motion.dev/plus)) | **Conditional engine.** Use the already-installed library for layout transitions, exit on unmount and gesture springs beyond simple CSS. | No second motion runtime; no premium package/AI Kit without separate rights and spend approval. Motion+ has separately gated access/terms, including special resale conditions even where its installed code is MIT. |
| [Bézier Easing](https://github.com/gre/bezier-easing) ([MIT license](https://github.com/gre/bezier-easing/blob/master/LICENSE)) | **Conditional small math utility** for sampling an approved cubic Bézier in JavaScript when numerical values are required. | CSS cubic-bezier values and existing engine easing are sufficient for normal interface transitions; don't import a solver for a static token. |
| [Animate UI](https://github.com/imskyleen/animate-ui) ([MIT + Commons Clause conditions](https://github.com/imskyleen/animate-ui/blob/main/LICENSE.md), [accessibility](https://animate-ui.com/docs/accessibility)) | **Conditional component reference** for primitives and indicators when the project already has the matching accessible base and animation stack. | Not plain MIT: no component redistribution or sale of the components themselves. Do not vendor a copy or port into this public skills marketplace. License/stack mismatch is HOLD. |
| [Magic UI](https://github.com/magicuidesign/magicui) ([MIT free repository license](https://github.com/magicuidesign/magicui/blob/main/LICENSE.md), [separate paid Pro terms](https://pro.magicui.design/license)) | **Conditional marketing reference** for a single signature section or narrative effect in a compatible React stack. | Don't use stock bento, shimmer, glow or gradient merely to decorate a scarce operating record. Pro templates and sections aren't part of the free repository license. |
| [React Bits](https://github.com/DavidHDev/react-bits) ([MIT + Commons Clause v1.0 conditions](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md)) | **Conditional marketing reference** for unusual text or background effects; test the chosen component's exact dependencies before copying anything. | Not plain MIT. Restrictions on selling, sublicensing and redistributing the components themselves include bundled/ported versions. Public skills, templates, library exports and code distribution need exact clearance; no vendoring here. Pro is separately paid. |
| [Liquid Glass React](https://github.com/rdev/liquid-glass-react) ([MIT license](https://github.com/rdev/liquid-glass-react/blob/master/LICENSE)) | **Low / experimental** for a justified single glass control or overlay that earns a realistic contrast and legibility comparison. | Not an Apple native implementation. Secondary content must never reduce primary readability. Upstream reports partial Safari and Firefox support for refraction; test across target browsers and use stable opaque fallback. No glass everywhere, no blanket blur and no new renderer for decoration. |

For pure visual inspiration use original design work and references, not a kit's generic visual language. One
signature effect can reinforce an already approved brand; changing the color of an imported template doesn't
make it distinct. Keep product semantics and component tokens in the product, not a third-party example.

## 3. Require evidence on the one real task

For AI review and approvals, use [AI interaction review](../../artifact-preflight/references/ai-interaction-review.md):
show actual source/revision, permissions and state. A confirmed input press, submitted proposal, held, timed out,
unknown, independently verified and completed are different states. The presentation cannot turn missing records
into completed work, expose someone else's evidence, approve an action, or retry an outcome of unknown status.
Use static, redundant text with meaning independent of color, icons, motion or screen-reader announcements.

For changing numbers, validate exact displayed value, signed/currency/percent units, locale, rounding and
denominator against the approved data; preserve text for screen readers and copying. Never roll a missing
forecast to zero or a modeled forecast to an actual. Unknown or held remains explicit. Stable tabular widths,
rapid updates, negative and zero crossings, locale/RTL, reduced motion and no layout shift need real tests.
Use [information design](../../information-design/SKILL.md) when values express operating evidence rather than mere feedback.

For drag/reorder, test the same final order with pointer, touch, keyboard and single-pointer buttons/menu
non-drag alternatives; announce meaningful moves with focus retained, cancellation, disabled/drop-rejected and rollback.
Check rapid reorder, empty/overflow, resize, assistive technology and independently confirmed persisted state.
No required long press or precision drag, no hover-only affordance, no cosmetic optimistic claim for consequential
actions. Use the existing [mobile rules](mobile.md) on phones/tablets.

For motion or visual material, follow the existing timing, frequency and reduced-motion rules. One primary
motion at a time. No animation on repeated keyboard actions. Normal and reduced-motion paths reach identical
semantic final state; no animation dependency failure hides content or disables controls. Test pointer, keyboard,
touch, interruption, focus restore, contrast on real background, scroll/back/forward, resize, no library execution
and fallback. Use native CSS for simple transitions. Capture actual rendered states, not examples shipped by the
library. For heavier visuals, the website motion developer's same-route before/after budget requires actual
transfer, main-thread, frame, memory, layout shift and interaction measurements on appropriate devices. Do not
claim universal performance or accessibility from an upstream demo.

## 4. Record one conditional decision

| Field | What to record in the existing artifact/project evidence |
| --- | --- |
| User task / retained behavior | Route/state, frequency, actual baseline, approved design and any specifically approved tradeoff |
| Candidate scope | One native comparator and one exact reference, version/component, dependency/asset details, license and copy rights |
| Evidence criterion | Which outcome or defect changes the decision, actual route/viewport, normal/reduced-motion, a11y and appropriate baseline cost/performance comparison |
| Outcome | Keep native / reference only / test candidate / adopt candidate / HOLD with reason; missing required proof is HOLD |
| Handoff | Actual artifacts, existing test and independent review evidence, source/asset revisions, changed files, ownership and rollback |

Use [artifact preflight](../../artifact-preflight/SKILL.md) for the existing final proof and [polish](../../polish/SKILL.md)
for the exact rendered result. This companion does not add a second release gate, a package allowlist, a product
integration, or proof of an accessible device/browser implementation.
