# Changelog

## 1.1.0 (2 Dec 2026)

- Five more plugins from vendored collections: `apple-design` (Peilin Wu, MIT; Apple's HIG pages fetched locally),
  `taste-skill` (Leonxlnx, MIT), `impeccable` (Paul Bakaus, Apache 2.0), `marketing` (Corey Haines, MIT, 53 skills)
  and `social-media` (Frank Heijdenrijk, MIT, 107 skills), plus 84 reference DESIGN.md files (VoltAgent, MIT).
- Core skills drop the `charles-` prefix; README rebranded with credits at the end, `NOTICE.md` lists every source and
  its licence, and `RESOURCES.md` links the design libraries, icon sets and galleries.
- Removed the short-links site, which served the upstream author's Instagram buttons.
- Link check gains reasoned exceptions (`scripts/link-ignore.json`); tests cover vendored licences and provenance.

## 1.0.0 (2 Dec 2026)

- Copied from LemonFace0309/charles-skills at `99d3ed5` with its full history: 21 skills on four shelves (design,
  drops, editing, qol), installable as the `design-skills` marketplace.
- Install lines, marketplace name and owner, root README and AGENTS.md adapted for this repository; skills unchanged.
- Left out the three AI-generated 3D models (head, hand) from files and history, for public release; their folder
  explains how to add them locally.
- Added `checks.yml` CI (upstream check, link check, copy tests) and `scripts/upstream-status.mjs`.
