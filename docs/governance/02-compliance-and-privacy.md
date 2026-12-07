# 02 · Compliance & Privacy Engineering

> *Engineering reference only — not legal advice.*

## Privacy-by-Design Controls (Québec Law 25 / GDPR Patterns)
1. **Data minimization & local-first storage:** Keep raw transcripts, owner quotes, and internal audit data strictly local (e.g. `~/.guardrails-lean/`, gitignored) so only sanitized counts and alarms enter shared trackers.
2. **Zero secrets in code or config:** Never commit `.env*`, API keys, or PATs. Use Google Cloud Secret Manager (see `security/gcp-secret-mcp-wrapper.mjs`) or Workload Identity Federation (WIF). If a credential ever hits git, stop and rotate it immediately—scrubbing the file is not rotation.
3. **Consent & audit logs:** Persist consent proofs and audit records server-side in append-only/write-once collections inaccessible to client mutation.
4. **Media & payload hygiene:** Validate all inputs at the boundary with strict schemas; strip EXIF/GPS metadata from uploads; separate private client files from public CDN/CMS buckets.
5. **Pre-publish privacy gate:** Before pushing any public repository or release, run an automated scan for emails, tokens, local filesystem paths, and client/staff names, and export a clean history with zero leaked commits.
