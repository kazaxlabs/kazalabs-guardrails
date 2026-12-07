#!/usr/bin/env node
// kazalabs-setup.mjs: KazaLabs-branded interactive terminal setup & environment diagnostician
// for global harness customization across Claude Code and Google Antigravity.
// Zero external dependencies; Node 18+ compatible (no import.meta.dirname).
//
// Modes:
//   node onboard/scripts/kazalabs-setup.mjs --diagnose [--workspace <dir>] [--json]
//   node onboard/scripts/kazalabs-setup.mjs --emit-form <file.md> [--workspace <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --preview --lang <en|fr> --depth <L0..L4> [--groups a,b] [--workspace <dir>]
//   node onboard/scripts/kazalabs-setup.mjs --interactive [--workspace <dir>]
//
// Safety: strictly read-only unless --emit-form <file.md> is passed (refuses to overwrite existing files).
// Never reads or prints credential values or secret tokens.

import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { homedir, platform } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline/promises';

const HERE = dirname(fileURLToPath(import.meta.url));
const ONBOARD = resolve(HERE, '..');
const args = process.argv.slice(2);
const has = (f) => args.includes(f);
const opt = (f, d = null) => {
  const i = args.indexOf(f);
  return i === -1 || i + 1 >= args.length ? d : args[i + 1];
};

const C = {
  reset: '\x1b[0m',
  bold: '\x1b[1m',
  dim: '\x1b[2m',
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
  try {
    return readdirSync(dir, { withFileTypes: true }).filter((e) => e.isDirectory()).length;
  } catch {
    return 0;
  }
}

function countFiles(dir, ext = '.md') {
  if (!existsSync(dir)) return 0;
  try {
    return readdirSync(dir, { withFileTypes: true }).filter((e) => e.isFile() && e.name.endsWith(ext)).length;
  } catch {
    return 0;
  }
}

function safeJsonKeys(file, key) {
  if (!existsSync(file)) return [];
  try {
    const raw = readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
    const obj = JSON.parse(raw);
    const sub = key ? obj?.[key] : obj;
    return sub && typeof sub === 'object' ? Object.keys(sub) : [];
  } catch {
    return ['(parse-error)'];
  }
}

function diagnose(workspaceDir) {
  const home = resolve(opt('--home', homedir()));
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
    const check = (name) => existsSync(join(ws, name));
    for (const f of [
      'package.json', 'vite.config.ts', 'vite.config.js', 'next.config.mjs', 'next.config.ts',
      'firebase.json', 'vercel.json', 'wrangler.toml', 'Dockerfile', 'cloudbuild.yaml',
      'pyproject.toml', 'requirements.txt', 'Cargo.toml', 'playwright.config.ts', 'playwright.config.js',
      '.github/workflows', '.agents/rules',
    ]) {
      if (check(f)) signals.push(f);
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

  return {
    runtimes,
    ecosystems,
    workspace: ws,
    signals,
    recommendedStack,
    recommendedDepth,
    recommendedGroups,
  };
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
  if (existsSync(target)) {
    console.error(`kazalabs-setup: refusing to overwrite existing file: ${target}`);
    process.exit(1);
  }
  const tpl = readFileSync(join(ONBOARD, 'reference', 'harness-intake-template.md'), 'utf8');
  const header = [
    '<!-- Generated by kazalabs-setup.mjs --emit-form (read-only diagnostic attached) -->',
    `<!-- Diagnosed stack: ${d.recommendedStack} | Suggested depth: ${d.recommendedDepth} | Signals: ${d.signals.join(', ') || 'none'} -->`,
    '',
  ].join('\n');
  writeFileSync(target, header + tpl, 'utf8');
  console.log(`Wrote fillable intake form -> ${target}`);
}

function printPreview({ lang, depth, groups, workspace, d }) {
  banner();
  printDiagnostic(d);
  const gList = [...new Set(['essentials', ...groups])];
  console.log(`${C.bold}2. Dry-Run Harness Plan (preview only — zero files modified)${C.reset}`);
  console.log(`   Language      : ${lang}`);
  console.log(`   Depth Level   : ${depth} — ${DEPTHS[depth] || '(unknown depth)'}`);
  console.log(`   Stack Route   : ${d.recommendedStack}`);
  console.log(`   Playwright    : ${['L2', 'L3', 'L4'].includes(depth) ? 'enabled (E2E mobile+desktop + axe-core)' : 'off'}`);
  console.log(`   NotebookLM    : ${['L3', 'L4'].includes(depth) ? 'enabled (research-first workflow)' : 'off'}`);
  console.log(`   Guardrails    : ${depth === 'L4' ? 'enabled (4 Claude gates + Antigravity plan-gate.md + brain monitors)' : 'core contract only'}`);
  console.log(`   Domains       : ${gList.join(', ')}`);
  if (workspace) console.log(`   Workspace     : ${resolve(workspace)}`);
  console.log(`\n${C.yellow}Preview only: nothing was changed. Confirm exact file diffs with the owner before applying (D121).${C.reset}`);
}

async function interactive(d) {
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
    const groups = grpAns === 'all'
      ? DOMAINS.map((x) => x.id)
      : (grpAns ? grpAns.split(',').map((s) => s.trim()).filter(Boolean) : d.recommendedGroups);
    const wsAns = (await rl.question(`\nWorkspace folder for project-scoped skills (optional, default: ${d.workspace || 'none'}): `)).trim() || d.workspace;
    console.log('');
    printPreview({ lang: langAns, depth: depthAns, groups, workspace: wsAns, d });
  } finally {
    rl.close();
  }
}

// ---------- dispatch ----------
const wsArg = opt('--workspace');
if (has('--help') || has('-h') || (!has('--diagnose') && !has('--emit-form') && !has('--preview') && !has('--interactive'))) {
  banner();
  console.log('Usage:');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --diagnose [--workspace <dir>] [--json]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --emit-form <file.md> [--workspace <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --preview --lang <en|fr-CA> --depth <L0..L4> [--groups a,b] [--workspace <dir>]');
  console.log('  node onboard/scripts/kazalabs-setup.mjs --interactive [--workspace <dir>]');
  process.exit(0);
}

const diag = diagnose(wsArg);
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
if (has('--preview')) {
  const lang = opt('--lang', 'en');
  const depth = (opt('--depth', diag.recommendedDepth) || 'L1').toUpperCase();
  const groups = (opt('--groups', diag.recommendedGroups.join(',')) || '').split(',').map((s) => s.trim()).filter(Boolean);
  printPreview({ lang, depth, groups, workspace: wsArg, d: diag });
  process.exit(0);
}
if (has('--interactive')) {
  await interactive(diag);
  process.exit(0);
}
