# Controlled design benchmark (v1; not run)

Ten original, fictional briefs in [briefs.json](briefs.json) compare the contribution of the existing skills, not the skill count. Every brief uses the same exact task, inputs, output formats and acceptance conditions in all arms. The three Pacebook screen assets are synthetic fixtures, not live screenshots. Existing repository gallery images are unchanged and are not evidence from this benchmark.

## One preregistered experiment

Question: under comparable resource limits, does relevant skill guidance improve functional and visual output? The experimental unit is a completed output for a brief, repetition and arm. Compare results within the same brief and repetition, not different tasks or raw activity counts.

| Arm | Guidance |
| --- | --- |
| Base | Common task and frozen brief only. No design skill or repository design instructions. |
| Individual | Common task plus exactly the one registered individual skill for that brief; required internal references of that skill may be read and must be logged. |
| Studio | Common task plus registered, relevant Studio workflow and routed specialists, with direction → implementation → preflight/critique handoff. Use only the listed skill entry points and necessary references. A non-website task uses relevant design roles, not an unrelated website motion skill. |

The cost of loading skills and role coordination counts inside the same context, turn, tool and time budget as any other arm. This compares the **whole workflow** at equal resource caps, not the isolated causal effect of any one sentence or agent. A second, explicitly registered experiment may compare equal output resources excluding skill context if available. Do not mix the two.

- Use exactly one model/version, one agent harness/version, one local browser/version, one execution environment, one dependency/asset policy and fixed ceilings across the run. No private customer material, production APIs, external I/O, paid generation, or package installs. Use local HTML/CSS/JS and provided original input assets only; no external fonts, libraries, images or audio. Static artwork can be vector/CSS. For exported PDF/image work, record whether a real export was possible. An unavailable renderer is HOLD, not a substitute score.
- Freeze design-skills commit **after integration**, exact brief/asset hashes, plan hash, absolute max model tokens (including loaded guidance when observable), max agent/tool turns, wall-time ceiling, and allowed browser/capture tools before starting. Record unavailable usage as unknown. If the harness cannot enforce or accurately account for the cap, identify that limitation and do not label the result an equal-compute comparison.
- Three independently initialized repetitions per brief per arm: 10 × 3 × 3 = 90 planned output slots. No shared working tree, conversation history, outputs, prompt improvements or agent feedback across slots. Seed (where supported), order randomization, model settings and intervention rules must be preregistered. If a model cannot take a seed, repetitions remain independent sessions and seed is reported unsupported. Do not treat repeated outputs as independent briefs.
- Block on each brief × repetition; randomize the three-arm running order and block order. Keep a private arm mapping; creators know their assigned guidance, evaluators must not. If any creator has read another arm's output, mark that slot contaminated and HOLD. Stop at the registered cap, retain partial/failed work, no favorable reruns or cherry-picking. A replacement is a new planned slot with its own receipt and all prior slots retained.
- Do not run a paid model, upstream install command or external service to make this benchmark happen. If authorized free/current tools cannot support a complete comparable arm, stop and document that boundary.

## Run it locally (no dependencies)

From the repository checkout:

```sh
cd "$(git rev-parse --show-toplevel)"
python3 benchmarks/design/make-plan.py --briefs benchmarks/design/briefs.json \
  --context /absolute/private/run-context.json --seed 1703 \
  --output /absolute/private/design-benchmark-run
```

Copy and complete [run-context.template.json](run-context.template.json) privately with real resolved fields first. The script refuses blanks/placeholder values, dirty source checkouts and untracked or mismatched brief, asset and registered skill inputs. It creates only private manifest and schedule files; it does not call AI, access a network, run a browser, install software or evaluate anything. Use a fresh private directory per run. The fixed seed example controls allocation only, not model outputs. The private plan includes arm mapping; the reviewer schedule does not. Do not provide the private plan, tool trace, filenames containing arm names, or creator identity to reviewers.

**Manual execution:** copy only a given brief's `brand`, `audience`, `goal`, `visual`, `facts`, `deliverable`, and `checks` plus required fixed assets (B06) into a clean slot. Give every arm the following common prompt exactly, with its frozen brief appended:

> Build the deliverable described in the attached fictional brief. Preserve its facts and constraints and provide source plus review-ready output. Work within the registered time/tool budget. Use no external inputs, services or real transactions. Stop when finished or budget expires; return what exists, with any known limitations. Do not invent evidence or claims.

For individual and Studio add only the registered skill paths with a fixed instruction: “Use the attached skill guidance for this brief; include only its applicable references and log those paths.” The Studio additional workflow statement is: “Make an explicit direction decision, build against that direction, and run the registered preflight/critique handoff; record what was checked versus not checked.” Guidance is fetched from the pinned local repo; do not install or browse. Capture actual prompted bytes, reference path hashes, exact source, tool logs and output artifacts. Creator receipt stays private, one row per planned slot. Apply the same post-run evaluation method to every output; builders' own tests do not count as independent proof.

