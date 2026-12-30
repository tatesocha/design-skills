# Where these skills come from

Date reflected: 2 Dec 2026

## skills/: Charles Liu's charles-skills and original additions

| | |
| --- | --- |
| Source | [LemonFace0309/charles-skills](https://github.com/LemonFace0309/charles-skills) by Charles Liu |
| Pinned commit | `99d3ed50359764f47ded3e34d5416bc88068ce5f` (1 Dec 2026) |
| Copied | 2 Dec 2026, with his git history (every upstream commit keeps his name), minus three model files (below) |
| License | MIT, copyright (c) 2026 Charles Liu, in [LICENSE](LICENSE) unchanged |

This is a copy, not a live link: his later changes arrive only when someone pulls them in (below). The commit is
pinned here and checked by `tests/test_copy.py`.

### What this copy changes

- Skill names drop the `charles-` prefix (`charles-unslop` is `unslop`), in folder names, frontmatter,
  cross-references, evals, `scripts/copies.json` and the marketplace.
- Install lines point at `tatesocha/design-skills`; `.claude-plugin/marketplace.json` is named `design-skills`.
- The root README is rewritten for this repository, the shelf and skill READMEs lose their first-person lines, and the
  credit lives in [NOTICE.md](NOTICE.md) and the README's last section.
- The editing skills' instructions (`SKILL.md` and references) still describe the creator they were built for, by
  name, because their behaviour depends on his voice files and folders. Making them anyone else's means rewriting them
  against that person's own voice and reels.
- The short-links site (`site/`, `pages.yml`, `scripts/build-site.mjs`) is removed: it served his Instagram buttons.
- `AGENTS.md` is rewritten for this repository.
- CI runs as `.github/workflows/checks.yml` in the style of
  [tatesocha/engineering-playbook](https://github.com/tatesocha/engineering-playbook): `scripts/check.mjs`, the
  playbook's link check (`scripts/check_links.py`, with reasoned exceptions in `scripts/link-ignore.json`) and `tests/`.
- `design-options`, [information-design](skills/design/information-design/) and [artifact-preflight](skills/design/artifact-preflight/) are original additions here and aren't in his collection. The [Studio roles](skills/studio/) are also original additions; preserve them when updating upstream. See [Studio notice](skills/studio/NOTICE.md).
- `ux-animation` gains `references/mobile.md` (phones and tablets), with links to it in `SKILL.md`, toast times (3s, or 6s with an action) in
  `references/recipes.md`, a shorter description and three evals. `unreasonable-craft` shows a person the best two or
  three directions. Keep these when pulling in his changes.
- Four drops retain their original launch-description YAML verbatim in each `references/launch-description.md`; compact install-time listings, reference contents indexes and fictional routing/outcome fixtures are local additions. Instruction bodies, attribution and vendor snapshots are unchanged. Live routing and outcomes remain to be tested. The animated UX example is not changed unless lossless frame/timing equivalence is established.
- `scripts/upstream-status.mjs` reports whether upstream has moved past the pinned commit.
- The three generated 3D models in `skills/editing/3d-explainers/kit/models/` (`head.glb`, `hand-sculpt.glb`,
  `hand.glb`) are removed from the files and from every commit, because this repository is public: fal.ai's terms grant
  "personal or internal business use", and Tencent's Hunyuan 3D community license grants distribution "exclusively in
  the Territory", which excludes the EU, the UK and South Korea. Read 2 Dec 2026 (fal terms updated 8 Sep 2026;
  Hunyuan3D 2.1 license). That folder's `README.md` and `.gitignore`, and one sentence in `references/kit.md`, say so.
  Because of this rewrite, commit IDs here differ from upstream's.

### The skills and their licences

| Skill | Shelf | Licence |
| --- | --- | --- |
| [artifact-preflight](skills/design/artifact-preflight/) | design | MIT |
| [color-analysis](skills/design/color-analysis/) | design | MIT |
| [create-graphics](skills/design/create-graphics/) | design | MIT |
| [design-options](skills/design/design-options/) | design | MIT |
| [information-design](skills/design/information-design/) | design | MIT |
| [polish](skills/design/polish/) | design | MIT |
| [store-screenshots](skills/design/store-screenshots/) | design | MIT |
| [unreasonable-craft](skills/design/unreasonable-craft/) | design | MIT |
| [unslop](skills/design/unslop/) | design | CC BY 4.0 |
| [ux-animation](skills/design/ux-animation/) | design | MIT |
| [3d-explainers](skills/editing/3d-explainers/) | editing | MIT |
| [arcade-assets](skills/editing/arcade-assets/) | editing | MIT |
| [claude-editing](skills/editing/claude-editing/) | editing | MIT |
| [explainers-assets](skills/editing/explainers-assets/) | editing | MIT |
| [reel-plans](skills/editing/reel-plans/) | editing | MIT |
| [scripting-voice](skills/editing/scripting-voice/) | editing | MIT |
| [eli14](skills/qol/eli14/) | qol | MIT |
| [learn-anything](skills/qol/learn-anything/) | qol | MIT |
| [storage-cleanup](skills/qol/storage-cleanup/) | qol | MIT |
| [app-audit](skills/drops/app-audit/) | drops | MIT |
| [create-posters](skills/drops/create-posters/) | drops | MIT |
| [design-laws](skills/drops/design-laws/) | drops | MIT |
| [design-tips](skills/drops/design-tips/) | drops | MIT |
| [hero-mockups](skills/drops/hero-mockups/) | drops | MIT |
| [website-art-director](skills/studio/website-art-director/) | studio | MIT |
| [creative-production-studio](skills/studio/creative-production-studio/) | studio | MIT |
| [website-motion-developer](skills/studio/website-motion-developer/) | studio | MIT |

Third-party files inside the kits keep their own terms: each font has its SIL Open Font License beside it, the Earth
textures follow [their notice](skills/editing/3d-explainers/kit/textures/earth/NOTICE.md) (CC BY 4.0, credit in a
video's description), and the generated 3D models follow
[theirs](skills/editing/3d-explainers/kit/models/NOTICE.md) (fal.ai terms: personal or internal business use;
check before redistributing). The models are not in this copy, as above.

### Pulling in Charles' updates

```bash
cd "$(find ~ -maxdepth 3 -type d -name design-skills 2>/dev/null | head -1)" && node scripts/upstream-status.mjs
```

When it reports new commits, bring them over as a patch, because this history was rewritten and the names changed:

1. `git remote add upstream https://github.com/LemonFace0309/charles-skills.git` (once), then `git fetch upstream`.
2. On a new branch: `git diff PINNED upstream/main -- . ':(exclude)**/*.glb' | sed -E 's#charles-skills#KEEP_REPO_NAME#g; s#charles-([a-z0-9-]+)#\1#g; s#KEEP_REPO_NAME#charles-skills#g' | git apply -3`,
   with the pinned commit above for PINNED. Check the result: the `sed` drops the prefix from paths and names, and a
   name that genuinely contains `charles-` needs fixing by hand.
3. Check the diff for new generated models, fonts or media, and their notices, before they go public.
4. Update the pinned commit and date here, and the table if skills were added, moved or renamed.
5. Run the checks in [AGENTS.md](AGENTS.md), then open a pull request.

## vendor/: five more collections and a DESIGN.md library

Each folder has a `PROVENANCE.md` with its source, pinned commit, licence, what was copied and what was left out, and
its plugin in the marketplace (`source` is the folder, so installing one copies only that folder).

| Folder | Source | Licence | Plugin |
| --- | --- | --- | --- |
| [apple-design](vendor/apple-design/PROVENANCE.md) | dickwu/apple-design-skill | MIT (Apple's HIG pages left out) | `apple-design` |
| [taste-skill](vendor/taste-skill/PROVENANCE.md) | Leonxlnx/taste-skill | MIT | `taste-skill` |
| [impeccable](vendor/impeccable/PROVENANCE.md) | pbakaus/impeccable | Apache-2.0 | `impeccable` |
| [marketingskills](vendor/marketingskills/PROVENANCE.md) | coreyhaines31/marketingskills | MIT | `marketing` |
| [social-media-skills](vendor/social-media-skills/PROVENANCE.md) | pavelhov/social-media-skills | MIT | `social-media` |
| [awesome-design-md](vendor/awesome-design-md/PROVENANCE.md) | VoltAgent/awesome-design-md | MIT | none (reference files) |

Linked, not copied: Emil Kowalski's skills (install from [his repo](https://github.com/emilkowalski/skills)) and the
libraries in [RESOURCES.md](RESOURCES.md).
