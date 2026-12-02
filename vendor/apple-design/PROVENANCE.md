# apple-design: where it comes from

Date reflected: 2 Dec 2026

| | |
| --- | --- |
| Source | [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill) by Peilin Wu |
| Pinned commit | `ab027f02f51572fcf494cbc182dd26b888a1d2bd` (27 Nov 2026) |
| Licence | [MIT](LICENSE), copyright Peilin Wu, kept unchanged |
| Plugin here | `apple-design@design-skills` |

Reviews and improves iOS, macOS and cross-platform UI against Apple's Human Interface Guidelines, with a design point of view on top.

**Copied:** `SKILL.md`, `scripts/pull-hig.mjs`, the curated guides in `references/` and `references/hig/liquid-glass.md`, into `skills/apple-design/`.

**Left out:** The 123 HIG pages in `references/hig/` and `references/hig-lookup.md`. They are Apple Inc.'s text, which the upstream README says the MIT License does not cover, so they stay out of a public copy. Run `node scripts/pull-hig.mjs` inside `skills/apple-design/` to write them from developer.apple.com on your own machine; the skill then works as upstream.

Improvements belong upstream first. To update, copy the same paths from a newer upstream commit and change the
pinned commit above; `tests/test_copy.py` checks this file, the licence and the plugin entry.
