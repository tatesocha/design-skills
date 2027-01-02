# Design skills

[![checks](https://github.com/tatesocha/design-skills/actions/workflows/checks.yml/badge.svg)](https://github.com/tatesocha/design-skills/actions/workflows/checks.yml)
[![27 core + 163 curated skills](https://img.shields.io/badge/skills-190-555)](#skill-catalog)

An integrated creative studio and skill library for Claude Code, Codex and agents that read
`SKILL.md`. Start with a single craft, add complementary skills as the work needs them, or run a complete
Studio workflow from direction to delivered artifact.

**27 core skills** (6 original, 21 adapted) and **163 packaged upstream skills** across ten plugins. The
original Studio roles, handoff contracts, evaluation infrastructure and artifact preflight distinguish this repository.
[See the catalog and provenance](CATALOG.md). Automated checks cover structure, links and defined fixtures;
they are not evidence that every skill improves live model output.

<p align="center">
<a href="skills/drops/hero-mockups/"><img src=".github/assets/hero-mockups.jpg" width="49%" alt="hero-mockups: Mirage, a hot pink hero for a sunglasses brand, with a green visor"></a>
<a href="skills/design/ux-animation/"><img src=".github/assets/ux-animation.webp" width="49%" alt="ux-animation: a shoe added to the bag. The button presses, a copy of the shoe arcs into the bag and the count lands"></a>
<a href="skills/design/store-screenshots/"><img src=".github/assets/store-screenshots.jpg" width="49%" alt="store-screenshots: the first three frames of a Strava set, with one route running across all three"></a>
<a href="skills/drops/create-posters/"><img src=".github/assets/create-posters.jpg" width="49%" alt="create-posters: a mouse under a Mickey-shaped shadow for Disney, and a ghost in a bedsheet for Snapchat"></a>
<a href="skills/editing/explainers-assets/"><img src=".github/assets/explainers-assets.jpg" width="49%" alt="explainers-assets: six playful explainer cards: a prize wheel, You're a runner, a timed chest, a hungry Tamagotchi, a 46-day streak and top 2%"></a>
<a href="skills/editing/3d-explainers/"><img src=".github/assets/3d-explainers.jpg" width="49%" alt="3d-explainers: How does sand think? A glowing grain of sand opens a 3D explainer on how chips are made"></a>
</p>

The gallery illustrates the upstream creative range. [Example provenance](EXAMPLES.md) records what is known
and what has not been recovered; these are not controlled benchmark results.

## Start here

| I want to… | Start with | Add when the work needs it |
| --- | --- | --- |
| Improve an existing interface | [unslop](skills/design/unslop/) | Polish, design-tips, design-laws |
| Refine an already-good interface | [polish](skills/design/polish/) | Color-analysis, UX animation |
| Design a website from scratch | [website-art-director](skills/studio/website-art-director/) | Creative production, hero mockups, design-options, taste-skill |
| Produce a whole website or campaign | [Studio](skills/studio/) | Marketing, photo/video production, motion, independent preflight |
| Design a native app flow | [design-laws](skills/drops/design-laws/) | Apple HIG, design-options, UX animation, polish |
| Make interface motion feel right | [ux-animation](skills/design/ux-animation/) | Polish, Emil Kowalski motion references |
| Make App Store screenshots | [store-screenshots](skills/design/store-screenshots/) | Creative production, design-options, polish |
| Publish a research report or data story | [information-design](skills/design/information-design/) | Studio, copy review, artifact-preflight |
| Review a finished deliverable | [artifact-preflight](skills/design/artifact-preflight/) | The format-owning skill and only relevant specialists |

These are starting points, not exclusive recipes. [Full pairings and conditional routes](skills/design/artifact-preflight/references/routing.md)
cover additional formats, tasks, and situations. [Workflow modes](WORKFLOW.md) distinguish quick exploration from production and release.

## Original work

[Worked Studio exercise](examples/studio-operator/README.md): the same fictional planning decision in two source treatments with actual desktop/mobile rendering and interaction evidence. [Controlled design benchmark](benchmarks/design/README.md): the registered ten-brief, three-arm study remains unexecuted. A [separate rendered three-arm pilot](benchmarks/design/pilot-b01/README.md) provides actual browser checks and AI visual observations, not human preference or measured general superiority.

[Studio](skills/studio/) has three distinct roles: art direction, creative asset production and website motion.
The [shared contract](skills/studio/website-art-director/references/studio-contract.md) carries approved direction,
asset identity, review and open decisions between roles. Start with one role or install all three.

[Design options](skills/design/design-options/), [information design](skills/design/information-design/) and
[artifact preflight](skills/design/artifact-preflight/) are also original here. They connect owner decisions,
evidence-led exhibits and checks on the actual exported artifact. The [test suite](tests/) and
[evaluation runner](scripts/eval.mjs) check defined contracts and fixtures. [Provenance](CATALOG.md) distinguishes
these contributions from credited adaptations and packaged sources.



## From research to release

[Content & Research Playbook](https://github.com/tatesocha/content-research-playbook) establishes the opportunity, claims and evidence.
Design Skills turns that decision into a coherent, usable and verifiable experience.
[Engineering Playbook](https://github.com/tatesocha/engineering-playbook) implements the experience, checks the result and governs release.
Research then measures the outcome and revisits assumptions.

Each playbook works independently. The shared principle is accountable delegation: keep the human's decision,
source evidence, creative direction and actual shipped output connected without requiring every tool for every task.

[Product Management Playbook](https://github.com/tatesocha/product-management-playbook) owns the decision,
outcome contract and reconsideration. Recurring verified design and review friction can propose a skill improvement
through the shared [evidence-gated learning loop](https://github.com/tatesocha/engineering-playbook/blob/main/skills/evidence-gated-learning/SKILL.md); use the same
approved baseline, current candidate, untouched checks and independent reviewer. Preserve craft, accessibility,
motion and release requirements rather than optimizing them away. The design preflight retains its own authority.

## Install

For a first UI review in Claude Code, install the design plugin and start a new session:

```text
/plugin install design --marketplace tatesocha/design-skills
/design:unslop Review my landing page and improve its visual hierarchy.
```

For end-to-end website or campaign work, install the independently available Studio plugin instead:

```text
/plugin install studio --marketplace tatesocha/design-skills
/studio:website-art-director Develop a coherent visual direction for my site.
```

Add specialists only when you need them.

<details>
<summary>All ten plugin installation commands</summary>

<br>

In Claude Code, install any plugin in one step:

```text
/plugin install design --marketplace tatesocha/design-skills
/plugin install drops --marketplace tatesocha/design-skills
/plugin install editing --marketplace tatesocha/design-skills
/plugin install qol --marketplace tatesocha/design-skills
/plugin install studio --marketplace tatesocha/design-skills
/plugin install apple-design --marketplace tatesocha/design-skills
/plugin install taste-skill --marketplace tatesocha/design-skills
/plugin install impeccable --marketplace tatesocha/design-skills
/plugin install marketing --marketplace tatesocha/design-skills
/plugin install social-media --marketplace tatesocha/design-skills
```

</details>

On Claude Code before 2.1.275, run `/plugin marketplace add tatesocha/design-skills` once, then
`/plugin install design@design-skills`. A plugin skill is called with its plugin in front, like
`/design:unslop`. Get updates with `/plugin marketplace update design-skills`, or turn on auto-update for it
under `/plugin` > Marketplaces.

| Plugin | Skills | What it's for |
| --- | --- | --- |
| `design` | 10 | Make UI look designed and feel finished: unslop, polish, motion, award-level craft, colour critique, App Store screenshots, printed-looking posters and stamps, mockups, evidence-led information design, and final artifact preflight |
| `drops` | 5 | One craft each, done deep: landing-page hero mockups, design tips, laws of UX, brand posters, a pre-launch app audit |
| `editing` | 6 | A talking-head reel pipeline: plan, script and edit talking-head videos, with explainer, 3D and pixel-art visuals timed to the words |
| `qol` | 3 | Everyday helpers: explain anything clearly, learn a topic in minutes, find what's filling your Mac |
| `studio` | 3 | Website art direction, creative asset production and cinematic website motion; versioned handoffs and independent review |
| `apple-design` | 1 | Review iOS, macOS and cross-platform screens against Apple's HIG (run its pull script once, below) |
| `taste-skill` | 1 | Build a company website at the figma.com level: one system, real photos and product UI, checked in a browser |
| `impeccable` | 1 | Design, critique, audit, polish and animate a frontend: 24 commands in one skill |
| `marketing` | 53 | Copywriting, CRO, launch, pricing, SEO, paid ads, ad creative, email |
| `social-media` | 107 | Brand profile, voice, templates, platform specs, post and script writers, image and video tools |

Two collections need one extra step for full use, because part of them can't be published here:

- `apple-design`: Apple's guideline pages are Apple's text, so they're fetched on your machine. After installing, run
  `node scripts/pull-hig.mjs` in the skill's folder ([details](vendor/apple-design/PROVENANCE.md)).
- `editing`'s `3d-explainers`: its head and hand models are left out
  ([details](skills/editing/3d-explainers/kit/models/README.md)).

<details>
<summary>With npx skills, or by hand</summary>

<br>

Every skill, for this project (add `-g` for every project):

```bash
npx skills add tatesocha/design-skills --skill '*'
```

One skill:

```bash
npx skills add tatesocha/design-skills --skill unslop
```

By hand, copy a skill's folder into `~/.claude/skills/` for Claude Code or `~/.agents/skills/` for Codex:

```bash
git clone https://github.com/tatesocha/design-skills
cp -R design-skills/skills/design/unslop ~/.claude/skills/
```

Pick one way to install: a skill installed two ways loads twice.

</details>

## Use

For marketplace installs, use plugin-qualified names. For individually installed skills (see npx/manual above), use the unqualified names below. Start a new session:

```text
/unslop this login page
/color-analysis critique the colours of my landing-page hero, hero.png
/ux-animation the add-to-cart flow
/hero-mockups four landing-page heroes for a ceramics studio, from my reference folder
/store-screenshots three App Store screenshot sets for my habit tracker, from the captures in ./shots
/learn-anything help me understand anti-aliasing
```

Codex uses `$unslop` instead of the slash.

## Skill catalog

See [origin and attribution](CATALOG.md) for every core skill and vendor group. The full collection remains available.

### [Design](skills/design/): app, site and information design

| Skill | Use it when |
| --- | --- |
| [artifact-preflight](skills/design/artifact-preflight/) | Pair the right skills across formats; verify actual PDF, deck, mobile, site, media and accessibility evidence before handoff |
| [information-design](skills/design/information-design/) | Research, decks, reports, dashboards and operating evidence views need defensible chart, diagram or table choice, metric definitions and whole-document review |
| [unslop](skills/design/unslop/) | A screen looks AI-generated and you want it to look designed |
| [polish](skills/design/polish/) | The UI works but feels off, and it needs a last pass on states, spacing, contrast and motion |
| [ux-animation](skills/design/ux-animation/) | Your interface works but doesn't feel good yet, on the web, a phone or a tablet: taps, menus, modals and page changes that should move with intent |
| [color-analysis](skills/design/color-analysis/) | Your colours clash, look muddy or just feel off, and you want exact fixes with before/after previews |
| [unreasonable-craft](skills/design/unreasonable-craft/) | A site or app screen has to wow people, held to the bar of an Awwwards Site of the Day |
| [store-screenshots](skills/design/store-screenshots/) | You need App Store screenshots that make people stop scrolling, rendered at Apple's exact sizes |
| [create-graphics](skills/design/create-graphics/) | You want a poster or a postage stamp that looks printed: a real plate or photograph, live type and true words, in a botanical, space age, Japanese Swiss, neo-Swiss or sports look, or two looks fused in one poster, with foil when you ask |
| [design-options](skills/design/design-options/) | Someone has to pick a design, and you want two or three mockups that work, with one suggested, ready for them to choose from |

### [Drops](skills/drops/): specialist skills, one craft each

| Skill | Use it when |
| --- | --- |
| [hero-mockups](skills/drops/hero-mockups/) | You want to see a landing page's look before you build it, or pitch a client three art directions as finished images |
| [design-tips](skills/drops/design-tips/) | Your screen works but looks thrown together: long text centred, grey greys, one heavy shadow, buttons labelled Submit and empty states with nowhere to go |
| [design-laws](skills/drops/design-laws/) | A screen or flow feels confusing or cluttered: too many choices, groups that don't read as groups, nothing that says what to do next |
| [create-posters](skills/drops/create-posters/) | You want a poster people share for a company, brand or project: one witty picture that could only be that subject, with the art direction of Quartr's posters (earnings details only when you ask) |
| [app-audit](skills/drops/app-audit/) | Your app is about to go live and you want to know what could get you hacked, sued or hit with a surprise bill: keys in the browser, a database anyone can read, texts or AI anyone can trigger, no spending cap, and the privacy and store rules |

### [Editing](skills/editing/): a talking-head reel pipeline

Built around one creator's workflow and voice: swap in your own voice files and paths before relying on them.

| Skill | Use it when |
| --- | --- |
| [reel-plans](skills/editing/reel-plans/) | You have a video idea and a reference, and want the script, real assets, caption and music before you film |
| [scripting-voice](skills/editing/scripting-voice/) | A script sounds like AI and you want it to sound like you talking |
| [claude-editing](skills/editing/claude-editing/) | You have raw talking-head footage and want a finished reel with captions, overlays and music |
| [explainers-assets](skills/editing/explainers-assets/) | A line in your video explains something and needs a visual that teaches it, timed to your words, in a clean look or a playful look |
| [3d-explainers](skills/editing/3d-explainers/) | You want a cinematic 3D explainer, or 3D cutaways for a talking-head video |
| [arcade-assets](skills/editing/arcade-assets/) | You want playful pixel-art motion graphics timed to a voiceover |

### [QoL](skills/qol/): small things that save time

| Skill | Use it when |
| --- | --- |
| [eli14](skills/qol/eli14/) | You want something explained clearly, the way a great teacher would explain it to a sharp 14-year-old |
| [learn-anything](skills/qol/learn-anything/) | You want to properly understand a topic in a few minutes: a narrated lesson with demos and quick checks, in Chrome |
| [storage-cleanup](skills/qol/storage-cleanup/) | Your Mac is out of space and you want to know what's safe to delete |

### [Studio](skills/studio/): a creative studio for websites and campaigns

| Skill | Use it when |
| --- | --- |
| [website-art-director](skills/studio/website-art-director/) | You need a visual world that carries from the hero to the rest of the site, with a direction and asset briefs before implementation |
| [creative-production-studio](skills/studio/creative-production-studio/) | You need a coherent, rights-aware package of photography, imagery, video or audio with version, acceptance, and cost records |
| [website-motion-developer](skills/studio/website-motion-developer/) | You need expressive page motion, scroll storytelling or product reveals with accessible fallbacks and real performance checks |

The roles can be used separately. For a full project, hand off the approved direction to production, approved asset
versions to motion, and the built site to independent critique. The [shared contract](skills/studio/website-art-director/references/studio-contract.md)
records what was approved and what remains held.

### More collections

| Plugin | Use it when |
| --- | --- |
| [apple-design](vendor/apple-design/) | You want an iOS, macOS or cross-platform screen reviewed against Apple's Human Interface Guidelines |
| [taste-skill](vendor/taste-skill/) | You need a company website that looks art-directed, not assembled from a template |
| [impeccable](vendor/impeccable/) | You want to design, critique, audit, polish or animate a frontend with one command set |
| [marketing](vendor/marketingskills/) | You need copy, conversion, launch, pricing, SEO or ad work |
| [social-media](vendor/social-media-skills/) | You're planning, writing or designing social posts and short video |

For applicable buyer discovery, positioning, substantive persuasion and commercial handoffs, pair the selected vendor skill with the [SPICED-aligned marketing companion](skills/design/artifact-preflight/references/spiced-marketing.md). It preserves the vendor snapshot and keeps private discovery separate from public copy.

[vendor/awesome-design-md/](vendor/awesome-design-md/) holds 84 reference DESIGN.md files describing well-known sites'
design languages, to hand an agent as a style starting point.

## Give the skills your brand first

Most of these skills look for a few files in your project before they make anything. With them in place, the first
draft is on brand; without them, the skill asks again or guesses.

| File | Read by | What goes in it |
| --- | --- | --- |
| `DESIGN.md` | impeccable (every command), the marketing image skill (as `.agents/design.md`) | Colours, type, spacing, motion, icons, photo and illustration style |
| `PRODUCT.md` | impeccable | What the product does, who it's for, what you never claim |
| `tokens.json` | impeccable, social design-and-templates | The same colours, fonts and spacing as data |
| `.agents/product-marketing.md` | every marketing skill | Positioning, audience, pricing, approved claims |
| `brand-profile.md` | every social skill | Who you are, what you post, your stance on AI-made media, example posts |
| `voice.md` | social voice-builder and the writer skills | How you sound, words you use and avoid |

Keep claims and prices in these files to what you've actually approved: the skills repeat them as written.

[RESOURCES.md](RESOURCES.md) lists the component libraries, icon sets and inspiration galleries worth reaching for.

## Review a design before handoff

Use the pinned [Impeccable skill](vendor/impeccable/skills/impeccable/SKILL.md) and
[taste-skill](vendor/taste-skill/skills/taste-skill/SKILL.md) from this repo. Do not install a second copy for a review.

1. **Start with the project.** Read its brand, product and voice guidance; inspect the current screen and
   name the user task and behaviors to preserve. References inform decisions, not a replacement visual identity.
2. **Use the right lens.** On a working app, use Impeccable's
   [Operate](vendor/impeccable/skills/impeccable/reference/mode-operate.md) and
   [Audit](vendor/impeccable/skills/impeccable/reference/audit.md) for the real task, states and affordances.
   For landing pages, use taste-skill's [layout](vendor/taste-skill/skills/taste-skill/references/layout-v4.md)
   and [copy](vendor/taste-skill/skills/taste-skill/references/copy.md) checks for hierarchy, concrete language,
   relevant imagery and recognizable product UI. For articles, prioritize readability and preserve working
   interactives; do not impose landing-page composition or animation on them. Use
   [Unslop](skills/design/unslop/) on generic-looking work and [Polish](skills/design/polish/) to finish it.
3. **Editorial gate for public copy.** Before handoff or release, review every new or changed public line in its
   real section, including a copy-only edit. Read the heading, subheading and action aloud; swap in a competitor
   name; use a concrete subject or product noun, an intelligible action/outcome and only approved facts. Reject
   rehearsed paired slogans, vague verbs, unnecessary capitalization and nearby repetition. Keep sample proof
   distinguishable from actual results. Use the existing [copy-lint](vendor/taste-skill/skills/taste-skill/scripts/copy-lint.mjs)
   as a diff-aware advisory check: record newly introduced FAILs and WARNs with disposition, and do not call
   inherited findings green. An independent reviewer records the exact route, changed text and pass/hold evidence
   (see the [Studio editorial gate](skills/studio/website-art-director/references/studio-contract.md#public-copy-editorial-gate)).
   A small copy correction does not require a new art direction or redesign.
4. **Verify the render.** Check the affected route at phone and desktop sizes, including long text, focus,
   meaningful states, and the interaction that changed. Verify fonts, images and contrast. For native screens
   use the appropriate platform guidance and name which devices or states could not be tested. In the
   handoff, record the route, widths or devices, states, and anything not checked. Static mockups do not
   prove behavior.

Use the guidance selectively: no new packages, hooks, assets or binaries are required just to do the review.
Approved project typography, copy, permissions and working behavior take priority over a generic tool rule.

To compare only these two pinned copies with upstream, run `node scripts/upstream-status.mjs --design`.
It prints compare links and never updates the vendor folders. Review the scoped diff before pulling in a newer pin.

## Credits and licences

These skills come from their authors' open-source work, adapted and packaged here. Each keeps its licence and
copyright, and [NOTICE.md](NOTICE.md) lists them all:

- The original [Studio roles](skills/studio/) are new to design-skills, not copied from an upstream skill collection; see [Studio notice](skills/studio/NOTICE.md).
- The earlier `skills/` collections: Charles Liu, [charles-skills](https://github.com/LemonFace0309/charles-skills) (MIT). `unslop` is
  CC BY 4.0 after Damir Sokolovsky's [unslop](https://github.com/heydamir/unslop).
- `vendor/`: Peilin Wu (MIT), Leonxlnx (MIT), Paul Bakaus (Apache 2.0), Corey Haines (MIT), Frank Heijdenrijk (MIT)
  and VoltAgent (MIT). Each folder's `PROVENANCE.md` names the source commit.

Two things can't be published here and are fetched or added on your machine instead: Apple's guideline pages for
`apple-design`, and the generated head and hand models for `3d-explainers`. [UPSTREAM.md](UPSTREAM.md) explains both
and how updates are pulled in.
