# Artifact preflight

<!-- text-only -->

Choose the right skill pairing and verify what was actually exported, whether the deliverable is a report, slide deck, site, app, image or video.

```bash
npx skills add tatesocha/design-skills --skill artifact-preflight
```

## What it does

- Routes the task to one lead and only necessary specialists; [routing registry](references/routing-registry.json) covers all installed skills, with a separate [feedback playbook](references/feedback-cases.md).
- Checks PDF/deck physical pages, actual fonts and glyphs, export format, visual crop, actual accessibility and motion behavior; records what was truly observed.
- Binds a review receipt to the exact plan and artifact, without treating a structural checker as release or conformance proof.

Use [routing](references/routing.md), [preflight checks](references/preflight-checks.md), [receipt fields](references/receipt.md) and the [skill](SKILL.md). No dependency beyond Python 3 for the optional stdlib script.

```bash
python3 scripts/check_preflight.py plan.json receipt.json --expected-plan-sha256 <pinned-sha> --artifact-root /path/to/exports
```

The script is structural only. Real evidence, source checks, rendering, assistive technology, motion, actual device and release remain separate. Do not use public deployment as a test or publish without authorization.

## Try it

```text
/artifact-preflight check my final research PDF and web counterpart: glyphs, figures, links, mobile and exact exports
/artifact-preflight final visual QA of a carousel and actual native app motion
```

## Pairs with

[information-design](../information-design/) for evidence exhibits and [polish](../polish/) for actual visual/interaction checking. Other pairings come from the routing matrix, not an instruction to load everything.

Original skill, reference-only external docs. No third-party code, artwork or data copied.
