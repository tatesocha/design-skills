# Where these skills come from

Date reflected: 2 Dec 2026

| | |
| --- | --- |
| Source | [LemonFace0309/charles-skills](https://github.com/LemonFace0309/charles-skills) by Charles Liu |
| Pinned commit | `99d3ed50359764f47ded3e34d5416bc88068ce5f` (1 Dec 2026) |
| Copied | 2 Dec 2026, with his full git history, so every upstream commit keeps his name |
| License | MIT, copyright (c) 2026 Charles Liu, in [LICENSE](LICENSE) unchanged |

This is a copy, not a live link: his later changes arrive only when someone pulls them in (below). A copy is a
snapshot, which is why the commit is pinned here and checked by `tests/test_copy.py`.

## What this copy changes

Only what makes it install from this repository. The skills themselves are untouched.

- Install lines point at `tatesocha/design-skills` (skill, shelf and root READMEs, and the skill template), because the
  check fails a README whose install line names another repository.
- `.claude-plugin/marketplace.json` is named `design-skills` and owned by Tate Socha, so it can sit beside the
  upstream marketplace without a name clash. The four plugins and their skill lists are as upstream.
- The root README is rewritten in the third person with this credit; the shelf READMEs carry a one-line note that the
  words are Charles'.
- `AGENTS.md` opens with how to work in this copy. Upstream's own rules follow it unchanged.
- CI runs as `.github/workflows/checks.yml` in the style of
  [tatesocha/engineering-playbook](https://github.com/tatesocha/engineering-playbook): upstream's `scripts/check.mjs`,
  the playbook's link check (`scripts/check_links.py`) and `tests/`. The short-links site (`pages.yml`) only runs by
  hand, because it serves Charles' Instagram links and GitHub Pages on a private repository needs a paid plan.
- `scripts/upstream-status.mjs` reports whether upstream has moved past the pinned commit.

## The skills and their licences

| Skill | Shelf | Licence |
| --- | --- | --- |
| [charles-color-analysis](skills/design/charles-color-analysis/) | design | MIT |
| [charles-create-graphics](skills/design/charles-create-graphics/) | design | MIT |
| [charles-polish](skills/design/charles-polish/) | design | MIT |
| [charles-store-screenshots](skills/design/charles-store-screenshots/) | design | MIT |
| [charles-unreasonable-craft](skills/design/charles-unreasonable-craft/) | design | MIT |
| [charles-unslop](skills/design/charles-unslop/) | design | CC BY 4.0 |
| [charles-ux-animation](skills/design/charles-ux-animation/) | design | MIT |
| [charles-3d-explainers](skills/editing/charles-3d-explainers/) | editing | MIT |
| [charles-arcade-assets](skills/editing/charles-arcade-assets/) | editing | MIT |
| [charles-claude-editing](skills/editing/charles-claude-editing/) | editing | MIT |
| [charles-explainers-assets](skills/editing/charles-explainers-assets/) | editing | MIT |
| [charles-reel-plans](skills/editing/charles-reel-plans/) | editing | MIT |
| [charles-scripting-voice](skills/editing/charles-scripting-voice/) | editing | MIT |
| [charles-eli14](skills/qol/charles-eli14/) | qol | MIT |
| [charles-learn-anything](skills/qol/charles-learn-anything/) | qol | MIT |
| [charles-storage-cleanup](skills/qol/charles-storage-cleanup/) | qol | MIT |
| [charles-app-audit](skills/drops/charles-app-audit/) | drops | MIT |
| [charles-create-posters](skills/drops/charles-create-posters/) | drops | MIT |
| [charles-design-laws](skills/drops/charles-design-laws/) | drops | MIT |
| [charles-design-tips](skills/drops/charles-design-tips/) | drops | MIT |
| [charles-hero-mockups](skills/drops/charles-hero-mockups/) | drops | MIT |

Third-party files inside the kits keep their own terms: each font has its SIL Open Font License beside it, the Earth
textures follow [their notice](skills/editing/charles-3d-explainers/kit/textures/earth/NOTICE.md) (CC BY 4.0, credit in a
video's description), and the generated 3D models follow
[theirs](skills/editing/charles-3d-explainers/kit/models/NOTICE.md) (fal.ai terms: personal or internal business use;
check before redistributing).

## Pulling in Charles' updates

```bash
cd "$(find ~ -maxdepth 3 -type d -name design-skills 2>/dev/null | head -1)" && node scripts/upstream-status.mjs
```

When it reports new commits:

1. `git remote add upstream https://github.com/LemonFace0309/charles-skills.git` (once), then `git fetch upstream`.
2. On a new branch, `git merge upstream/main`. Conflicts land only in the files listed above; keep this copy's install
   lines and credit, take everything else from upstream.
3. Update the pinned commit and date here, and the table if skills were added, moved or renamed.
4. Run the checks in [AGENTS.md](AGENTS.md#working-in-this-copy), then open a pull request.
