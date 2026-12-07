#!/usr/bin/env node
// kazalabs-setup.mjs: KazaLabs-branded interactive terminal setup, diagnostician, and installer
// for global harness customization across Claude Code and Google Antigravity.
// Zero external dependencies; Node 18+ compatible (uses fileURLToPath + path.relative).
//
// Modes:
//   node onboard/scripts/kazalabs-setup.mjs --diagnose [--workspace <dir>] [--json]
//   node onboard/scripts/kazalabs-setup.mjs --emit-form <file.md> [--workspace <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --preview --lang <en|fr-CA> --depth <L0..L4> [--groups a,b] [--workspace <dir>] [--home <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --apply   --lang <en|fr-CA> --depth <L0..L4> [--groups a,b] [--workspace <dir>] [--home <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --check   [--workspace <dir>] [--home <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --restore <restore.json>
//   node onboard/scripts/kazalabs-setup.mjs --interactive [--workspace <dir>]
//
// Safety: never overwrites a file this tool did not create; writes backups and restore.json BEFORE mutating.

import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { homedir, platform } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline/promises';

const HERE = dirname(fileURLToPath(import.meta.url));
const ONBOARD = resolve(HERE, '..');
const MANIFEST = '.kazalabs-harness.json';
const args = process.argv.slice(2);
const has = (f) => args.includes(f);
const opt = (f, d = null) => {
  const i = args.indexOf(f);
  return i === -1 || i + 1 >= args.length ? d : args[i + 1];
};

const C = {
  reset: '\x1b[0m',
  bold: '\x1b[1m',
  cyan: '\x1b[36m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  magenta: '\x1b[35m',
};

const DEPTHS = {
  L0: 'Core Contract + Evidence Gate + D119/D121 Plan Gate',
  L1: 'L0 + Skill Library (12 domains) & Stack-to-Framework Router',
  L2: 'L1 + Playwright E2E (390x844 & desktop) + @axe-core/playwright WCAG 2.1 AA',
  L3: 'L2 + NotebookLM Research-First Workflow + Primary-Source ADR Trail',
  L4: 'L3 + guardrails-lean 4 Hooks (Claude) + Antigravity Parity Rules + ~/.brain Monitors',
};

const DOMAINS = [
  { id: 'essentials', defaultLayer: 'global', always: true, desc: 'Plan, grill, handoff, writing, harness workflow' },
  { id: 'business', defaultLayer: 'global', desc: 'Strategy, pricing, SEO, sales, product discovery' },
  { id: 'web', defaultLayer: 'workspace', desc: 'Frontend UI, UX, a11y, Playwright visual checks, 3D/motion' },
  { id: 'software', defaultLayer: 'global', desc: 'Debug, review, TDD, architecture, multi-agent' },
  { id: 'backend', defaultLayer: 'workspace', desc: 'Node/TS, Python, Go/JVM, Rust, DBs, billing' },
  { id: 'data-ai', defaultLayer: 'workspace', desc: 'Data pipelines, ML engineering, AI agents & prompts' },
  { id: 'mobile', defaultLayer: 'workspace', desc: 'Swift/Apple, React Native, Flutter, Android' },
  { id: 'cloud-ops', defaultLayer: 'workspace', desc: 'Cloud infra, CI/CD, observability, pre-deploy review' },
  { id: 'security-legal', defaultLayer: 'global', desc: 'Threat models, GDPR/contract drafts (not legal advice)' },
  { id: 'platforms', defaultLayer: 'workspace', desc: 'Odoo, Shopify, WordPress, CRM, Zapier/n8n' },
  { id: 'web3', defaultLayer: 'workspace', desc: 'Solidity, smart contracts & audit prep' },
  { id: 'french', defaultLayer: 'global', desc: 'Everyday Québec French (fr-CA, casual register)' },
];

const sha256 = (textOrBuf) => createHash('sha256').update(textOrBuf).digest('hex');
const relPath = (root, target) => relative(root, target).replaceAll('\\', '/');

function banner() {
  console.log(`${C.cyan}${C.bold}`);
  console.log('╔══════════════════════════════════════════════════════════════╗');
  console.log('║               KAZALABS  ·  HARNESS ONBOARD                   ║');
  console.log('║   Global AI Harness Diagnostician, Stack Router & Setup      ║');
  console.log('╚══════════════════════════════════════════════════════════════╝');
  console.log(`${C.reset}`);
}

function cmdVersion(bin, flag = '--version') {
  try {
    const out = execFileSync(bin, [flag], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], timeout: 4000 });
    return out.trim().split(/\r?\n/)[0] || 'installed';
  } catch {
    return null;
  }
}

