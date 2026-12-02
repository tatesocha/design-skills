# impeccable: where it comes from

Date reflected: 2 Dec 2026

| | |
| --- | --- |
| Source | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus |
| Pinned commit | `b5394650b94dbf5e6d03baa8765070bff6aa8d86` (2 Dec 2026) |
| Licence | [Apache-2.0](LICENSE), copyright Paul Bakaus, kept unchanged with upstream's [NOTICE.md](NOTICE.md) |
| Plugin here | `impeccable@design-skills` |

Impeccable 4.13.0: one skill with 24 commands to design, critique, audit, polish and animate a frontend, with anti-pattern detection. Reads DESIGN.md and PRODUCT.md first.

**Copied:** `plugin/skills/impeccable/` (the Claude Code skill: `SKILL.md`, `reference/`, `scripts/`), plus `LICENSE` and `NOTICE.md`.

**Left out:** The upstream plugin's hooks (they run the Impeccable engine after every edit) and its subagents, plus the CLI, browser extension, editor plugins and site. Install the official plugin from upstream if you want the hooks. `scripts/impeccable` fetches its engine binary on first use and checks it against `scripts/engine-checksums.txt`, as upstream.

Improvements belong upstream first. To update, copy the same paths from a newer upstream commit and change the
pinned commit above; `tests/test_copy.py` checks this file, the licence and the plugin entry.
