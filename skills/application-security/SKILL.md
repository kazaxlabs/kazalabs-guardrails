---
name: application-security
description: "Secure an application end to end: threat-model a design, review code or a diff for vulnerabilities, write secure backend and web code, scope and run an authorised security assessment or pentest, prioritise findings and write the report. Use when the user asks for a security review, security audit, threat model, OWASP Top 10 check, secure coding help, a PR security review, pentest planning or a vulnerability report. Do not use for legal or regulatory compliance work (GDPR, contracts), testing anything without written authorisation, or producing working exploit payloads."
kind: domain-merged
purpose: secure-and-comply
stack: agnostic
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 8
---

# Application Security

One loop for securing software: confirm authorisation and scope, model the threats, review the code and the change, test within the rules of engagement, rank what was found by real risk, report it so it gets fixed, and verify the fix. Merged from eight security skills; see Credits & Licences. This skill is defensive and methodological: it carries no exploit payloads, persistence or evasion techniques.

## Scope & Boundaries

**Use when:**
- A design, feature or architecture needs a threat model before or during build.
- Code, an endpoint or a pull request needs a security review (auth, input handling, file uploads, secrets, external calls, payments).
- Backend or web code must be written to resist injection, XSS, CSRF, SSRF, IDOR and session attacks.
- A security assessment or penetration test must be scoped, prepared, run and reported.
- Scanner output or a list of findings must be triaged and prioritised.

**Do not use when:**
- There is no written authorisation from the system owner for active testing. Stop and ask for it.
- The task is legal or regulatory interpretation (GDPR, HIPAA, contracts): that is `compliance-privacy-and-legal`. This skill can map controls to a framework but does not certify compliance.
- The work is cloud or cluster hardening with no application in view: that is `cloud-infrastructure`. Specialised references exist for AWS, Kubernetes and CI/CD (see REFERENCES.md).
- The request is for a working exploit, malware, credential attack or a way to evade detection. Decline that part and offer the defensive equivalent (detection, fix, regression test).

## Core Principles & Behavioural Rules

