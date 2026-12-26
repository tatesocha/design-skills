#!/usr/bin/env node
// Runs one skill's evals (its evals/ folder) with `claude plugin eval`, against this checkout.
//
//   node scripts/eval.mjs <skill> [triggers|outcomes|all] [--alone] [--with-drops] [--runs N] [-j N] [-- <more eval flags>]
//
//   triggers  (the default) the trigger-* and no-trigger-* cases, scored with no baseline arm, so each case checks
//             only whether the skill loaded
//   outcomes  the outcome-* cases, with a no-plugin baseline arm, so the report shows what the skill adds
//   all       every case (with the baseline; routing verdicts must still pass)
// Extra --case may narrow the selected mode with a simple * / ? glob; proof/output overrides are rejected.
// The raw native CLI is available for diagnostic reports with different score or output semantics.
//
// By default the skill competes with every skill on the design, editing, qol and studio shelves: a wrapper plugin in a temp folder links them all in, and copies the tested skill. --with-drops adds the drops shelf, and --alone
// loads the skill by itself. Each run is a full Claude Code session on your own login, so run this from a terminal
// that `claude auth status` shows as signed in. Reports stay on this computer (--no-publish).
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { listSkills } from './skills.mjs';

const argv = process.argv.slice(2);
const extra = argv.includes('--') ? argv.splice(argv.indexOf('--')).slice(1) : [];
const take = (flag) => {
  const i = argv.indexOf(flag);
  return i === -1 ? null : argv.splice(i, 2)[1];
};
const has = (flag) => (argv.includes(flag) ? (argv.splice(argv.indexOf(flag), 1), true) : false);
const runs = take('--runs');
const jobs = take('-j') ?? '2';
const alone = has('--alone');
const withDrops = has('--with-drops');
const [name, kind = 'triggers'] = argv;

const skills = listSkills();
const skill = skills.find((s) => s.name === name);
if (!skill || !['triggers', 'outcomes', 'all'].includes(kind)) {
  console.error(`usage: node scripts/eval.mjs <skill> [triggers|outcomes|all] [--alone] [--with-drops] [--runs N] [-j N] [-- flags]\nskills: ${skills.map((s) => s.name).join(', ')}`);
  process.exit(2);
}
if (!fs.existsSync(path.join(skill.dir, 'evals'))) {
  console.error(`${skill.rel}/evals/ doesn't exist yet`);
  process.exit(2);
}

// Bind the result to the requested work, rather than trusting a partial report's aggregates.
const hold = (reason) => {
  console.error(`HOLD: eval not verified: ${reason}`);
  process.exit(1);
};
const modeFilter = kind === 'triggers' ? '*trigger-*' : kind === 'outcomes' ? 'outcome-*' : null;
const ablation = kind === 'triggers' ? 'none' : 'with-without';
let caseFilter = null;
const nativeExtra = [];
const reserved = new Set(['--json', '--report', '--output-dir', '--eval-dir', '--ablation',
  '--runs', '--threshold', '--tag', '--publish-report']);
for (let pos = 0; pos < extra.length; pos++) {
  const arg = extra[pos];
  const flag = arg.split('=')[0];
  if (reserved.has(flag)) hold(`${flag} changes the verification contract; use the wrapper modes or the native CLI for diagnostics`);
  if (flag === '--case') {
    if (caseFilter !== null) hold('only one --case filter is supported');
    caseFilter = arg.includes('=') ? arg.slice('--case='.length) : extra[++pos];
    if (!caseFilter || !/^[a-z0-9*?_-]+$/i.test(caseFilter)) hold('use a simple named-case glob (* or ?)');
  } else {
    nativeExtra.push(arg);
  }
}
const positiveInt = (value) => typeof value === 'string' && /^[1-9]\d*$/.test(value) && Number.isSafeInteger(Number(value));
if (runs !== null && !positiveInt(runs)) hold('--runs must be a positive integer before --');
const globMatches = (name, pattern) => !pattern || new RegExp('^' +
  pattern.replace(/\*/g, '.*').replace(/\?/g, '.') + '$').test(name);
