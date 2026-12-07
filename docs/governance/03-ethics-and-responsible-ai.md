# 03 · Ethics & Responsible AI

Responsible AI engineering turns abstract values into verifiable checks:

1. **Honesty & evidence discipline:** Label every load-bearing claim as `measured` (run this session), `sourced` (fetched HTTP 200 this session), or `model-prior` (assumption). Never fabricate precision, metrics, or citations.
2. **Human agency over automation:** Agents draft, diagnose, and verify; humans own sign-ins, payments, terms acceptance, risk acceptance, and outward-facing actions.
3. **Bias, label quality & evaluation rigor:**
   - Lock train/validation/held-out splits before tuning.
   - Use tools like `cleanlab` to surface suspect labels for human review instead of auto-correcting them silently.
   - Hold back models that fail their declared quality bar (e.g., holding Request Miner v2 until held-out accuracy `>= 0.90`).
4. **Inclusive & accessible UX:** Enforce WCAG 2.1 AA contrast (`>= 4.5:1`), keyboard navigation, `:focus-visible`, `prefers-reduced-motion`, and plain-language summaries (`In plain English:` / `En clair :`) for non-technical stakeholders.
5. **Transparency on limits:** Document known failure modes and scope limits openly (for example, noting that GDPR checklists do not cover Québec Law 25, or that `run_command` writes are outside a file-tool watcher).
