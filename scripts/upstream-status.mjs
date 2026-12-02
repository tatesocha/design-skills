#!/usr/bin/env node
// Says whether the upstream charles-skills repository has moved past the commit this copy is pinned to (UPSTREAM.md).
// Read-only: it runs `git ls-remote` against the public upstream and changes nothing.
//   node scripts/upstream-status.mjs          exit 0 either way, prints the state
//   node scripts/upstream-status.mjs --strict exit 1 when upstream has new commits
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { ROOT, UPSTREAM } from './skills.mjs';

export function pinnedCommit(text) {
  const m = text.match(/Pinned commit \| `([0-9a-f]{40})`/);
  return m ? m[1] : null;
}

function upstreamHead() {
  const out = execFileSync('git', ['ls-remote', `https://github.com/${UPSTREAM}.git`, 'refs/heads/main'], {
    encoding: 'utf8',
    timeout: 30000,
  });
  const sha = out.split(/\s+/)[0];
  if (!/^[0-9a-f]{40}$/.test(sha)) throw new Error(`unexpected ls-remote output: ${out.slice(0, 80)}`);
  return sha;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const pinned = pinnedCommit(fs.readFileSync(path.join(ROOT, 'UPSTREAM.md'), 'utf8'));
  if (!pinned) {
    console.error('UPSTREAM.md has no pinned commit line');
    process.exit(2);
  }
  let head;
  try {
    head = upstreamHead();
  } catch (e) {
    console.error(`could not reach ${UPSTREAM}: ${e.message}`);
    process.exit(2);
  }
  if (head === pinned) {
    console.log(`up to date: ${UPSTREAM} main is still ${pinned.slice(0, 7)}`);
  } else {
    console.log(`upstream moved: pinned ${pinned.slice(0, 7)}, ${UPSTREAM} main is now ${head.slice(0, 7)}`);
    console.log(`compare: https://github.com/${UPSTREAM}/compare/${pinned.slice(0, 7)}...${head.slice(0, 7)}`);
    console.log('to pull it in, follow "Pulling in Charles\' updates" in UPSTREAM.md');
    if (process.argv.includes('--strict')) process.exit(1);
  }
}