const caseRoot = path.join(skill.dir, 'evals');
const expected = new Map();
const availableNames = [];
for (const entry of fs.readdirSync(caseRoot, { withFileTypes: true })) {
  if (!entry.isDirectory() || entry.name === 'results') continue;
  const dir = path.join(caseRoot, entry.name);
  const promptFile = path.join(dir, 'prompt.md');
  if (!fs.existsSync(promptFile)) continue; // not a prose case
  const prompt = fs.readFileSync(promptFile, 'utf8');
  const yamlFile = path.join(dir, 'case.yaml');
  const metadata = fs.existsSync(yamlFile) ? fs.readFileSync(yamlFile, 'utf8') : '';
  const frontmatter = prompt.match(/^---\r?\n([\s\S]*?)\r?\n---/u)?.[1] ?? '';
  const name = metadata.match(/^name:\s*([a-z0-9_-]+)\s*$/im)?.[1] ?? entry.name;
  availableNames.push(name);
  if (!globMatches(name, modeFilter) || !globMatches(name, caseFilter)) continue;
  const configuredRuns = metadata.match(/^runs:\s*(\d+)\s*$/m)?.[1] ??
    frontmatter.match(/^runs:\s*(\d+)\s*$/m)?.[1] ?? '3';
  if (!positiveInt(configuredRuns) || expected.has(name)) hold(`invalid or duplicate case definition: ${name}`);
  const graderDir = path.join(dir, 'graders');
  if (!fs.existsSync(graderDir)) hold(`no grader definitions: ${name}`);
  const graders = new Map();
  for (const file of fs.readdirSync(graderDir).filter((f) => f.endsWith('.md'))) {
    const grader = file.slice(0, -3);
    const source = fs.readFileSync(path.join(graderDir, file), 'utf8');
    // In ablated comparisons Skill tool-use checks are with-only indicators.
    const withOnly = /^type:\s*tool_used\s*$/m.test(source) && /^tool:\s*Skill\s*$/m.test(source);
    graders.set(grader, { withOnly });
  }
  if (!graders.size) hold(`no grader definitions: ${name}`);
  expected.set(name, { runs: Number(runs ?? configuredRuns), graders });
}
if (!expected.size) hold('the selected mode/filter has no cases');
if (caseFilter && modeFilter) {
  // The native CLI accepts one case glob. A narrower custom glob cannot select other modes;
  // do not let a broad override silently widen its coverage.
  for (const name of availableNames) {
    if (globMatches(name, caseFilter) && !globMatches(name, modeFilter)) {
      hold('the custom case filter must stay within the selected mode');
    }
  }
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), `eval-${name}-`));
let target = skill.dir;
let evalDir = 'evals';
if (!alone) {
  // A plugin whose skills/ folder links in the real skill folders, so edits in this checkout are what gets tested.
  target = path.join(tmp, 'plugin');
  fs.mkdirSync(path.join(target, '.claude-plugin'), { recursive: true });
  fs.mkdirSync(path.join(target, 'skills'));
  fs.writeFileSync(path.join(target, '.claude-plugin', 'plugin.json'),
    JSON.stringify({ name: 'charles-skills', version: '0.0.0', description: 'charles-skills, linked from a checkout for evals' }, null, 2));
  const shelves = new Set(['design', 'editing', 'qol', 'studio', ...(withDrops ? ['drops'] : [])]);
  for (const s of skills) {
    if (!shelves.has(s.shelf) && s.name !== name) continue;
    // Each skill's own files are linked in one by one, leaving out its evals/: the eval runner collects every case it
    // finds in the plugin, so another skill's cases would run too.
    const dir = path.join(target, 'skills', s.name);
    fs.mkdirSync(dir);
    if (s.name === name) {
      // The tested skill is copied in for real, without its evals/ and node_modules: the eval sandbox refuses a read
      // through a link that leaves the plugin, so an outcome run couldn't open a linked references/ or looks/ file
      // and planned from SKILL.md alone (25 Nov 2026).
      fs.cpSync(s.dir, dir, { recursive: true, filter: (src) => {
        const parts = path.relative(s.dir, src).split(path.sep);
        return parts[0] !== 'evals' && !parts.includes('node_modules');
      } });
      continue;
    }
    for (const entry of fs.readdirSync(s.dir)) if (entry !== 'evals') fs.symlinkSync(path.join(s.dir, entry), path.join(dir, entry));
  }
  // The eval dir must be a real folder inside the plugin (a link that leaves it is refused), so this skill's cases are
  // copied in, without earlier results.
  fs.cpSync(path.join(skill.dir, 'evals'), path.join(target, 'evals'), { recursive: true, filter: (src) => path.basename(src) !== 'results' });
}

const out = path.join(tmp, 'result.json');
const report = path.join(tmp, 'report.html');
const args = ['plugin', 'eval', target, '--eval-dir', evalDir, '--no-publish', '--trust-plugin',
  '--json', out, '--report', report, '--output-dir', path.join(tmp, 'results'), '-j', jobs];
if (caseFilter ?? modeFilter) args.push('--case', caseFilter ?? modeFilter);
args.push('--ablation', ablation);
if (kind === 'outcomes') args.push('--allow-tools', 'Bash', 'Write', 'Edit');
if (kind === 'all') args.push('--allow-tools', 'Bash', 'Write', 'Edit');
if (runs) args.push('--runs', runs);
args.push(...nativeExtra);

