import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, rmSync, chmodSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const HERE = dirname(fileURLToPath(import.meta.url));
const WRAPPER = resolve(HERE, '..', 'security', 'gcp-secret-mcp-wrapper.mjs');
const IS_WIN = process.platform === 'win32';

test('gcp-secret-mcp-wrapper fetches secret via gcloud shim and injects prefixed env into child', () => {
  const dir = mkdtempSync(join(tmpdir(), 'kg-sec-test-'));
  try {
    const mockGcloud = join(dir, IS_WIN ? 'mock-gcloud.cmd' : 'mock-gcloud.sh');
    if (IS_WIN) {
      writeFileSync(mockGcloud, '@echo off\r\necho test-secret-value-123\r\n', 'utf8');
    } else {
      writeFileSync(mockGcloud, '#!/usr/bin/env sh\necho test-secret-value-123\n', 'utf8');
      chmodSync(mockGcloud, 0o755);
    }

    const r = spawnSync(
      process.execPath,
      [
        WRAPPER,
        '--project', 'demo-proj',
        '--secret', 'DEMO_TOKEN',
        '--env', 'INJECTED_AUTH',
        '--prefix', 'Bearer ',
        '--',
        process.execPath, '-e', 'process.stdout.write(process.env.INJECTED_AUTH || "")',
      ],
      {
        encoding: 'utf8',
        env: { ...process.env, GCP_WRAPPER_GCLOUD_BIN: mockGcloud },
      }
    );
    assert.equal(r.status, 0, `stderr=${r.stderr}`);
    assert.equal(r.stdout, 'Bearer test-secret-value-123');
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('gcp-secret-mcp-wrapper fails closed (exit 2) when required flags are missing', () => {
  const r = spawnSync(process.execPath, [WRAPPER, '--project', 'demo', '--', 'echo', 'hi'], { encoding: 'utf8' });
  assert.equal(r.status, 2);
});
