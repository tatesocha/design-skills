# Evals

Two cases with known answers (lines Tate approved for camera), plus the trigger cases every skill in this repository
carries. Each case is a folder in the `claude plugin eval` format: `prompt.md` is what the tested session sees, and
`graders/` holds the checks. The approved lines live only in the graders. None of them appear in `references/`, and
the eval sandbox stops the tested session from reading this folder, so the skill can't copy the answer.

## Run them

From a clone of design-skills:

```bash
node scripts/eval.mjs scripting-voice outcomes
node scripts/eval.mjs scripting-voice triggers
```

Anywhere else, point Claude Code at this skill's folder:

```bash
claude plugin eval <path to scripting-voice> --case 'outcome-*' --no-publish
```

Outcome runs add a baseline arm with no skill, so the report shows what the skill adds over a plain agent. Each case
runs three times. Use a strong judge for the voice cases (`--judge-model sonnet` or better). Keep a change to the
skill only if its scores go up and it stays ahead of the baseline.

## The cases

| Case | Input | What it tests | Where the answer came from |
| --- | --- | --- | --- |
| `outcome-done-needs-proof` | A brief of facts for a 35-second main reel | Writing his voice from nothing: matching screen and spoken words, beats in threes, a give at the end | The Week 2 Reels batch ("done needs proof"), approved by Tate on 23 Nov 2026 |
| `outcome-hooks-rewrite` | Three draft lines with an overclaim and an unmeasured result | Making lines true today without losing their shape | The same batch: the drafts and the versions that passed the voice check and his approval |

These are approved lines, not filmed takes. Once Tate films, swap in cases built from his takes (a draft or brief as
the input, what he said on camera as the answer), and never copy a case's lines into `references/`.

## Results

Not run yet: these cases are new with the rewrite for Tate's voice (2 Dec 2026). Run them from a terminal signed in to
Claude Code and record the scores here.
