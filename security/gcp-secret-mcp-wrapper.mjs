#!/usr/bin/env node
// gcp-secret-mcp-wrapper.mjs: launch any stdio MCP server with a secret fetched in memory
// from Google Cloud Secret Manager. Zero plaintext tokens on disk; Node 18+ stdlib only.
//
// Usage:
//   node security/gcp-secret-mcp-wrapper.mjs \
//     --project <gcp-project-id> --secret <secret-name> --env <ENV_VAR_NAME> [--prefix "Bearer "] \
//     -- <command> [args...]

import { execFileSync, spawn } from 'node:child_process';

const IS_WIN = process.platform === 'win32';
const args = process.argv.slice(2);
if (args.includes('--help') || args.includes('-h') || !args.length) {
  console.log('Usage: node gcp-secret-mcp-wrapper.mjs --project <id> --secret <name> --env <VAR> [--prefix <str>] -- <cmd> [args...]');
  process.exit(0);
}

const sepIdx = args.indexOf('--');
if (sepIdx === -1 || sepIdx === args.length - 1) {
  console.error('gcp-secret-mcp-wrapper: missing `-- <command> [args...]`');
  process.exit(2);
}

const flags = args.slice(0, sepIdx);
const childCmd = args[sepIdx + 1];
const childArgs = args.slice(sepIdx + 2);
const opt = (f, d = null) => {
  const i = flags.indexOf(f);
  return i === -1 || i + 1 >= flags.length ? d : flags[i + 1];
};

const project = opt('--project');
const secret = opt('--secret');
const envVar = opt('--env');
const prefix = opt('--prefix', '');
if (!project || !secret || !envVar) {
  console.error('gcp-secret-mcp-wrapper: --project, --secret, and --env are required');
  process.exit(2);
}

const gcloudBin = process.env.GCP_WRAPPER_GCLOUD_BIN || (IS_WIN ? 'gcloud.cmd' : 'gcloud');
let value;
try {
  value = execFileSync(
    gcloudBin,
    ['secrets', 'versions', 'access', 'latest', `--secret=${secret}`, `--project=${project}`, '--quiet'],
    { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 15000, shell: IS_WIN && gcloudBin.endsWith('.cmd') }
  ).trim();
} catch (err) {
  console.error(`gcp-secret-mcp-wrapper: failed to fetch secret '${secret}' from project '${project}' (exit ${err.status ?? 1})`);
  process.exit(1);
}

if (!value) {
  console.error(`gcp-secret-mcp-wrapper: secret '${secret}' returned empty value`);
  process.exit(1);
}

// On Windows, .cmd/.bat shims (such as npx) require shell: true or explicit .cmd resolution.
const useShell = IS_WIN && !/\.(exe|com)$/i.test(childCmd) && !/[\\/]/.test(childCmd);
const child = spawn(childCmd, childArgs, {
  stdio: 'inherit',
  shell: useShell,
  env: { ...process.env, [envVar]: `${prefix}${value}` },
});
child.on('error', (err) => {
  console.error(`gcp-secret-mcp-wrapper: failed to launch '${childCmd}': ${err.code || err.message}`);
  process.exit(1);
});
child.on('exit', (code, signal) => process.exit(signal ? 1 : (code ?? 0)));