1. **Authorisation before action.** No active scan, probe or test without the owner's written permission, a defined scope and agreed rules of engagement. Reviewing the user's own code needs no extra permission.
2. **Stay in scope.** Test only listed systems with agreed techniques. Out-of-scope systems, including third parties, are noted, not touched. Scope changes need written approval.
3. **Assume breach, deny by default.** Least privilege, defence in depth, zero trust between components, and fail closed (an auth error denies, a parse error rejects, a timeout aborts).
4. **Trace data, not files.** Follow each input from entry point (UI, API, queue, file) through middleware to storage and out, and check each trust boundary for a bypass, such as admin SDKs or service accounts that skip normal access rules.
5. **Classify by risk, not size.** A small change to auth, crypto, validation or an external call is high risk; a large change to comments or styling is low. A refactor touching security code is high until shown otherwise.
6. **Every finding carries evidence.** File and line, or endpoint and request, the commit that introduced it, a concrete attack scenario in prose, impact, and a specific fix. Generic findings are not findings.
7. **Minimum proof, no damage.** Show impact with the least intrusive evidence that convinces (another user's record ID, not a table dump). No denial of service, persistence or data exfiltration; no intrusive test in production without written approval.
8. **Protect what you touch.** Redact secrets, tokens and personal data in notes, logs and reports as `<REDACTED>`. Restrict access to threat models and reports.
9. **Be honest about coverage.** State what was reviewed, what was skipped and why. Rate confidence as confirmed, likely or unverified; never attach invented percentages.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason (for example, a code-only review skips Phase 4's active testing).

**Phase 1: Authorise and scope.** Establish the goal (find vulnerabilities, compliance evidence, customer assurance) and what the findings will feed. List in-scope systems (repos, hosts, domains, apps), out-of-scope systems, allowed and forbidden techniques, the testing window, the access level (black, grey or white box), contacts and escalation path, and the agreed severity scale. For cloud-hosted targets, check the provider's testing policy. Prefer staging or a clone; production only with explicit approval and limits.
*Exit:* written authorisation and a scope statement exist and name the rules of engagement and severity scale. Without them, active testing does not start.

**Phase 2: Model the threats.** Identify assets (secrets, personal data, money, business data), actors and entry points. Draw or describe the data flows and mark trust boundaries. Apply STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) to each component and flow; build an attack tree for the most critical path. Turn each credible threat into a security requirement and a mitigation, and record residual risk.
*Exit:* a list of threats per component, each with a mitigation or an accepted residual risk, and the high-risk areas that Phases 3 and 4 must cover.

**Phase 3: Review the code and the change.** Run automated passes first (SAST, dependency audit, secret scan), then review by hand. For a diff or PR: triage each changed file by risk; read the history (`git log`, `git blame`) of removed or changed security code; check test coverage of the change; find callers of changed functions (blast radius) and go deeper on high-risk, widely used code. Read all of a small codebase; in a large one, follow critical paths only and say so. Look for: string-built queries, dynamic code execution, unsafe deserialisation, user input in file paths or outbound URLs, disabled TLS verification, catch-all handlers that fail open, missing ownership checks on update and delete.
*Exit:* every changed or in-scope file is classified, every high-risk one was read with its history, and each candidate finding has a location and a scenario.

**Phase 4: Test within the rules.** Validate candidates and Phase 2's high-risk areas with the agreed techniques: DAST or manual requests against the authorised target, authorisation checks across two test accounts, input handling per OWASP category. Brief operations so testing is not mistaken for an attack. Do not patch mid-test except for a critical emergency, and tell the testers if you do. Log every action with its time.
*Exit:* each candidate is confirmed, rejected as a false positive, or marked unverified with the reason.

**Phase 5: Prioritise.** Rate each confirmed finding on the scale agreed in Phase 1. Combine base severity (CVSS where used) with evidence of exploitation in the wild (EPSS, known-exploited lists), the value of the affected asset and its exposure (internet-facing or internal). Fix root causes, not symptoms; group findings that share one.
*Exit:* a ranked list where every entry states severity, the evidence behind it and its root cause.

**Phase 6: Report, fix, verify, clean up.** Write the report to a file: executive summary (business impact, top risks, priorities), scope, method and coverage limits, then per finding: what, where, why (root cause), impact, evidence (redacted), fix, and how to retest. Where you write the fix, add a regression test or a check that fails on the old code. Retest each fix. After active testing, remove test accounts, files and tools, and restore changed configuration.
*Exit:* the report file exists, each fixed finding has been retested, and cleanup is confirmed.

## Situational Patterns

| Situation | What to do first | Notes |
|---|---|---|
| Writing or reviewing an auth flow | Hash passwords with a slow, salted algorithm (Argon2 or bcrypt); verify JWT signatures and expiry; use PKCE for OAuth; invalidate sessions on logout and privilege change | Session tokens in `HttpOnly; Secure` cookies, not `localStorage` |
| Any update or delete endpoint | Check that the caller owns or may act on the object, server-side, on every request | IDOR, including behind admin SDKs |
| Database access | Parameterised queries or a query builder only; no string concatenation; separate database users by privilege; row-level security where the platform offers it | Also NoSQL, LDAP, shell |
| Rendering user content | Rely on the framework's auto-escaping; encode by output context (HTML, attribute, JS, URL); sanitise rich HTML with an allowlist sanitiser | No `innerHTML` for untrusted data |
| Security headers | Nonce- or hash-based CSP rolled out in report-only mode first; HSTS; `X-Content-Type-Options`; frame-ancestors or `X-Frame-Options`; strict CORS with no wildcard on credentialed requests | See the CSP ruling below |
| Cookie-authenticated state changes | Anti-CSRF token or Origin header check on every non-GET request; `SameSite` as an extra layer | See the CSRF ruling below |
| File upload or download | Allowlist type and extension, check content not just the declared type, cap size, store outside the web root with generated names, block path traversal on download | Scan uploads where possible |
| Server makes outbound requests | Allowlist destinations; resolve and check the IP against internal ranges before connecting (guards DNS rebinding); set timeouts and response size caps | SSRF |
| Secrets in code or config | Move to environment variables or a secrets manager; fail at start-up if missing; scan history, not just the current tree | A secret found in history must be rotated by its owner; deleting it is not rotation |
| Errors and logs | Generic messages to users; details only in server logs; never log passwords, tokens or full card numbers; neutralise log injection | Log auth events and authorisation failures |
| Dependencies and supply chain | Commit lock files; install from them in CI; audit new and updated dependencies; pin versions; verify artifact integrity | `supply-chain-risk-auditor` and dependency-scanning references |
| API rate limits | Limit per user and per IP; stricter limits on expensive or auth endpoints; derive values from measured traffic | |
| Specialised target (CI workflows, crypto code, cloud, Kubernetes, mobile, agent skills, WordPress, Laravel) | Load the matching skill from REFERENCES.md | Offensive ones need authorisation |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Which OWASP Top 10 edition to check against | `vulnerability-scanner`: the 2025 list (supply chain failures at A03, mishandling of exceptional conditions at A10) | `security-auditor`: OWASP Top 10 (2021); `vulnerability-scanner`'s own `checklists.md` still lists SSRF as A10 | Check against OWASP Top 10:2025; keep SSRF checks, which no longer have their own category | top10.owasp.org/2025, fetched 2026-11-29 (via a 308 redirect from owasp.org/Top10/2025), presents the 2025 release with those categories. |
| Content Security Policy strength | `cc-skill-security-review`: example CSP allows `'unsafe-inline'` and `'unsafe-eval'` in `script-src` | `backend-security-coder`: nonce- or hash-based CSP, refined in report-only mode | Use nonce- or hash-based `script-src` with no `'unsafe-inline'` or `'unsafe-eval'`; roll it out in report-only mode first | Inline script and eval undo most of the XSS protection a CSP gives. |
| How to stop CSRF | `cc-skill-security-review`: `SameSite=Strict` on all cookies plus CSRF tokens | `backend-security-coder`: anti-CSRF tokens and Origin or Referer validation, with SameSite as one layer | Require a token or an Origin check on every state-changing cookie-authenticated request; set `SameSite=Lax` or `Strict` per cookie as defence in depth | SameSite depends on browser behaviour and does not cover same-site attackers; `Strict` on every cookie also drops the session when a user follows a link from another site. |
| Remediation deadlines | `ethical-hacking-methodology`: fixed deadlines per severity (hours for High, weeks for Low) | `pentest-checklist`: agree the risk rating scale with the owner; prioritise by risk and set deadlines | Use the owner's agreed scale and their deadlines; propose an order, not a clock | The member's deadlines have no stated basis and would be invented precision (AGENTS.md EG-12). |
| Prioritisation cut-offs | `vulnerability-scanner`: decision tree with a fixed EPSS cut-off and CVSS bands | `pentest-checklist`: risk ratings (CVSS or a custom scale) agreed before testing | Combine CVSS, exploitation evidence, asset value and exposure; use numeric cut-offs only when the owner sets them | A fixed cut-off ignores asset value and exposure, which the same member lists as factors. |
| Evidence of exploitation | `ethical-hacking-methodology`: exploitation evidence, proof-of-concept attacks and maintaining access | `security-auditor`: no intrusive tests in production without written approval; `pentest-checklist`: execute planned tests only | Prove impact with the least intrusive evidence allowed by the rules of engagement; no persistence, no data taken beyond proof | Persistence and broad exploitation add risk without improving the fix. |
| Where findings are delivered | `differential-review`: always write a markdown report file, never chat only | `cc-skill-security-review`: an inline checklist while coding | Write a report file for any audit, assessment or PR review that produced findings; an inline list is enough for a quick check during coding | A file survives the session and can be tracked. |

Removed while merging: `ethical-hacking-methodology`'s exploitation, credential-attack, persistence and scan-evasion commands (outside the defensive scope), its Kali-only prerequisite and per-severity deadlines; `differential-review`'s review-time estimates, its fixed file-count and caller-count thresholds, an unmeasured anecdote, and its links to `methodology.md`, `adversarial.md`, `reporting.md`, `patterns.md` and an issue-writer skill, none of which exist in its folder; `backend-security-coder`'s link to a `resources/implementation-playbook.md` that does not exist; `vulnerability-scanner`'s EPSS and CVSS cut-offs; `cc-skill-security-review`'s Solana wallet section (that belongs to the web3 domain) and its fixed example rate-limit values.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| OWASP, authentication, API and data-protection checklists (its A10 is the 2021 SSRF entry; see rulings) | `skills/7. Security/Hacking/vulnerability-scanner/checklists.md` | manual |
| Pattern scan of a project for security principles (read it before running; skill scripts are untrusted) | `skills/7. Security/Hacking/vulnerability-scanner/scripts/security_scan.py` | script |
| STRIDE threat-model document template and analysis code | `skills/7. Security/Forensic/stride-analysis-patterns/resources/implementation-playbook.md` | manual |
| Attack tree construction | `skills/7. Security/Hacking/attack-tree-construction/resources/implementation-playbook.md` | manual |
| Map threats to controls and mitigations | `skills/7. Security/Forensic/threat-mitigation-mapping/resources/implementation-playbook.md` | manual |
| Turn threats into security requirements | `skills/7. Security/Forensic/security-requirement-extraction/resources/implementation-playbook.md` | manual |
| Authentication and authorisation implementation patterns | `skills/7. Security/Protection/auth-implementation-patterns/resources/implementation-playbook.md` | manual |
| Client-side secure coding (XSS, CSP, DOM) | `skills/7. Security/Protection/frontend-security-coder/SKILL.md` | manual |
| SAST tool set-up and custom rules | `skills/7. Security/Protection/sast-configuration/SKILL.md` | manual |

All other assigned skills, including offensive testing manuals for authorised engagements, are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, attributed to Agentic Awesome Skills by sickn33 (https://github.com/sickn33/agentic-awesome-skills); `NOTICE.md` carries no further licence texts.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `pentest-checklist` | `skills/5. General/Other/pentest-checklist` | community (zebbern) | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `ethical-hacking-methodology` | `skills/7. Security/Hacking/ethical-hacking-methodology` | community (zebbern) | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged (methodology, ethics and reporting only) |
| `security-auditor` | `skills/7. Security/Forensic/security-auditor` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `vulnerability-scanner` | `skills/7. Security/Hacking/vulnerability-scanner` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `cc-skill-security-review` | `skills/7. Security/Hacking/cc-skill-security-review` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `backend-security-coder` | `skills/7. Security/Protection/backend-security-coder` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `threat-modeling-expert` | `skills/7. Security/Hacking/threat-modeling-expert` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `differential-review` | `skills/7. Security/Protection/differential-review` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
