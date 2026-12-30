---
name: website-motion-developer
description: "Develops cinematic web motion for approved site directions: hero reveals, scroll narratives, layered transitions and justified 3D. Use for website motion implementation, storyboard or performance review; consumes creative-production-studio assets. For everyday buttons, modals and app feedback use ux-animation."
license: MIT
---

# Website motion developer

Motion should improve the story or convey a real product transition. Do not make every element animated.
Read [the studio contract](references/studio-contract.md). Use existing UX Animation for routine interactive feedback.

## Decide what moves

Read the approved direction and existing project stack, accessibility rules and behavior. Inspect the current
route at phone and desktop sizes. Keep user-facing functionality, navigation, semantic text and focus intact.
For a motion-only review, do not implement changes. For a build, use approved assets and existing framework;
an unapproved scene may be prototyped using placeholders if that is in scope, never exposed as a final site.

Map each scene: section/trigger, purpose, initial/final states, visual duration or scroll range, what directs
attention, interrupt/reverse behavior, static endpoint, mobile treatment, reduced-motion behavior and failure
fallback. One signature scene may earn richer motion; supporting transitions stay quiet. A recurring action
gets immediate feedback and no unnecessary cinematic delay.

## Implement with a performance and accessibility budget

Start with browser-native CSS/no new dependency. Use an existing animation library only for a need that CSS
or the existing stack cannot address. Canvas/WebGL/3D is justified only by the actual story (for example a
product whose individual parts must move); prefer a static image or a short lightweight clip when it communicates
the same thing.

Never hide content until an animation finishes, require scroll hijacking, trap focus, block the CTA or make the
main thread depend on animation completion. Start from the readable final state and progressively enhance.
Reduced motion disables nonessential transitions and scroll scrubbing; mobile can use a distinct simpler
composition. Respect visibility changes, input interruption, resize, back/forward, and unmount; release listeners,
observers, animation frames and resources.

Before adding heavy assets, capture baseline load/interaction measurements on the actual target route. Define
explicit budgets for transfer, LCP, interaction/INP proxy, layout shift, frame time and memory appropriate to
the app/device. Record tooling, device/browser, viewport, cache/network and measurement protocol; do not
promise universal thresholds or field Core Web Vitals from one local trace. Avoid competing with essential
content for network and main-thread time. If the scene exceeds the agreed budget or a usable fallback is
missing, simplify it before adding polish.

When a proposed scene uses an external component or animation library, read the
[component adoption companion](../../design/ux-animation/references/component-adoption.md) before selection.
Use the same scene budget and actual baseline; a catalog or paid demo is not a dependency approval or proof.

## Verify on actual routes

If refreshing an existing route, [redesign acceptance](../../design/artifact-preflight/references/redesign-acceptance.md) requires per-scene before/after evidence: separate header fade, scroll reveals and signature artwork/animation, not one aggregate motion row. Inspect actual trigger, intermediate, settled and reduced-motion states. For affected display headings, use [rendered display-heading review](../../design/artifact-preflight/references/rendered-heading-review.md) and verify readable line breaks, spacing and glyph integrity through transitions; do not hide or clip the heading.

Use the existing test harness; test normal, reduced-motion, keyboard, touch/mobile, resize and rapid interruption.
Check a failed/slow asset, no animation library execution, back/forward and repeat entry/exit. Compare screenshot
or frame samples at initial, intermediate and final state; test the CTA and navigation with animation active.
Measure before/after under comparable conditions, and inspect dropped frames/long tasks on the target devices.
Browser emulation is not a physical-device test. A blocked browser/device, missing measurements, or unapproved
asset stays explicitly held; don't invent a pass. Route final design critique to Impeccable or taste-skill when
available and preserve existing regression tests.

## Deliver

Record scene IDs, verified exact asset versions, implementation paths, fallback states, measurements and test
results in the studio contract. Include a before/after capture if available. State what was not checked.
If asked only for a storyboard or concept, deliver the scene map and evaluation proposal without code.
