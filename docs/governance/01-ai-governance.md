# 01 · AI Governance

Effective AI governance relies on **enforceable gates and written records**, not informal trust.

## Core Principles
1. **Named human accountability (HITL):** Every irreversible action (push, deploy, delete, spend, external send, global config edit) requires explicit human approval recorded in the owner's own words (`D119`/`D121`).
2. **Written decision trails:** Record non-trivial architectural, vendor, or policy decisions in `docs/adr/ADR-NNNN-*.md` or a structured decision log with Context, Options, Decision, and Consequences.
3. **Tool & model inventory:** Track which agents, MCP servers, plugins, and models have access to each repository. Disable unused connectors and prune broken configs.
4. **Reversible rollouts:** Back up before every configuration or guardrail change and keep a tested one-command rollback (`restore.json` or `.bak` snapshot).
5. **Independent verification:** Separate the author from the verifier—use machine gates (unit tests, mutation tests, linters, CI) or an independent second agent rather than self-review.
