# Working in design-skills

A public marketplace of design, marketing and content skills for Claude Code, Codex and any agent that reads
`SKILL.md`. People arrive looking for one skill, so the READMEs come first and links must never break.

## Where things go

- `skills/<shelf>/<name>/`: the 27 core skills on five shelves (`design`, `drops`, `editing`, `qol`, `studio`). Each has
  `SKILL.md` for the agent, `README.md` for people, `examples/` for pictures, and `references/`, `scripts/` or `kit/` for
  the rest. The folder name is the `name` in `SKILL.md`. Each shelf has a README listing its skills by when to use them.
- `vendor/<source>/`: collections copied from other repositories, each with its `LICENSE` (and `NOTICE.md` where the
  source has one) and a `PROVENANCE.md` naming the source commit. Change them only by copying a newer upstream commit;
  fixes belong upstream.
- `.claude-plugin/marketplace.json`: one plugin per shelf plus one per vendored collection (`source` is its folder).
- `UPSTREAM.md` and `NOTICE.md`: where everything comes from and its licence. Keep both current.

## Licences (hard rules)

- Never delete or edit a `LICENSE`, `NOTICE.md`, `OFL-*`/`LICENSE-*` font licence, the CC BY credit in
  `skills/design/unslop/SKILL.md`, or a `PROVENANCE.md`. `tests/test_copy.py` fails if one goes missing or changes.
- Never commit Apple's HIG pages (`vendor/apple-design/.../references/hig/*.md` other than `liquid-glass.md` and
  `README.md`), or any `.glb` or other AI-generated model. Both are left out for licence reasons (`UPSTREAM.md`).
- Don't describe the copied skills as written here. The README's Credits section and `NOTICE.md` say whose they are.

## Adding or changing a skill

- New skill: copy `templates/skill/` to `skills/<shelf>/<name>/`, drop `.template` from its two file names, and add it
  to its shelf README, the root README and the marketplace.
- Renaming a skill breaks every install that uses the old name. Only do it when Tate asks.
- The description is what an agent reads before loading a skill, and every installed skill shares one listing. Write
  it in the third person and under 400 characters: what it makes or fixes, when to use it in the words people type,
  and the sibling it hands off to. `scripts/check.mjs` fails one over 500 characters on the design, editing, qol and studio
  shelves.
- Every skill on design, editing, qol and studio has `evals/` (two `trigger-*`, one `no-trigger-*`, one `outcome-*`). After
  changing a description or a rule, run `node scripts/eval.mjs <skill>` from a terminal signed in to Claude Code.
- `scripts/copies.json` lists files that must stay identical copies of one source; change the source and copy it across.

## Evidence exhibits across formats

For any data, metrics or explanatory figures in research, reports, decks, dashboards or sites, read [information-design](skills/design/information-design/SKILL.md) before choosing a form. Keep the exhibit ledger, honest evidence semantics, complete document visual sweep and fresh reviewer receipt. Do not let a marketing-only visual convention override source captions or accessibility. The checker is structural only; missing required proof is HOLD. For operating maps, forecast versus observed outcomes or evidence relationships, read the [operating evidence views companion](skills/design/information-design/references/operating-evidence-views.md) with the existing information-design lead. Preserve native table/SVG, scoped records, provenance and uncertainty; library install is not implied.

## Cross-artifact routing and final preflight

For a requested marketing copy/brand-family review or substantive marketing direction, run the [marketing distinctiveness review](skills/design/artifact-preflight/references/marketing-distinctiveness.md) with the existing Studio copy gate: inspect all major in-scope persuasive sections, compare masked copy/visual worlds, retain good existing work, shared accessible controls and truthful proof. This is not a routine UI redesign trigger.

For buyer research, meaningful positioning/offer or persuasion changes, sales enablement and applicable lifecycle handoff, pair the relevant marketing lead with the [SPICED-aligned marketing companion](skills/design/artifact-preflight/references/spiced-marketing.md). Use evidence-bound private discovery; public writing uses only supported relevant context, impact and timing, one clear action. Do not force it on unrelated work, shared utility labels or consumer decisions; no inferred intent or autonomous contact.

For new or substantially revised technical/product marketing landing pages, the [landing narrative review](skills/design/artifact-preflight/references/landing-narrative.md) is a required companion to artifact preflight. Record actual complete scroll layouts, existing copy-density findings, meaningful proof versus decoration, accessible conversion path and fresh reader comprehension. A narrow correction or research article is not a new landing review. Keep redesign acceptance if also applicable.

For new or materially changed AI-assisted decisions, approval/uncertain/recovery states or consequential AI outputs, use [AI interaction review](skills/design/artifact-preflight/references/ai-interaction-review.md) with the appropriate lead: actual mental-model comprehension, safe recovery, hard acceptance separate from aesthetic judgment. Existing receipt owns evidence; a model judge or author simulation is not independent human acceptance.

For redesigns of existing surfaces, the [redesign acceptance register](skills/design/artifact-preflight/references/redesign-acceptance.md) is mandatory before choosing or building a direction. Preserve existing visible behavior by default; explain each planned change or drop and obtain specific owner acceptance before dropping it. Compare the pinned baseline and candidate in actual states. A visual cleanup or a broad redesign approval is not permission to remove a feature or signature motion. No register or unapproved omission is HOLD for redesign acceptance.

For changed web hero/display headings, pair polish and design-tips with [rendered display-heading review](skills/design/artifact-preflight/references/rendered-heading-review.md): freeze meaningful semantic beats, inspect real glyph separation/clipping, representative widths and zoom, and preserve reading order. For associated redesigns inventory actual prior artwork and each motion/interaction separately. Missing required actual evidence is HOLD, not a source-only pass.

For substantial visual design and affected visual edits, recall the authorized private per-brand [visual preference library](skills/design/artifact-preflight/references/visual-preference-library.md) before design and compare actual candidate before release review. One-off selections are not durable preferences; scope, current constraints, revisions and exact owner decisions matter. Keep private notes and assets outside this public repo.

Use [artifact-preflight](skills/design/artifact-preflight/SKILL.md) and its [routing matrix](skills/design/artifact-preflight/references/routing.md) to choose one lead and necessary specialists for any cross-format delivery or final export. Keep the [routing registry](skills/design/artifact-preflight/references/routing-registry.json) complete for all core and vendor-installed skills. Do not load every skill on every job; apply the actual artifact, approved brand and task's evidence needs. A final export requires actual format-appropriate review of every required page/slide/state, glyphs, accessibility, motion and destination; record missing evidence as HOLD. See the [feedback cases](skills/design/artifact-preflight/references/feedback-cases.md) for recurring pairing mistakes.

## Before you hand back a change

Run all three and quote the results:

```bash
node scripts/check.mjs
python3 -I scripts/check_links.py
python3 -m unittest discover -s tests -t . -v
```

Run `claude plugin validate .` after touching `.claude-plugin/`, `skills/` or `vendor/`, and
`node scripts/upstream-status.mjs` before pulling in upstream changes.
