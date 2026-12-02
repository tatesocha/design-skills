# scripting-voice
<!-- text-only -->

Writes the words Tate says on camera so they sound like him: short, plain, true today, no hype.

```bash
npx skills add tatesocha/design-skills --skill scripting-voice
```

Add `-g` to install it for every project, or copy this folder into `~/.claude/skills/` (Claude Code) or
`~/.agents/skills/` (Codex).

## What it does

- Writes each line from its job: the hook, the line to camera, the voiceover over the screen, the ask at the end
- Cuts what never passes his voice check: hype words, overclaims, unmeasured results, orders to the viewer, urgency
- Adds what he adds (his own practice, the stage words, threes, a give at the end), fits the script to the clock, and
  reads every line out loud before handing it over

## Examples

Draft lines, and the versions Tate approved:

| Draft | Approved |
| --- | --- |
| I stopped trusting the word done. | I don't trust the word done on its own. |
| The rule that saved me the most rework. | The rule every one of my agents works by. |

`references/edits.md` has the rewrites that got drafts to his voice, and `references/lines.md` has his approved lines
for each job.

## Try it

```text
/scripting-voice a 35 s main reel on how my agents hand me decisions
/scripting-voice this script sounds salesy, rewrite it in my voice: script.md
```

## Make it yours

It's tuned to Tate. To make it sound like you, swap `references/lines.md` and `references/edits.md` for your own lines
and your own rewrites of AI drafts, then swap the known-answer cases in `evals/` for cases from your own reels and test
the change (below).

## Test a change

`evals/` holds two cases with known answers: a brief or a draft as the input, and the lines Tate approved, which only
the graders see. Run them before keeping a change to the skill:

```bash
node scripts/eval.mjs scripting-voice outcomes
```

That's from a clone of this repo. `evals/README.md` has the command for anywhere else and where each case came from.
Never copy their lines into `references/`, or the test stops meaning anything.

## Pairs with

[reel-plans](../reel-plans/), which calls it for every script, and
[claude-editing](../claude-editing/).