console.log(`${kind} for ${name}${alone ? ' (alone)' : ''}: claude ${args.join(' ')}\n`);
const run = spawnSync('claude', args, { stdio: 'inherit' });
if (!fs.existsSync(out)) hold(`native result missing (exit ${run.status ?? 'unknown'}${run.signal ? `, signal ${run.signal}` : ''})`);
let result;
try { result = JSON.parse(fs.readFileSync(out, 'utf8')); }
catch { hold('native result is not valid JSON'); }
if (!result || typeof result !== 'object' || result.schemaVersion !== 1) hold('unknown or malformed native result schema');
if ((result.partial !== false && result.partial !== undefined) || result.partialReason) {
  if (result.partialReason === 'auth_failed') console.error('Not signed in: run this from a terminal where claude auth status says loggedIn.');
  hold(`native evaluation was partial (${result.partialReason ?? 'unspecified'})`);
}
if (run.error || run.signal || run.status !== 0) hold(`native evaluator did not complete successfully (exit ${run.status ?? 'unknown'}${run.signal ? `, signal ${run.signal}` : ''})`);
if (result.suite?.ablation !== ablation || !Array.isArray(result.cases) || result.cases.length !== expected.size ||
    (result.aggregates?.casesTotal !== undefined && result.aggregates.casesTotal !== expected.size)) {
  hold(`expected ${expected.size} complete cases with ablation ${ablation}; observed ${result.cases?.length ?? 'unknown'}`);
}
const seen = new Set();
const verdicts = (actual, spec, baseline, label) => {
  if (!Array.isArray(actual)) hold(`${label}: missing grader verdicts`);
  const names = new Set();
  for (const g of actual) {
    if (!g || !spec.has(g.name) || names.has(g.name) || typeof g.passed !== 'boolean' ||
        typeof g.scored !== 'boolean' || (g.error !== undefined && g.error !== null && g.error !== '')) {
      hold(`${label}: unknown, duplicate or malformed grader verdict`);
    }
    names.add(g.name);
    if (!g.scored && (ablation === 'none' || !spec.get(g.name).withOnly)) hold(`${label}: required grader ${g.name} was not scored`);
    if (!baseline && !g.passed) hold(`${label}: grader ${g.name} did not pass`);
  }
  for (const [name, def] of spec) {
    if ((!baseline || !def.withOnly) && !names.has(name)) hold(`${label}: missing grader ${name}`);
  }
};
for (const c of result.cases) {
  if (!c || !expected.has(c.name) || seen.has(c.name)) hold('unexpected or duplicate case in result');
  seen.add(c.name);
  const spec = expected.get(c.name);
  if (!Array.isArray(c.graders) || c.graders.length !== spec.graders.size ||
      new Set(c.graders.map((g) => g?.name)).size !== spec.graders.size ||
      c.graders.some((g) => !spec.graders.has(g?.name))) hold(`${c.name}: grader definitions do not match the suite`);
  const keys = ablation === 'none' ? ['with'] : ['with', 'without'];
  if (!c.arms || Object.keys(c.arms).some((key) => !keys.includes(key))) hold(`${c.name}: wrong ablation arms`);
  for (const key of keys) {
    const arm = c.arms[key];
    if (!Array.isArray(arm) || arm.length !== spec.runs) {
      hold(`${c.name}/${key}: expected ${spec.runs} completed runs, observed ${arm?.length ?? 'missing'}`);
    }
    for (const [i, r] of arm.entries()) {
      const label = `${c.name}/${key} #${i + 1}`;
      if (!r || typeof r.passed !== 'boolean' || (r.error !== undefined && r.error !== null && r.error !== '') ||
          (r.skippedPaidGraders !== undefined && r.skippedPaidGraders !== false)) hold(`${label}: run errored, incomplete, or malformed`);
      verdicts(r.graders, spec.graders, key === 'without', label);
      if (key === 'with' && r.passed !== true) hold(`${label}: run did not pass`);
      // A complete baseline may legitimately fail. Never call it a failed evaluation.
    }
  }
}
for (const c of result.cases) {
  const arm = c.arms.with;
  const baseline = c.arms.without;
  console.log(`pass  ${c.name}  ${arm.length}/${arm.length}` +
    (baseline ? `  (baseline ${baseline.filter((r) => r.passed).length}/${baseline.length})` : ''));
}
const cost = Number.isFinite(result.costUsd) && result.costUsd >= 0 ? `$${result.costUsd.toFixed(2)}` : 'cost unknown';
console.log(`\n${seen.size}/${expected.size} cases passed, ${cost}. Report: ${report}`);
process.exit(0);
