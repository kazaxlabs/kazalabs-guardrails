---
name: compliance-privacy-and-legal
description: "Audit a codebase or design for GDPR-style privacy compliance; build privacy into a new feature (minimisation, consent, retention, user rights); map personal-data flows and third-party processors; check readiness against HIPAA, SOC 2 or PCI DSS controls; draft privacy policies, terms, NDAs and disclosure notices for counsel review; review a contract clause by clause; triage legal exposure for a product. Use when the user says GDPR, privacy, consent, DSAR, data retention, compliance check, privacy policy, terms of service, NDA, contract review or legal risk. Does not cover Quebec Law 25 and gives no legal advice."
kind: domain-merged
purpose: secure-and-comply
stack: agnostic
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 8
---

# Compliance, Privacy and Legal

One method for privacy and legal work on software: name the jurisdictions, inventory the personal data, check each obligation against evidence in the code and documents, report gaps with the article they map to, and hand anything legal to qualified counsel. Merged from eight privacy, compliance and legal-document skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Designing or reviewing a feature, schema, API or flow that collects personal data.
- Auditing a codebase or system description for GDPR compliance: data inventory, legal basis, consent, retention, rights, processors, transfers, breach readiness.
- Building data-subject request handling (access, rectification, erasure, restriction, portability, objection) or a consent mechanism.
- Assessing control readiness for HIPAA, SOC 2 or PCI DSS as engineering work.
- Drafting a privacy policy, terms of service, NDA, master service agreement or automated-decision notice as a draft for counsel.
- Reviewing a contract for risky clauses, or triaging a product's legal exposure before launch.

**Not covered, say so to the user:**
- **Quebec Law 25** (Act respecting the protection of personal information in the private sector, as amended by Bill 64). The members name it but none carries its requirements; their few Law 25 checks are unverified and one borrows GDPR's 72-hour breach window (see Conflicts & Rulings). For Quebec residents, state that this skill does not establish Law 25 obligations and that counsel or the Commission d'accès à l'information's own guidance must settle them. GDPR coverage is not Law 25 coverage.
- PIPEDA, CCPA/CPRA, LGPD and other regimes beyond a flag that they may apply: members list them without their rules.
- Legal advice, certification or a formal audit opinion. Output is a draft or a gap list for a qualified lawyer, DPO or auditor.
- Secure-coding depth, pentesting and threat models: the application-security domain. Customs, food-safety and medical-device regulation: the reference skills in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Jurisdiction first.** Before any finding, establish where users are, what data is processed, the sector, and which regimes may apply. Name every regime this skill does not cover rather than silently applying GDPR to it.
2. **Evidence, not assertion.** Every finding cites where it was observed (file and line, document section, clause number) and the specific article or control it maps to. Do not cite an article you have not checked; mark it "article unverified".
3. **Never declare a system compliant.** Report the gaps found and the stages run. "No gaps found in the stages run" is the strongest statement allowed; compliance is a finding for a qualified auditor.
4. **Not legal advice, every time.** Every report and every drafted document carries a line saying it is not legal advice and must be reviewed by qualified counsel; jurisdiction-sensitive clauses carry `[COUNSEL REVIEW REQUIRED]`.
5. **Minimise by default.** Every personal-data field needs a documented purpose and a retention period; collection that "might be useful later" is a finding.
6. **Consent before collection.** Non-essential collection, tracking and third-party SDKs load only after an explicit opt-in; no pre-checked boxes; one consent per purpose; withdrawal as easy as giving it.
7. **Read-only during audits.** Do not modify code, data or documents while auditing; propose remediation instead.
8. **Protect the evidence.** Audit artefacts contain personal data and secrets; redact them in reports and limit where they are stored.

## Standard Workflow

**Step 1: Scope.** Record the system or document under review, the user locations, the data categories, the sector and the candidate regimes. Mark which regimes this skill covers (GDPR as engineering guidance; HIPAA, SOC 2, PCI DSS as control checklists) and which it does not (Law 25 and the others above).
*Exit:* a scope line and a "not covered" line in the report header.

**Step 2: Inventory personal data.** Sweep form inputs, API request bodies, database schema fields, third-party SDK initialisations (analytics, payment, chat, advertising, crash reporting), cookies and local storage, and server logs that capture IP addresses, user agents or identifiers. Flag special categories (health, religion, ethnicity and the other Article 9 data), criminal-offence data and children's data. A static scanner may help (Situational Patterns); its output is a lead to confirm in the code, not a finding.
*Exit:* a table of data category, collection point, destination.

**Step 3: Legal basis and consent.** For each category, record the Article 6 basis (consent, contract, legal obligation, vital interests, public task, legitimate interests with a documented balancing test). Where the basis is consent, check it is obtained before collection, specific, unbundled, recorded and withdrawable. Special-category data needs an Article 9 condition.
*Exit:* every inventory row has a basis or is a finding.

