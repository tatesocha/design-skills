# Information design

<!-- text-only -->

Plan a research paper, report, deck, dashboard or website's evidence exhibits so each visual actually answers the reader's question, not another row of cards.

```bash
npx skills add tatesocha/design-skills --skill information-design
```

Add `-g` for every project or copy the folder to your agent's skills directory.

## What it does

- Chooses a chart, diagram, table, stat, or no figure from the actual relationship.
- Defines evidence, measures, denominators, comparison basis, uncertainty, and accessible alternatives before rendering.
- Reviews the whole artifact, not just the prettiest page; repeated forms require a comparison rationale.
- Keeps a portable exhibit ledger, editable source, and honest review holds.
- Routes operational maps, forecast comparisons and evidence relationships through the [operating evidence views companion](references/operating-evidence-views.md), without prescribing packages.

Read the [skill](SKILL.md), [decision table](references/decision-table.md), [exhibit ledger](references/exhibit-ledger.md), and [sources](references/source-guide.md). Here is a [synthetic ledger](examples/ledger.json) that contains no business or customer data.

## Try it

```text
/information-design audit the figures in this whitepaper: too many identical cards
/information-design pick the right visual for three cohorts and uncertainty
```

## Needs

No additional dependency; optionally run the included Python 3 standard-library checker from this folder:

```bash
python3 scripts/check_exhibits.py examples/ledger.json
```

A structural pass is not a verified fact, rendering, accessibility, or release pass. Use whatever existing local renderer fits the artifact, then inspect every page/screen and have a fresh reviewer check the evidence.

## Pairs with

[unslop](../unslop/) for repetitive/generic visuals and [polish](../polish/) for the last actual-output review. The social infographic skill and taste-skill may provide additional practices when installed; research still needs figure captions and citations.

## Credits

Original native skill for design-skills; references and their distinct licenses in [source guide](references/source-guide.md). No upstream text, code, art, or data copied.