function countDirs(dir) {
  if (!existsSync(dir)) return 0;
  try { return readdirSync(dir, { withFileTypes: true }).filter((e) => e.isDirectory()).length; } catch { return 0; }
}

function countFiles(dir, ext = '.md') {
  if (!existsSync(dir)) return 0;
  try { return readdirSync(dir, { withFileTypes: true }).filter((e) => e.isFile() && e.name.endsWith(ext)).length; } catch { return 0; }
}

function safeJsonKeys(file, key) {
  if (!existsSync(file)) return [];
  try {
    const obj = JSON.parse(readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
    const sub = key ? obj?.[key] : obj;
    return sub && typeof sub === 'object' ? Object.keys(sub) : [];
  } catch { return ['(parse-error)']; }
}

function diagnose(workspaceDir, homeDir) {
  const home = resolve(homeDir || homedir());
  const ws = workspaceDir ? resolve(workspaceDir) : null;
  const claudeDir = join(home, '.claude');
  const geminiDir = join(home, '.gemini', 'config');

  const runtimes = {
    os: platform(),
    node: process.version,
    python: cmdVersion('python', '--version') || cmdVersion('python3', '--version'),
    git: cmdVersion('git', '--version'),
    gh: cmdVersion('gh', '--version'),
    gcloud: cmdVersion('gcloud', '--version'),
  };

  const ecosystems = {
    claudeCode: {
      present: existsSync(claudeDir),
      skills: countDirs(join(claudeDir, 'skills')),
      rules: countFiles(join(claudeDir, 'rules')),
      mcpServers: safeJsonKeys(join(home, '.claude.json'), 'mcpServers').length,
    },
    antigravity: {
      present: existsSync(geminiDir),
      skills: countDirs(join(geminiDir, 'skills')),
      rules: countFiles(join(geminiDir, 'rules')),
      plugins: countDirs(join(geminiDir, 'plugins')),
      mcpServers: safeJsonKeys(join(geminiDir, 'mcp_config.json'), 'mcpServers').length,
    },
    brain: existsSync(join(home, '.brain')),
  };

  const signals = [];
  if (ws && existsSync(ws)) {
    for (const f of [
      'package.json', 'vite.config.ts', 'vite.config.js', 'next.config.mjs', 'next.config.ts',
      'firebase.json', 'vercel.json', 'wrangler.toml', 'Dockerfile', 'cloudbuild.yaml',
      'pyproject.toml', 'requirements.txt', 'Cargo.toml', 'playwright.config.ts', 'playwright.config.js',
      '.github/workflows', '.agents/rules',
    ]) {
      if (existsSync(join(ws, f))) signals.push(f);
    }
  }

  let recommendedStack = 'Business & Advisory Workspace';
  let recommendedGroups = ['essentials', 'business'];
  if (signals.some((s) => s.startsWith('vite.config')) && signals.includes('firebase.json')) {
    recommendedStack = 'KazaLabs Web App (React + Vite + Tailwind + Firebase)';
    recommendedGroups = ['essentials', 'software', 'web', 'backend'];
  } else if (signals.some((s) => s.startsWith('next.config')) || signals.includes('wrangler.toml') || signals.includes('vercel.json')) {
    recommendedStack = 'Edge SSR Web App (Next.js / Cloudflare Workers)';
    recommendedGroups = ['essentials', 'software', 'web', 'cloud-ops'];
  } else if (signals.includes('pyproject.toml') || signals.includes('requirements.txt')) {
    recommendedStack = 'Python / AI Engineering (stacks/ml-keras & stacks/rag-local)';
    recommendedGroups = ['essentials', 'software', 'backend', 'data-ai'];
  } else if (signals.includes('Cargo.toml')) {
    recommendedStack = 'Rust Systems / CLI';
    recommendedGroups = ['essentials', 'software', 'backend'];
  } else if (signals.includes('package.json')) {
    recommendedStack = 'Node.js / TypeScript Application';
    recommendedGroups = ['essentials', 'software', 'web', 'backend'];
  }

  let recommendedDepth = 'L1';
  if (ecosystems.claudeCode.present && ecosystems.antigravity.present && ecosystems.brain) recommendedDepth = 'L4';
  else if (signals.some((s) => s.startsWith('playwright.config'))) recommendedDepth = 'L2';
  else if (ecosystems.claudeCode.present || ecosystems.antigravity.present) recommendedDepth = 'L3';

  return { runtimes, ecosystems, workspace: ws, signals, recommendedStack, recommendedDepth, recommendedGroups };
}

function buildFiles({ lang, depth, groups, workspace, home, d }) {
  const gconf = join(home, '.gemini', 'config');
  const rulesDir = join(gconf, 'rules');
  const gList = [...new Set(['essentials', ...groups])];
  const pw = ['L2', 'L3', 'L4'].includes(depth);
  const nlm = ['L3', 'L4'].includes(depth);

  const items = [
    {
      root: gconf,
      dst: join(rulesDir, 'kazalabs-plan-gate.md'),
      note: 'D119 plan gate (always on)',
      content: [
        '---',
        'trigger: always_on',
        '---',
        '',
        '## Plan Gate (D119)',
        'Before presenting an implementation plan for owner approval, verify:',
        '1. Zero `[MISSING]` or `[OPEN]` markers remain; resolve open questions first.',
        '2. `## Owner decisions` lists at least one concrete decision point.',
        '3. Every item under `## Accepted risks` quotes the owner explicitly (or states `- none`).',
        '4. Include `## Task prompt`, `## Steps` (each naming `Check:`), `## Verdict: PASS|CONDITIONAL`, and empty `## Blockers`.',
        '',
      ].join('\n'),
    },
    {
      root: gconf,
      dst: join(rulesDir, 'kazalabs-evidence-gate.md'),
      note: 'Evidence discipline re-check (always on)',
      content: [
        '---',
        'trigger: always_on',
        '---',
        '',
        '## Evidence Gate Re-Check',
        'Before emitting a substantive result after long runs, label load-bearing claims as `measured`, `sourced`, or `model-prior`, and verify reported command/test results in the current session.',
        '',
      ].join('\n'),
    },
    {
      root: gconf,
      dst: join(rulesDir, 'kazalabs-profile.md'),
      note: `Harness profile (${depth}, ${lang})`,
      content: [
        '---',
        'trigger: model_decision',
        'description: Active KazaLabs global harness profile (stack route, depth level, Playwright & NotebookLM habits).',
        '---',
        '',
        '## Harness profile',
        `- **Language:** ${lang}`,
        `- **Integration Depth:** ${depth} (${DEPTHS[depth] || 'custom'})`,
        `- **Routed Stack:** ${d.recommendedStack}`,
        `- **Domains:** ${gList.join(', ')}`,
        `- **Playwright E2E + axe-core:** ${pw ? 'enabled' : 'off'}`,
        `- **NotebookLM research-first:** ${nlm ? 'enabled' : 'off'}`,
        '',
      ].join('\n'),
    },
  ];

  if (workspace && existsSync(workspace)) {
    const ws = resolve(workspace);
    items.push(
      {
        root: ws,
        dst: join(ws, 'tracker.md'),
        note: 'Project step tracker (only if missing)',
        onlyIfMissing: true,
        content: '# Tracker\n\n- [ ] S1 First step (Check: <command>)\n',
      },
      {
        root: ws,
        dst: join(ws, 'state.md'),
        note: 'Project state snapshot (only if missing)',
        onlyIfMissing: true,
        content: '# State\n\nInitialized via kazalabs-setup.mjs.\n',
      }
    );
  }
  return items;
}

function manifestPath(root, gconf) {
  return root === gconf ? join(gconf, MANIFEST) : join(root, '.agents', MANIFEST);
}

function readManifest(mp) {
  return existsSync(mp) ? JSON.parse(readFileSync(mp, 'utf8')) : { tool: 'kazalabs-setup', items: {} };
}

function planActions(items, gconf) {
  const mCache = new Map();
  const getM = (root) => {
    const mp = manifestPath(root, gconf);
    if (!mCache.has(mp)) mCache.set(mp, readManifest(mp));
    return { mp, data: mCache.get(mp) };
  };
  return items.map((it) => {
    const { mp, data } = getM(it.root);
    const r = relPath(it.root, it.dst);
    const ours = Boolean(data.items[r]);
    let action = 'create';
    if (existsSync(it.dst)) {
      if (!ours || it.onlyIfMissing) action = 'skip';
      else action = sha256(readFileSync(it.dst)) === sha256(it.content) ? 'same' : 'update';
    }
    return { ...it, mp, rel: r, action };
  });
}

function applyPlan(planned, home, gconf) {
  const changes = planned.filter((p) => p.action === 'create' || p.action === 'update');
  const stamp = new Date().toISOString().replace(/[:.]/g, '-');
  const bdir = join(home, '.gemini', 'kazalabs-backups', stamp);
  mkdirSync(bdir, { recursive: true });

  const restoreInfo = { tool: 'kazalabs-setup', made: stamp, created: [], replaced: [], manifests: {} };
  const touchedManifests = new Map();
  let bIdx = 0;

  // Back up every manifest and existing target file BEFORE mutating anything.
  for (const p of changes) {
    if (!Object.prototype.hasOwnProperty.call(restoreInfo.manifests, p.mp)) {
      restoreInfo.manifests[p.mp] = existsSync(p.mp) ? readFileSync(p.mp, 'utf8') : null;
    }
    if (p.action === 'update') {
      const bFile = join(bdir, `bak-${bIdx++}`);
      cpSync(p.dst, bFile);
      restoreInfo.replaced.push({ path: p.dst, backup: bFile });
    } else {
      restoreInfo.created.push(p.dst);
    }
  }
  const rfile = join(bdir, 'restore.json');
  writeFileSync(rfile, JSON.stringify(restoreInfo, null, 2), 'utf8');

  for (const p of changes) {
    mkdirSync(dirname(p.dst), { recursive: true });
    writeFileSync(p.dst, p.content, 'utf8');
    if (!touchedManifests.has(p.mp)) touchedManifests.set(p.mp, readManifest(p.mp));
    touchedManifests.get(p.mp).items[p.rel] = { sha256: sha256(p.content), installed: stamp };
  }
  for (const [mp, m] of touchedManifests) {
    mkdirSync(dirname(mp), { recursive: true });
    writeFileSync(mp, JSON.stringify(m, null, 2), 'utf8');
  }

  console.log(`\nApplied ${changes.length} change(s). Undo: node onboard/scripts/kazalabs-setup.mjs --restore "${rfile}"`);
  return rfile;
}

function checkInstall(home, workspace) {
  const gconf = join(home, '.gemini', 'config');
  const roots = [gconf, ...(workspace ? [resolve(workspace)] : [])];
  let total = 0, bad = 0;
  for (const root of roots) {
    const mp = manifestPath(root, gconf);
    if (!existsSync(mp)) continue;
    const m = readManifest(mp);
    for (const [r, v] of Object.entries(m.items || {})) {
      total++;
      const full = join(root, r);
      if (!existsSync(full)) { bad++; console.log(`MISSING  ${full}`); }
      else if (sha256(readFileSync(full)) !== v.sha256) { bad++; console.log(`CHANGED  ${full}`); }
    }
  }
  console.log(`check: ${total - bad}/${total} items present and unchanged`);
  return total > 0 && bad === 0 ? 0 : 1;
}

function restoreInstall(rfile) {
  if (!rfile || !existsSync(rfile)) { console.error(`kazalabs-setup: restore file not found: ${rfile}`); process.exit(2); }
  const r = JSON.parse(readFileSync(rfile, 'utf8'));
  for (const { backup } of r.replaced || []) {
    if (!existsSync(backup)) { console.error(`kazalabs-setup: backup missing (${backup}); aborting restore safely`); process.exit(1); }
  }
  for (const p of r.created || []) if (existsSync(p)) { rmSync(p, { force: true }); console.log(`removed  ${p}`); }
  for (const { path: dst, backup } of r.replaced || []) { cpSync(backup, dst, { force: true }); console.log(`restored ${dst}`); }
  for (const [mp, text] of Object.entries(r.manifests || {})) {
    if (text === null) { if (existsSync(mp)) rmSync(mp, { force: true }); }
    else writeFileSync(mp, text, 'utf8');
  }
  console.log('restore complete');
  return 0;
}

function printDiagnostic(d) {
  console.log(`${C.bold}1. Environment Diagnostic (read-only)${C.reset}`);
  console.log(`   OS / Runtimes : ${d.runtimes.os} | Node ${d.runtimes.node} | ${d.runtimes.python || 'no python'} | ${d.runtimes.git || 'no git'}`);
  console.log(`   Cloud CLIs    : gh=${d.runtimes.gh ? 'yes' : 'no'} | gcloud=${d.runtimes.gcloud ? 'yes' : 'no'}`);
  console.log(`   Claude Code   : ${d.ecosystems.claudeCode.present ? `yes (${d.ecosystems.claudeCode.skills} skills, ${d.ecosystems.claudeCode.rules} rules, ${d.ecosystems.claudeCode.mcpServers} MCPs)` : 'not detected'}`);
  console.log(`   Antigravity   : ${d.ecosystems.antigravity.present ? `yes (${d.ecosystems.antigravity.skills} skills, ${d.ecosystems.antigravity.rules} rules, ${d.ecosystems.antigravity.plugins} plugins, ${d.ecosystems.antigravity.mcpServers} MCPs)` : 'not detected'}`);
  console.log(`   Brain Tracker : ${d.ecosystems.brain ? 'present (~/.brain)' : 'not detected'}`);
  if (d.workspace) {
    console.log(`   Workspace     : ${d.workspace}`);
    console.log(`   Signals found : ${d.signals.length ? d.signals.join(', ') : '(none)'}`);
  }
  console.log(`${C.green}   Routed Stack  : ${d.recommendedStack}${C.reset}`);
  console.log(`${C.green}   Suggested Depth: ${d.recommendedDepth} — ${DEPTHS[d.recommendedDepth]}${C.reset}`);
  console.log(`${C.green}   Suggested Areas: ${d.recommendedGroups.join(', ')}${C.reset}\n`);
}

function emitForm(outPath, d) {
  const target = resolve(outPath);
  if (existsSync(target)) { console.error(`kazalabs-setup: refusing to overwrite existing file: ${target}`); process.exit(1); }
  const tpl = readFileSync(join(ONBOARD, 'reference', 'harness-intake-template.md'), 'utf8');
  const header = `<!-- Generated by kazalabs-setup.mjs --emit-form -->\n<!-- Diagnosed stack: ${d.recommendedStack} | Suggested depth: ${d.recommendedDepth} -->\n\n`;
  writeFileSync(target, header + tpl, 'utf8');
  console.log(`Wrote fillable intake form -> ${target}`);
}

function printPlan(planned, { lang, depth, groups, workspace, d }) {
  banner();
  printDiagnostic(d);
  const gList = [...new Set(['essentials', ...groups])];
  console.log(`${C.bold}2. Harness Plan${C.reset}`);
  console.log(`   Language      : ${lang}`);
  console.log(`   Depth Level   : ${depth} — ${DEPTHS[depth] || '(unknown depth)'}`);
  console.log(`   Stack Route   : ${d.recommendedStack}`);
  console.log(`   Playwright    : ${['L2', 'L3', 'L4'].includes(depth) ? 'enabled' : 'off'}`);
  console.log(`   NotebookLM    : ${['L3', 'L4'].includes(depth) ? 'enabled' : 'off'}`);
  console.log(`   Domains       : ${gList.join(', ')}`);
  if (workspace) console.log(`   Workspace     : ${resolve(workspace)}`);
  console.log('');
  const lbl = { create: 'ADD    ', update: 'UPDATE ', same: 'SAME   ', skip: 'SKIP   ' };
  for (const p of planned) console.log(`   ${lbl[p.action]} ${p.dst}   (${p.note})`);
}

async function interactive(d, home) {
  banner();
  printDiagnostic(d);
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  try {
    const langAns = (await rl.question(`Language [en / fr-CA] (default: en): `)).trim() || 'en';
    console.log('\nIntegration Depth Hierarchy:');
    for (const [k, v] of Object.entries(DEPTHS)) console.log(`  ${C.cyan}${k}${C.reset}: ${v}`);
    const depthAns = ((await rl.question(`\nChoose depth [L0-L4] (recommended: ${d.recommendedDepth}): `)).trim() || d.recommendedDepth).toUpperCase();
    console.log('\nCapability Domains:');
    for (const dom of DOMAINS) console.log(`  ${C.magenta}${dom.id.padEnd(15)}${C.reset} [${dom.defaultLayer.padEnd(9)}] ${dom.desc}`);
    const grpAns = (await rl.question(`\nDomains (comma-separated, or 'all') (recommended: ${d.recommendedGroups.join(',')}): `)).trim();
    const groups = grpAns === 'all' ? DOMAINS.map((x) => x.id) : (grpAns ? grpAns.split(',').map((s) => s.trim()).filter(Boolean) : d.recommendedGroups);
    const wsAns = (await rl.question(`\nWorkspace folder (optional, default: ${d.workspace || 'none'}): `)).trim() || d.workspace;
    const gconf = join(home, '.gemini', 'config');
    const planned = planActions(buildFiles({ lang: langAns, depth: depthAns, groups, workspace: wsAns, home, d }), gconf);
    console.log('');
    printPlan(planned, { lang: langAns, depth: depthAns, groups, workspace: wsAns, d });
    const go = (await rl.question(`\nApply these changes now? [y/N]: `)).trim().toLowerCase();
    if (go === 'y' || go === 'yes') {
      applyPlan(planned, home, gconf);
      process.exit(checkInstall(home, wsAns));
    } else {
      console.log(`${C.yellow}Preview only: nothing was changed.${C.reset}`);
    }
  } finally {
    rl.close();
  }
}

// ---------- dispatch ----------
const homeArg = resolve(opt('--home', homedir()));
const wsArg = opt('--workspace');

if (has('--restore')) process.exit(restoreInstall(opt('--restore')));
if (has('--check')) process.exit(checkInstall(homeArg, wsArg));

if (has('--help') || has('-h') || (!has('--diagnose') && !has('--emit-form') && !has('--preview') && !has('--apply') && !has('--interactive'))) {
  banner();
  console.log('Usage:');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --diagnose [--workspace <dir>] [--json]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --emit-form <file.md> [--workspace <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --preview --lang <en|fr-CA> --depth <L0..L4> [--groups a,b] [--workspace <dir>] [--home <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --apply   --lang <en|fr-CA> --depth <L0..L4> [--groups a,b] [--workspace <dir>] [--home <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --check   [--workspace <dir>] [--home <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --restore <restore.json>');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --interactive [--workspace <dir>]');
  process.exit(0);
}

const diag = diagnose(wsArg, homeArg);
if (has('--diagnose')) {
  if (has('--json')) console.log(JSON.stringify(diag, null, 2));
  else { banner(); printDiagnostic(diag); }
  process.exit(0);
}
if (has('--emit-form')) {
  const out = opt('--emit-form');
  if (!out) { console.error('kazalabs-setup: --emit-form requires a file path'); process.exit(2); }
  emitForm(out, diag);
  process.exit(0);
}
if (has('--preview') || has('--apply')) {
  const lang = opt('--lang', 'en');
  const depth = (opt('--depth', diag.recommendedDepth) || 'L1').toUpperCase();
  const groups = (opt('--groups', diag.recommendedGroups.join(',')) || '').split(',').map((s) => s.trim()).filter(Boolean);
  const gconf = join(homeArg, '.gemini', 'config');
  const planned = planActions(buildFiles({ lang, depth, groups, workspace: wsArg, home: homeArg, d: diag }), gconf);
  printPlan(planned, { lang, depth, groups, workspace: wsArg, d: diag });
  if (has('--apply')) {
    applyPlan(planned, homeArg, gconf);
    process.exit(checkInstall(homeArg, wsArg));
  } else {
    console.log(`\n${C.yellow}Preview only: nothing was changed. Re-run with --apply to install.${C.reset}`);
    process.exit(0);
  }
}
if (has('--interactive')) {
  await interactive(diag, homeArg);
  process.exit(0);
}
