import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const HERE = dirname(fileURLToPath(import.meta.url));
const SETUP = resolve(HERE, '..', 'onboard', 'scripts', 'kazalabs-setup.mjs');

test('kazalabs-setup --apply -> --check -> detect drift -> --restore restores cleanly', () => {
  const base = mkdtempSync(join(tmpdir(), 'kg-setup-test-'));
  const home = join(base, 'home');
  const ws = join(base, 'ws');
  mkdirSync(home, { recursive: true });
  mkdirSync(ws, { recursive: true });
  writeFileSync(join(ws, 'pyproject.toml'), '[project]\nname="demo"\n', 'utf8');
  writeFileSync(join(ws, 'tracker.md'), '# Existing User Tracker\n', 'utf8');

  try {
    // 1. Apply
    const apply = spawnSync(
      process.execPath,
      [SETUP, '--apply', '--lang', 'en', '--depth', 'L4', '--groups', 'software,data-ai', '--home', home, '--workspace', ws],
      { encoding: 'utf8' }
    );
    assert.equal(apply.status, 0, `apply failed: ${apply.stdout}\n${apply.stderr}`);
    assert.match(apply.stdout, /check: 4\/4 items present and unchanged/);
    // Pre-existing user tracker.md must NOT be overwritten
    assert.equal(readFileSync(join(ws, 'tracker.md'), 'utf8'), '# Existing User Tracker\n');
    // Missing state.md SHOULD be created
    assert.ok(existsSync(join(ws, 'state.md')));

    // 2. Check passes
    const chk1 = spawnSync(process.execPath, [SETUP, '--check', '--home', home, '--workspace', ws], { encoding: 'utf8' });
    assert.equal(chk1.status, 0);

    // 3. Tamper with an installed rule -> check MUST fail (exit 1)
    const gateRule = join(home, '.gemini', 'config', 'rules', 'kazalabs-plan-gate.md');
    writeFileSync(gateRule, 'tampered', 'utf8');
    const chk2 = spawnSync(process.execPath, [SETUP, '--check', '--home', home, '--workspace', ws], { encoding: 'utf8' });
    assert.equal(chk2.status, 1);

    // 4. Restore using printed restore.json -> installed files removed, user tracker.md intact
    const m = apply.stdout.match(/--restore "([^"]+)"/);
    assert.ok(m, 'restore path not printed');
    const res = spawnSync(process.execPath, [SETUP, '--restore', m[1]], { encoding: 'utf8' });
    assert.equal(res.status, 0, res.stderr);
    assert.equal(existsSync(gateRule), false);
    assert.equal(existsSync(join(ws, 'state.md')), false);
    assert.equal(readFileSync(join(ws, 'tracker.md'), 'utf8'), '# Existing User Tracker\n');
  } finally {
    rmSync(base, { recursive: true, force: true });
  }
});
