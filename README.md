# Design skills

[![checks](https://github.com/tatesocha/design-skills/actions/workflows/checks.yml/badge.svg)](https://github.com/tatesocha/design-skills/actions/workflows/checks.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Source: charles-skills](https://img.shields.io/badge/source-LemonFace0309%2Fcharles-skills-555)](https://github.com/LemonFace0309/charles-skills)

21 skills for designing apps, making explainer videos and everyday tasks, for Claude Code, Codex and any agent that
reads `SKILL.md`. They are [Charles Liu's skills](https://github.com/LemonFace0309/charles-skills), copied here under
their MIT license with his copyright kept. [UPSTREAM.md](UPSTREAM.md) records the exact commit and how to pull in his
updates.

The READMEs inside `skills/` are Charles' own words, kept as he wrote them, so "I" in them is Charles.

<p align="center">
<a href="skills/drops/charles-hero-mockups/"><img src=".github/assets/hero-mockups.jpg" width="49%" alt="charles-hero-mockups: Mirage, a hot pink hero for a sunglasses brand, with a green visor"></a>
<a href="skills/design/charles-ux-animation/"><img src=".github/assets/ux-animation.webp" width="49%" alt="charles-ux-animation: a shoe added to the bag. The button presses, a copy of the shoe arcs into the bag and the count lands"></a>
<a href="skills/design/charles-store-screenshots/"><img src=".github/assets/store-screenshots.jpg" width="49%" alt="charles-store-screenshots: the first three frames of a Strava set, with one route running across all three"></a>
<a href="skills/drops/charles-create-posters/"><img src=".github/assets/create-posters.jpg" width="49%" alt="charles-create-posters: a mouse under a Mickey-shaped shadow for Disney, and a ghost in a bedsheet for Snapchat"></a>
<a href="skills/editing/charles-explainers-assets/"><img src=".github/assets/explainers-assets.jpg" width="49%" alt="charles-explainers-assets: six playful explainer cards: a prize wheel, You're a runner, a timed chest, a hungry Tamagotchi, a 46-day streak and top 2%"></a>
<a href="skills/editing/charles-3d-explainers/"><img src=".github/assets/3d-explainers.jpg" width="49%" alt="charles-3d-explainers: How does sand think? A glowing grain of sand opens a 3D explainer on how chips are made"></a>
</p>

## Install

In Claude Code, add the marketplace once, then install the plugins you want:

```text
/plugin marketplace add tatesocha/design-skills
/plugin install design@design-skills
```

| Plugin | Skills | What it's for |
| --- | --- | --- |
| `design` | 7 | Make UI look designed and feel finished: unslop, polish, motion, award-level craft, colour critique, App Store screenshots, printed-looking posters and stamps |
| `drops` | 5 | One craft each, done deep: landing-page hero mockups, design tips, laws of UX, brand posters, a pre-launch app audit |
| `editing` | 6 | Charles' reel pipeline: plan, script and edit talking-head videos, with explainer, 3D and pixel-art visuals timed to the words |
| `qol` | 3 | Everyday helpers: explain anything clearly, learn a topic in minutes, find what's filling your Mac |

Install the others the same way (`/plugin install drops@design-skills`, and so on). A plugin skill is called with its
plugin in front, like `/design:charles-unslop`. Get updates with `/plugin marketplace update design-skills`, or turn on
auto-update for it under `/plugin` > Marketplaces.

<details>
<summary>With npx skills, or by hand</summary>

<br>

Every skill, for this project (add `-g` for every project):

```bash
npx skills add tatesocha/design-skills --skill '*'
```

One skill:

```bash
npx skills add tatesocha/design-skills --skill charles-unslop
```

By hand, copy a skill's folder into `~/.claude/skills/` for Claude Code or `~/.agents/skills/` for Codex:

```bash
git clone https://github.com/tatesocha/design-skills
cp -R design-skills/skills/design/charles-unslop ~/.claude/skills/
```

Pick one way to install: a skill installed two ways loads twice.

</details>

## Use

Start a new session, then ask for it by name:

```text
/charles-unslop this login page
/charles-color-analysis critique the colours of my landing-page hero, hero.png
/charles-ux-animation the add-to-cart flow
/charles-hero-mockups four landing-page heroes for a ceramics studio, from my reference folder
/charles-store-screenshots three App Store screenshot sets for my habit tracker, from the captures in ./shots
/charles-learn-anything help me understand anti-aliasing
```

Codex uses `$charles-unslop` instead of the slash.

## The skills

### [Design](skills/design/): for the apps he builds

charles-ux-animation is Charles' most requested skill: people have commented MOTION on his reels for it more than 4,000 times.

| Skill | Use it when |
| --- | --- |
| [charles-unslop](skills/design/charles-unslop/) | A screen looks AI-generated and you want it to look designed |
| [charles-polish](skills/design/charles-polish/) | The UI works but feels off, and it needs a last pass on states, spacing, contrast and motion |
| [charles-ux-animation](skills/design/charles-ux-animation/) | Your interface works but doesn't feel good yet: taps, menus, modals and page changes that should move with intent |
| [charles-color-analysis](skills/design/charles-color-analysis/) | Your colours clash, look muddy or just feel off, and you want exact fixes with before/after previews |
| [charles-unreasonable-craft](skills/design/charles-unreasonable-craft/) | A site or app screen has to wow people, held to the bar of an Awwwards Site of the Day |
| [charles-store-screenshots](skills/design/charles-store-screenshots/) | You need App Store screenshots that make people stop scrolling, rendered at Apple's exact sizes |
| [charles-create-graphics](skills/design/charles-create-graphics/) | You want a poster or a postage stamp that looks printed: a real plate or photograph, live type and true words, in a botanical, space age, Japanese Swiss, neo-Swiss or sports look, or two looks fused in one poster, with foil when you ask |

### [Drops](skills/drops/): specialist skills, one craft each

Each drop goes deep on a single craft.

| Skill | Use it when |
| --- | --- |
| [charles-hero-mockups](skills/drops/charles-hero-mockups/) | You want to see a landing page's look before you build it, or pitch a client three art directions as finished images |
| [charles-design-tips](skills/drops/charles-design-tips/) | Your screen works but looks thrown together: long text centred, grey greys, one heavy shadow, buttons labelled Submit and empty states with nowhere to go |
| [charles-design-laws](skills/drops/charles-design-laws/) | A screen or flow feels confusing or cluttered: too many choices, groups that don't read as groups, nothing that says what to do next |
| [charles-create-posters](skills/drops/charles-create-posters/) | You want a poster people share for a company, brand or project: one witty picture that could only be that subject, with the art direction of Quartr's posters (earnings details only when you ask) |
| [charles-app-audit](skills/drops/charles-app-audit/) | Your app is about to go live and you want to know what could get you hacked, sued or hit with a surprise bill: keys in the browser, a database anyone can read, texts or AI anyone can trigger, no spending cap, and the privacy and store rules |

### [Editing](skills/editing/): how he makes his reels

| Skill | Use it when |
| --- | --- |
| [charles-reel-plans](skills/editing/charles-reel-plans/) | You have a video idea and a reference, and want the script, real assets, caption and music before you film |
| [charles-scripting-voice](skills/editing/charles-scripting-voice/) | A script sounds like AI and you want it to sound like you talking |
| [charles-claude-editing](skills/editing/charles-claude-editing/) | You have raw talking-head footage and want a finished reel with captions, overlays and music |
| [charles-explainers-assets](skills/editing/charles-explainers-assets/) | A line in your video explains something and needs a visual that teaches it, timed to your words, in a clean look or a playful look |
| [charles-3d-explainers](skills/editing/charles-3d-explainers/) | You want a cinematic 3D explainer, or 3D cutaways for a talking-head video |
| [charles-arcade-assets](skills/editing/charles-arcade-assets/) | You want playful pixel-art motion graphics timed to a voiceover |

### [QoL](skills/qol/): small things that save time

| Skill | Use it when |
| --- | --- |
| [charles-eli14](skills/qol/charles-eli14/) | You want something explained clearly, the way a great teacher would explain it to a sharp 14-year-old |
| [charles-learn-anything](skills/qol/charles-learn-anything/) | You want to properly understand a topic in a few minutes: a narrated lesson with demos and quick checks, in Chrome |
| [charles-storage-cleanup](skills/qol/charles-storage-cleanup/) | Your Mac is out of space and you want to know what's safe to delete |

## Credit

Every skill here was made by Charles Liu ([GitHub](https://github.com/LemonFace0309),
[Instagram](https://www.instagram.com/charles.unemployed/)), who shows them working in his reels. The source is
[LemonFace0309/charles-skills](https://github.com/LemonFace0309/charles-skills); improvements belong there first.

### Who the skills draw on

Charles credits these sources:

- `charles-unslop` is adapted from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky and draws on Emil
  Kowalski's unslop design skill.
- `charles-polish` is built from Emil Kowalski's UI polish and animation skills and Josh Puckett's Interface Craft.
- `charles-ux-animation` is built on Disney's 12 principles of animation (Frank Thomas and Ollie Johnston, *The
  Illusion of Life*), Raphael Salaja's [userinterface.wiki](https://www.userinterface.wiki), Jon Yablonski's
  [Laws of UX](https://lawsofux.com), Emil Kowalski's animation skill and his
  [Practical Animation Tips](https://animations.dev/learn/animation-theory/practical-animation-tips) lesson, and the
  [Animations](https://www.interfacecraft.dev/library/animation-tips) lesson in Josh Puckett's Interface Craft. Its
  README credits each one.
- `charles-design-tips` takes twelve of its tips from Dan Liu's threads on
  [text layout](https://x.com/danliu/status/1576997489529344001) and
  [choosing colors](https://x.com/danliu/status/1579536039139758080), and eight from Emil Kowalski's design rules
  ([aiforui.dev](https://aiforui.dev)).
- `charles-design-laws` is built on Jon Yablonski's [Laws of UX](https://lawsofux.com), Jakob Nielsen's
  [progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/), Eric Johnson and Daniel
  Goldstein's 2003 study of defaults, and Raphael Salaja's [userinterface.wiki](https://www.userinterface.wiki).
- `charles-app-audit` merges ideas from the security skills of Anthropic, Cloudflare, OpenAI, Sentry and Trail of
  Bits, raroque's vibe-security-skill and BehiSecc's VibeSec-Skill, with OWASP's Top 10 lists and the platforms' and
  regulators' own rules. Its README links each one.


## License

MIT, copyright (c) 2026 Charles Liu: see [LICENSE](LICENSE), kept exactly as he published it. The exceptions travel
with their files:

- `charles-unslop` is CC BY 4.0, like the [unslop](https://github.com/heydamir/unslop) it's adapted from.
- The fonts in the kits are under the SIL Open Font License, each with its licence beside it.
- The Earth textures in `charles-3d-explainers/kit` are CC BY 4.0 (Solar System Scope): credit them in a video's
  description when they show.

One difference from Charles' repository: the three AI-generated 3D models behind `charles-3d-explainers`' people props
(head, ear, hand) are left out, because their generator's licence doesn't clearly allow public redistribution in every
country. [The models folder's README](skills/editing/charles-3d-explainers/kit/models/README.md) says how to add them
for your own use.
