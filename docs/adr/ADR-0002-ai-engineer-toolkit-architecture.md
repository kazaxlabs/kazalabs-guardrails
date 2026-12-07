# ADR-0002: Evolving `kazalabs-guardrails` into a Complete AI Engineer Toolkit

**Status:** Accepted (2026-12-06, owner: "apply the proposal")
**Date:** 2026-12-06
**Deciders:** Owner

## Context
`kazalabs-guardrails` (`v0.1.0-alpha`) provides four zero-dependency Python guardrail hooks, a Node 18+ onboarding wizard (`onboard/`), and 13 licence-cleared skill branches. To serve as a complete AI Engineer Toolkit without sacrificing hook latency (`< 100 ms`), heavy ML, RAG, and evaluation dependencies must remain strictly isolated from the stdlib-only hook core.

## Decision
Adopt **Option A (Modular Stdlib Core + Opt-In Extras & Stack Templates)**:
1. Keep `guardrails_lean/` 100% Python standard library (`pyproject.toml` has zero required dependencies).
2. Expose opt-in extras in `pyproject.toml`: `[ml]` (Keras 3, PyTorch, scikit-learn, Optuna, Cleanlab, DuckDB), `[rag]` (FastEmbed, FAISS, Qdrant, DuckDB), `[evals]` (Inspect AI, pytest), `[security]` (detect-secrets), and `[all]`.
3. Add curated stack templates under `stacks/` (`ml-keras`, `rag-local`, `spec-driven`).
4. Add a deterministic, stdlib-only CI eval harness under `evals/` (`run_evals.py` + golden JSONL fixtures).
5. Add a zero-plaintext-token Secret Manager MCP wrapper under `security/gcp-secret-mcp-wrapper.mjs`.

## Consequences
- **Positive:** Hooks remain `< 100 ms` with zero third-party import failures; AI engineers install only the stacks they need; CI verifies unit tests, mutations, evals, and Node scripts on both Ubuntu and Windows.
- **Negative:** Optional extra version pins require periodic review when upstream ML libraries release breaking changes.