**Step 4: Retention, rights and deletion.** Check a retention period exists per category and is enforced (scheduled deletion or anonymisation, backups included). Check each data-subject right has a working path: access, rectification, erasure, restriction, portability (machine-readable export), objection. Requests are answered without undue delay and within one month of receipt, extendable by two further months for complex or numerous requests if the person is told within the first month (GDPR Article 12(3)).
*Exit:* each right is marked present, partial or missing, with its location.

**Step 5: Processors and transfers.** List every third party receiving personal data, the data shared, whether a data processing agreement exists, and the transfer mechanism for any destination outside the EU/EEA (adequacy decision or safeguards such as standard contractual clauses). A transfer with no mechanism is a finding.
*Exit:* a processor table with no blank cells.

**Step 6: Security and breach readiness.** Check encryption in transit and at rest, role-based access, audit logging of access to sensitive data, PII-free logs and generic client-facing errors. Check a breach process exists: detection, a documented record, and notification of the supervisory authority without undue delay and, where feasible, within 72 hours of awareness for breaches likely to risk people's rights (GDPR Article 33(1)), plus notice to affected people when the risk is high.
*Exit:* each control marked present, partial or missing.

**Step 7: Policy alignment.** Compare the published privacy policy and cookie notice against what Steps 2 and 5 found. Collection or sharing that the policy does not disclose is a finding; so is a disclosed practice the code does not honour.
*Exit:* a gap list in both directions.

