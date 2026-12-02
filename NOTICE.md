# Notices

Date reflected: 2 Dec 2026

This repository packages work by the authors below. Each part keeps its licence; the licence texts are kept unchanged
beside the files they cover.

| Part | Author | Licence | Licence text |
| --- | --- | --- | --- |
| `skills/` (21 skills, scripts and kits) | Charles Liu, [LemonFace0309/charles-skills](https://github.com/LemonFace0309/charles-skills) | MIT, copyright (c) 2026 Charles Liu | [LICENSE](LICENSE) |
| `skills/design/unslop/` | Adapted by Charles Liu from Damir Sokolovsky's [unslop](https://github.com/heydamir/unslop) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | credit kept in its `SKILL.md` |
| Fonts in the kits | Their foundries | SIL Open Font License 1.1 | `OFL-*.txt` / `LICENSE-*.txt` beside each font |
| Earth textures in `skills/editing/3d-explainers/kit/textures/earth/` | Solar System Scope; city lights after NASA | CC BY 4.0; public domain | [NOTICE.md](skills/editing/3d-explainers/kit/textures/earth/NOTICE.md) |
| `vendor/apple-design/` | Peilin Wu, [dickwu/apple-design-skill](https://github.com/dickwu/apple-design-skill) | MIT, copyright (c) 2026 Peilin Wu | [LICENSE](vendor/apple-design/LICENSE) |
| `vendor/taste-skill/` | Leonxlnx, [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | MIT, copyright (c) 2026 Leonxlnx; photographs credited in its `credits.json` files | [LICENSE](vendor/taste-skill/LICENSE) |
| `vendor/impeccable/` | Paul Bakaus, [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache License 2.0 | [LICENSE](vendor/impeccable/LICENSE), [NOTICE.md](vendor/impeccable/NOTICE.md) |
| `vendor/marketingskills/` | Corey Haines, [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT, copyright (c) 2025 Corey Haines | [LICENSE](vendor/marketingskills/LICENSE) |
| `vendor/social-media-skills/` | Frank Heijdenrijk, [pavelhov/social-media-skills](https://github.com/pavelhov/social-media-skills) | MIT, copyright (c) 2026 Frank Heijdenrijk | [LICENSE](vendor/social-media-skills/LICENSE) |
| `vendor/awesome-design-md/` | VoltAgent, [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | MIT, copyright (c) 2026 VoltAgent | [LICENSE](vendor/awesome-design-md/LICENSE) |
| `scripts/check_links.py`, `tests/`, CI, packaging | Tate Socha | MIT | this notice |

## Changes from the sources

- `skills/`: the `charles-` prefix is dropped from every skill name (folders, frontmatter, cross-references), install
  lines and READMEs point at this repository, first-person lines in the READMEs are made neutral, the short-links site
  is removed, and three generated 3D models are left out (see `UPSTREAM.md`). This applies to `unslop` too, as CC BY
  4.0 asks changes to be indicated.
- `vendor/apple-design/`: Apple's HIG pages (Apple Inc.'s text, not covered by the MIT License) are left out and
  fetched locally by its `scripts/pull-hig.mjs`.
- The other `vendor/` folders are copied unchanged; each `PROVENANCE.md` lists what was and wasn't copied.
