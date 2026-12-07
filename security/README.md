# Security & Zero-Plaintext-Token MCP Wrapper (`security/`)

Never store raw API keys or Personal Access Tokens inside `mcp_config.json` or `.claude.json`.

## `gcp-secret-mcp-wrapper.mjs`
Fetches a secret in memory at launch time via `gcloud secrets versions access latest`, injects it into the child process environment (with an optional prefix such as `Bearer `), and spawns any stdio MCP server.

### Example `mcp_config.json` Entry (Zero Secrets on Disk)
```json
{
  "mcpServers": {
    "github": {
      "command": "node",
      "args": [
        "/path/to/kazalabs-guardrails/security/gcp-secret-mcp-wrapper.mjs",
        "--project", "my-gcp-project",
        "--secret", "GITHUB_PERSONAL_ACCESS_TOKEN",
        "--env", "GITHUB_PERSONAL_ACCESS_TOKEN",
        "--",
        "npx", "-y", "@modelcontextprotocol/server-github"
      ]
    }
  }
}
```

### Pre-Commit Secret Hygiene
Install `pip install -e ".[security]"` (`detect-secrets`) or run `gitleaks` in CI to block accidental credential commits.