**Step 8: Report.** Header (scope, date, regimes covered, regimes not covered), data inventory, findings (finding, location, severity, article or control, remediation), processor table, remediation order, and the not-legal-advice line. Severity: **Critical** (unlawful processing or exposure happening now), **High** (likely breach of an obligation), **Medium** (gap in documentation or process), **Low** (improvement). Critical and High carry `[COUNSEL REVIEW REQUIRED]`.
*Exit:* a report a lawyer or DPO can verify line by line.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Building a new feature that touches personal data | Before code: is each field necessary, is consent in place, is it encrypted, is there a retention rule, can the user export and delete it, are third parties disclosed, are logs clean, are backups in the retention rule | Return explicit field allowlists from APIs, never whole user objects; hash or tokenise identifiers in logs |
| Adding a third-party SDK | Ask what it collects, where it sends it, whether it loads before consent, whether it can be disabled on opt-out, and whether its policy matches yours | Load only after consent; add it to the processor table |
| Static data-flow scan wanted | Optional: run a privacy scanner such as Privado only with the user's approval, a pinned image version and a read-only mount; fall back to a grep for personal-data field names, cookies and local storage | Confirm every hit in code before reporting it |
| HIPAA, SOC 2 or PCI DSS readiness | Map each required control to evidence (config, code, policy, log); report gaps by control | Never claim certification; see the compliance playbook and `pci-compliance` in the Reference Layer |
| Drafting a privacy policy | Sections: organisation and privacy contact; data and purpose per category; legal basis; retention schedule; processor table; user rights; automated decision-making; cross-border transfers; breach procedure; contact and complaints | Header `DRAFT FOR LEGAL REVIEW`; build from the Step 2 and Step 5 findings, not from a template's guesses |
| Drafting terms of service or an MSA | Parties and scope; payment; IP; limitation of liability; indemnification; warranty disclaimer; termination and refunds; governing law and disputes; prohibited use | Liability caps, indemnity scope and governing law always `[COUNSEL REVIEW REQUIRED]` |
| Drafting an NDA | Definition of confidential information; obligations; exclusions; term; remedies; governing law | Ask for the parties, purpose, term and jurisdiction first |
| Automated-decision notice | Plain description; decisions made automatically; data used; right to human review; opt-out; contact | Check the product actually offers the review and opt-out it promises |
| Reviewing a contract | Identify parties, type, jurisdiction, term and renewal; then each clause: type, plain-English meaning, risk (Critical to Low), rationale, action (accept, negotiate, reject, refer to counsel); list the worst clauses; draft alternative wording for Critical and High | Review every clause; never omit one; ask for pasted text if the file will not parse |
| Legal exposure triage for a product | Walk privacy, automated decisions, financial-advice risk in outputs, IP and open-source licences (copyleft in proprietary SaaS), scraping and external data, client contract coverage, sector licensing | Severity and a one-line rationale per area; list the documents counsel needs |
| User is in Quebec or asks about Law 25 | Say this skill does not cover Law 25, give the GDPR-based findings as engineering hygiene only, and refer the Law 25 questions to counsel | Do not present GDPR deadlines as Law 25 deadlines |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Deadline for data-subject requests | `gdpr-data-handling` (rights summary): respond within one month | `gdpr-data-handling` (checklist and don'ts): a 30-day deadline | One month from receipt, extendable by two further months with notice and reasons inside the first month | GDPR Article 12(3) says one month, not 30 days (text fetched from gdpr-info.eu on 2026-11-29, HTTP 200; EUR-Lex returned an empty page, so the official text was not read) |
| Coverage of Quebec Law 25 | `gdpr-compliance-audit`: audits GDPR, PIPEDA and Law 25, with four Law 25 checks including breach reporting in a 72-hour window | `gdpr-data-handling`: the 72-hour notification is a GDPR rule (Article 33) | This skill does not cover Law 25; the member's Law 25 checks become questions for counsel and the 72-hour window is stated only as GDPR's | GDPR Article 33(1) has the 72-hour window (fetched 2026-11-29); the Law 25 text was not retrievable (legisquebec.gouv.qc.ca returned HTTP 403), so no Law 25 rule is established here |
| Overall compliance verdict | `gdpr-compliance-audit`: rate the system COMPLIANT, PARTIAL or NON-COMPLIANT | `security-compliance-compliance-check`: never claim compliance without a formal audit | Report gaps and the stages run; never output "compliant" | An agent review is not an audit; a compliant label would be relied on as a legal finding |
| Risk scale | `liability-risk-triage`: a 1 to 10 score for every domain, 8 and above to counsel | `contract-review`: Critical, High, Medium, Low per clause | Critical to Low with a one-line rationale; Critical and High go to counsel | The 1 to 10 scores have no stated rubric, so they are invented precision (EG-12) |
| How to find personal data in code | `privacy-scan`: run the Privado scanner image (tag `latest`) and fall back to grep | `gdpr-compliance-audit`: manual sweep of forms, schemas, SDKs, cookies and logs | Always do the manual sweep; a scanner is optional, needs user approval, a pinned version and a read-only mount | A `latest` tag is not reproducible, a third-party container on the user's code needs consent, and static scans miss runtime flows |
| One standard or many | `privacy-by-design`: design for the strictest framework, it often satisfies the others | `legal-document-generator`: flag each jurisdiction separately with counsel review | Use the strictest rule as an engineering default, but list each regime's obligations separately in reports and documents | Regimes differ in thresholds and deadlines, so "strictest satisfies all" fails exactly where it matters |
| Document header and wording | `legal-document-generator`: a fixed organisation header, notary certification and mandated wording about AI agents | `security-compliance-compliance-check`: policy templates without house wording | Neutral header with `DRAFT FOR LEGAL REVIEW`; certification and AI wording only when counsel or the user asks | The member's header and phrases belong to one organisation's house style |

Removed while merging: `privacy-scan`'s example command with a specific person's project path; `legal-document-generator`'s organisation-specific "Prepared By" header; `liability-risk-triage`'s 1 to 10 scores and the "Score 8-10" bands; `gdpr-compliance-audit`'s "consensus vote" label (its three sub-checks are kept as Steps 2, 7 and 3); `privacy-by-design`'s example retention periods in its SQL sample, which were illustrations, not rules.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| GDPR code patterns: consent store, DSAR handler, retention jobs, breach handler | `skills/7. Security/Compliance/gdpr-data-handling/resources/implementation-playbook.md` | manual |
| Multi-framework controls: GDPR, HIPAA, PCI DSS, audit logging, CI compliance checks | `skills/7. Security/Protection/security-compliance-compliance-check/resources/implementation-playbook.md` | manual |
| Privacy-by-design code samples (minimal models, consent gates, safe logging) | `skills/7. Security/Protection/privacy-by-design/SKILL.md` | manual |
| Static privacy scan commands and report layout | `skills/10. Legal/Compliance/privacy-scan/SKILL.md` | manual |
| Document skeletons for privacy policy, ToS, NDA, automated-decision notice | `skills/10. Legal/Documents/legal-document-generator/SKILL.md` | template |
| Contract risk register layout | `skills/10. Legal/Documents/contract-review/SKILL.md` | template |
| PCI DSS requirements for card-data handling | `skills/7. Security/Protection/pci-compliance/SKILL.md` | manual |
| Cloud compliance checks against CIS, PCI DSS, HIPAA, SOC 2 on AWS | `skills/7. Security/Forensic/aws-compliance-checker/SKILL.md` | manual |

All other skills assigned to this domain are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds only a pointer to these credits.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `gdpr-compliance-audit` | `skills/10. Legal/Compliance/gdpr-compliance-audit` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `gdpr-data-handling` | `skills/7. Security/Compliance/gdpr-data-handling` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `privacy-by-design` | `skills/7. Security/Protection/privacy-by-design` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `privacy-scan` | `skills/10. Legal/Compliance/privacy-scan` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `security-compliance-compliance-check` | `skills/7. Security/Protection/security-compliance-compliance-check` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `legal-document-generator` | `skills/10. Legal/Documents/legal-document-generator` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `contract-review` | `skills/10. Legal/Documents/contract-review` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `liability-risk-triage` | `skills/10. Legal/Compliance/liability-risk-triage` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
