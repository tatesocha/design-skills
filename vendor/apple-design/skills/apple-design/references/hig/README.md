# references/hig in this copy

Only `liquid-glass.md`, the skill author's own guide, is here. The other HIG pages are Apple Inc.'s text and are left
out of this public repository. Write them on your own machine with:

```bash
node scripts/pull-hig.mjs
```

run from `skills/apple-design/` (Node 18 or newer, no dependencies). It fetches the pages from
developer.apple.com and also writes `references/hig-lookup.md`. See [PROVENANCE.md](../../../../PROVENANCE.md).