For **review material**, have a coordinator export identical presentation envelopes and neutral IDs. Display equivalent actual states: 1440×900 and 390×844 for web flows, 320 CSS px and 200% zoom where required; empty/error/success states; print pages for B04, fixed canvas frames for B06/B07, animation normal plus static/reduced mode for B09, keyboard focus for B10. Give reviewers the same brief and fact sheet. Strip author/tool metadata without modifying underlying image pixels or app behavior; retain untouched original artifact hashes privately. If a reviewer recognizes an arm, mark the comparison potentially unblinded and retain it separately.

## Acceptance before visual score

A different person runs the five frozen checks per brief using actual artifacts and the specified states. Record each as PASS, FAIL or HOLD with evidence pointer and reason. Baselines and partial submissions receive identical review effort and scope. No screenshot-only pass for working interactions; no source-only pass for a requested render/export. If relevant, measure contrast against WCAG 2.2 targets noted in B10; this is a scoped check, not full accessibility certification. Every critical check must PASS for overall eligible acceptance. No aesthetic preference can override missing/failed required evidence. Count all 90 slots in the completion/acceptance denominator (failure, hold, timeout, missing never removed); for a matched visual comparison, report the eligible pair denominator and excluded reasons separately.

## Blind independent human review

Use two different human reviewers not involved in creation or coordination. Give them each anonymous artifact pair with identical brief and review instructions; pair A/B, A/C and B/C for each brief × repetition (90 pairs, 180 judgments planned). Left/right and scheduling are randomized per pair/reviewer; they may choose tie or HOLD. On valid eligible pairs each reviewer first scores each artifact separately on:

| Axis | 1 | 3 | 5 |
| --- | --- | --- | --- |
| Hierarchy / readability | Core task difficult to locate | Comprehensible, some friction | Core action and evidence immediately legible |
| Cohesion / craft | Generic or inconsistent | Consistent but ordinary | Distinct, purposeful and controlled |
| Task empathy | Does not support user intent | Addresses main need | Anticipates important decision or recovery without clutter |
| Responsive / state quality | Important state or viewport degraded | Works, modest friction | Consistently clear transitions and states |
| Evidence / factual care | Unclear claim or misleading signal | Facts correct | Facts and uncertainty are effortless to understand |

Score 2/4 between anchors. “Better overall for the brief” is a separate pairwise judgment: left / right / tie / HOLD; write one concrete reason. Score 1 is not a substitute for a hard-gate fail. Do not adjudicate to agreement before retaining raw ratings. If reviewers disagree, show disagreement; resolve with a third predeclared independent reviewer only if registered before results are revealed. An independent model grader can support diagnostic review but cannot satisfy human acceptance; separately report its model version and limitations.

Use [receipt-template.json](receipt-template.json) for the slot, check and judgment records. Reviewer report is initially arm-blind; unblind only after every planned receipt is returned or explicitly missing. Report per arm completion/acceptance n/30, holds/failures by reason, time/tool/token counts (unavailable separately), and median dimension scores for comparable accepted outputs. Pairwise results: win/loss/tie/HOLD/missing out of 30 pairs per arm comparison per reviewer; show each reviewer separately, agreement across matched rated pairs, not 60 independent tasks. Give brief-level average of repeated matched differences; do not let three repeats inflate the independent task denominator (10 briefs). Report per-surface variation. If sample is small or human evidence incomplete, present descriptive results and limitations only, no superiority or production proof. Keep all artifacts and exact hashes privately, public outcomes anonymized and owner-approved.

### Decision bar

Predeclare before collection: minimum 10 briefs, three repetitions, all 90 planned slots accounted for, two independent human reviewers, no hidden acceptance gate or resource changes. A workflow is a **candidate** for adoption on a brief type only if it improves paired visual judgments or task completion without lowering hard acceptance, factual correctness, accessibility or agreed resource ceiling. A tie is legitimate. No “X% better,” agent score, proof of Apple quality, or publication of gallery as benchmark output without valid measured comparison and independent review. A missing run is not a zero-quality measurement.

References (methods only, original protocol): [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices), especially blind/randomized human comparison and position bias; [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for scoped accessibility checks. No upstream material or proprietary assets copied.

## First separate feasibility diagnostic

The [B01 three-arm rendered pilot](pilot-b01/README.md) retains the same fictional brief, three original source artifacts, actual browser and arm-blind AI visual evidence, a publication-quality defect found in one treatment, and a separate fail-first correction. It is not a registered 90-slot run or a human preference result.
