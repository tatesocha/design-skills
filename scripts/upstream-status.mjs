#!/usr/bin/env node
// Compare the repository's pinned commits with upstream without fetching or installing code.
// Read-only: it runs `git ls-remote` against the public upstream and changes nothing.
//   node scripts/upstream-status.mjs          exit 0 either way, prints the state
//   node scripts/upstream-status.mjs --design checks the pinned Impeccable and taste-skill copies instead
//   Add --strict for exit 1 on a different upstream head; errors return 2.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, UPSTREAM } from './skills.mjs';

export function pinnedCommit(text) {
  const m = text.match(/Pinned commit \| `([0-9a-f]{40})`/);
  return m ? m[1] : null;
}

function upstreamHead(repository) {
  const out = execFileSync('git', ['ls-remote', `https://github.com/${repository}.git`, 'refs/heads/main'], {
    encoding: 'utf8',
    timeout: 30000,
  });
  const sha = out.split(/\s+/)[0];
  if (!/^[0-9a-f]{40}$/.test(sha)) throw new Error(`unexpected ls-remote output: ${out.slice(0, 80)}`);
  return sha;
}

const designSources = [
  { repository: 'pbakaus/impeccable', provenance: 'vendor/impeccable/PROVENANCE.md' },
  { repository: 'leonxlnx/taste-skill', provenance: 'vendor/taste-skill/PROVENANCE.md' },
];

function checkSource({ repository, provenance, help }) {
  const pinned = pinnedCommit(fs.readFileSync(path.join(ROOT, provenance), 'utf8'));
  if (!pinned) throw new Error(`${provenance} has no pinned commit line`);
  const head = upstreamHead(repository);
  if (head === pinned) {
    console.log(`up to date: ${repository} main is still ${pinned.slice(0, 7)}`);
    return false;
  }
  console.log(`upstream moved: ${repository} pinned ${pinned.slice(0, 7)}, main is now ${head.slice(0, 7)}`);
  console.log(`compare: https://github.com/${repository}/compare/${pinned}...${head}`);
  if (help) console.log(help);
  return true;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const sources = process.argv.includes('--design') ? designSources : [{
    repository: UPSTREAM,
    provenance: 'UPSTREAM.md',
    help: 'to pull it in, follow "Pulling in Charles\' updates" in UPSTREAM.md',
  }];
  let moved = false;
  let failed = false;
  for (const source of sources) {
    try {
      if (checkSource(source)) moved = true;
    } catch (error) {
      console.error(`could not check ${source.repository}: ${error.message}`);
      failed = true;
    }
  }
  process.exitCode = failed ? 2 : moved && process.argv.includes('--strict') ? 1 : 0;
}
