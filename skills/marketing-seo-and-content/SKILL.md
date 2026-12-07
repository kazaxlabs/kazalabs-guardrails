---
name: marketing-seo-and-content
description: "Audit a site for search and AI-answer visibility, investigate a sudden organic traffic or ranking drop, fix crawl and indexing problems, design structured data, and review content before it is published. Use when the user says SEO audit, AEO, GEO, AI search, not indexed, traffic dropped, schema markup, JSON-LD, E-E-A-T or content quality. Routes ads, social media, email marketing, CRO and launch work to the reference skills listed in REFERENCES.md. Do not use for sales process or CRM work, or general copywriting with no search goal."
kind: domain-merged
purpose: grow-and-communicate
stack: agnostic
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 6
---

# Marketing, SEO and Content

One loop for search work: scope it, collect evidence, classify each issue by layer, rank fixes by what blocks the most, then verify. It covers classic search, AI answer engines and the content that serves both. Merged from six skills; see Credits & Licences. Paid ads, social media, email, CRO and launches are routed to reference skills (Situational Patterns, REFERENCES.md).

## Scope & Boundaries

**Use when:**
- The user wants an SEO health check of a site, a section or a page.
- Organic clicks, impressions or rankings fell suddenly and the cause is unknown.
- Pages are not being indexed, or crawl and sitemap problems are suspected.
- Content should be cited by AI answer engines (AEO/GEO) as well as ranked.
- Structured data (JSON-LD) has to be chosen, written or validated.
- A page or post needs a quality review before publishing.

**Do not use when:**
- The task is sales process, lead handling or CRM work (`sales-and-customers` domain).
- The task is general copywriting or editing with no search goal (`writing-and-communication` domain).
- The task is front-end performance engineering beyond diagnosing Core Web Vitals (`web-frontend-and-ui` domain).
- The task is a paid-ads, social, email, CRO or launch plan: load the matching reference skill from REFERENCES.md.

## Core Principles & Behavioural Rules

1. **Evidence or it is not a finding.** Every issue cites something observed: a URL, a response code, a header, a Search Console export, a crawl result, a log line, a diff. A best-practice claim with no observation is a recommendation, not a finding.
2. **Diagnose before prescribing.** Clarify scope, goal and data access first. When context is missing, state the assumptions and proceed.
3. **Access before quality.** Check that pages can be crawled and indexed before judging content; when traffic falls, rule out technical regressions before blaming quality.
4. **Content earns ranking; technical health enables it.** There is no fixed order of ranking factors. Content relevance and usefulness usually decide between comparable pages; failing technical basics can hold a good page back.
5. **Markup must match visible content.** Structured data describes what the user can see. Never add schema for content that is not on the page, self-serving reviews, or fabricated values. Schema makes a page eligible for rich results; it does not guarantee them.
6. **Write for the reader; structure for extraction.** Answer the query directly, show who wrote it and why they are qualified, date it, cite sources. Use extractable structures (summary, definitions, lists, tables, FAQs) where the intent calls for them, not as a fixed template.
7. **No invented numbers.** No ranking-factor weights, citation-rate claims, projected scores or recovery timelines without a measured basis. Thresholds come from the platform's own documentation.
8. **Tools are evidence, not authority.** Do not report a tool's score without saying what the data shows and why it matters; do not rest a conclusion on a single tool.
9. **State limits.** An audit measures readiness, not guaranteed rankings. Competition and algorithm changes are outside it.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Scope.** Establish site type, primary goal (traffic, leads, conversions, visibility), markets and languages, whether the work is a routine audit, an incident, a content review or a schema task, and what data exists: Search Console, analytics, server or CDN logs, deploy and CMS change history, a local code checkout.
*Exit:* a written scope line and an assumptions list. If the user reports a sudden drop, switch to the incident pattern in Situational Patterns.

**Phase 2: Crawl and index.** Check, in order: `robots.txt` (accidental blocks, staging rules, sitemap reference); XML sitemaps (accessible, valid, only canonical indexable URLs, sensibly segmented, submitted and processed); index coverage (indexed against expected; excluded URLs sorted into intentional and accidental: incorrect `noindex` or `X-Robots-Tag`, canonical conflicts, soft 404s, duplicates without consolidation); canonical consistency (HTTPS, host, trailing slash, self-reference); redirect chains and loops; 4xx and 5xx rates and any rate-limiting or blocking of crawlers by security tools.
*Exit:* each check is marked pass, fail with evidence, or not checked with the reason.

**Phase 3: Architecture and links.** Check that key pages sit within a few clicks of the home page in a logical hierarchy, that no URL is orphaned, and that internal links reinforce important pages with descriptive anchors and no broken links. On large sites, check parameter handling, faceted navigation, crawlable pagination for infinite scroll, and session IDs in URLs.
*Exit:* a list of structural issues, each with the affected URL pattern.

**Phase 4: Page experience.** Read field data first (Search Console, CrUX or PageSpeed Insights field section), then lab data to explain it. Google's published "good" thresholds, measured at the 75th percentile of page loads: LCP within 2.5 s, INP of 200 ms or less, CLS of 0.1 or less. Check mobile parity, viewport, HTTPS and mixed content.
*Exit:* each Core Web Vital reported with its source (field or lab) and the device segment.

**Phase 5: On-page and content.** Per page or template: unique, intent-matching title; descriptive meta description (affects clicks, not ranking); one clear H1 and a logical heading hierarchy; content that satisfies intent with depth and original value; natural keyword use with no stuffing and no competing internal page for the same intent; image alt text, formats and lazy loading. E-E-A-T: first-hand experience, named and qualified author, citations, transparent business information, accurate and dated content.
*Exit:* findings per template or page, each with evidence.

**Phase 6: AI answer readiness and structured data.** Check that answers are extractable (a direct answer near the top, definitions, lists, tables, a visible FAQ where questions are real), entities are consistent across the web, dates and authors are shown, and AI crawler access matches the owner's stated policy in `robots.txt`. For schema, run the eligibility gate in Situational Patterns before writing any JSON-LD.
*Exit:* AI-readiness gaps listed; schema either justified with its type or rejected with the reason.

**Phase 7: Classify, rank and report.** For every issue record: Issue (one sentence, no solution), Category (crawlability and indexation, technical foundations, on-page, content and E-E-A-T, authority and trust, AI readiness), Evidence (URLs, headers, exports, metrics), Likely cause, Severity (Critical blocks crawling, indexing or ranking; then High, Medium, Low), Confidence (High: directly observed and repeatable; Medium: strong indicators; Low: indirect or sampled), Why it matters, Recommendation. Order actions as: Critical blockers, high-impact fixes affecting many pages or templates, quick wins, longer-term structural and content work. Order by dependency; give no durations unless asked.
*Exit:* an issue table and an ordered action plan, each action traced to its findings, plus a limitations line.

**Phase 8: Verify.** After a fix ships, re-run the check that found the issue (fetch the URL and headers, re-validate the JSON-LD, re-export coverage, re-run the crawler or the member scripts in the Reference Layer) and compare against the Phase 2 to 6 record. Attribute any change to a specific fix; do not celebrate a metric move that no fix explains.
*Exit:* each closed issue has a re-run check showing the fix.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Sudden traffic or ranking drop | Reconstruct the timeline from Search Console (clicks, impressions, CTR, position over 6 to 12 months); is the drop step-like or gradual | Step-like points to a deploy, technical failure or manual action; gradual to quality reassessment or competition |
| Drop: classify the incident | Bucket it: algorithm update, technical failure, manual action, content reassessment, demand or seasonality | More than one bucket can apply; check the Manual Actions report before anything else |
| Drop: segment it | Split by device, country, branded against non-branded, page type | Mobile only: rendering or mobile UX; one country: geo-targeting or `hreflang`; non-branded hit harder: often quality |
| Drop: find the cause | Ask for every change in the weeks before the drop (redesign, migration, CMS or plugin update, CDN or WAF change, robots, canonicals, redirects, bulk edits); write each cause as hypothesis, evidence, test, fix | Rank hypotheses by impact, ease of validation and reversibility; roll back a harmful deploy first |
| Local business | Google Business Profile completeness, consistent name, address and phone, location pages, genuine reviews | Load `local-seo-service-business` or `local-legal-seo-audit` |
| Schema eligibility gate | Proceed only if: the type is supported by Google for the target rich result, every marked entity is visible on the page, required properties have real values, the data can be kept in sync | Validate with the Rich Results Test and the Schema.org validator; use `@graph` with one primary entity when a page has several |
| Content review before publishing | Run Phase 5 and 6 checks on the draft; sort issues into fix before publishing, fix soon, polish | Report what is missing and why it matters; no projected scores |
| Pages at scale from data | Load `programmatic-seo`; check every template for unique value, index bloat and sitemap hygiene | Thin templated pages harm the whole section |
| Ads, social, email, launch, referral | Load `paid-ads`, `social-content`, `email-sequence`, `email-systems`, `launch-strategy` or `referral-program` | Platform-specific skills are in REFERENCES.md |
| Conversion (page, form, signup, popup, onboarding, paywall) | Load the matching `*-cro` skill; `ab-test-setup` to test a change | Ranking and conversion are separate goals; state which one the user wants |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Single health score | `seo-audit`: compute a weighted 0 to 100 SEO Health Index with fixed category weights and point deductions | `seo-fundamentals`: there is no fixed ranking-factor order; validate with multiple signals, not one metric | Report findings with severity and confidence; give a composite score only if the user asks, labelled as a convention, never as a measurement | The weights and deductions have no measured basis (EG-12), and a single number hides which issue limits the site |
| Schema go/no-go | `schema-markup`: compute an Eligibility and Impact Index and proceed only at 70 or above | `seo-fundamentals`: schema enables eligibility, does not guarantee rich results | Use the qualitative eligibility gate (supported type, visible content, real required values, maintainable); stop if any condition fails | Each gate condition is checkable against the page and the platform's documentation; the score threshold is not |
| How far recommendations go | `seo-audit`: state what should be done; no implementation steps unless explicitly requested | `seo-forensic-incident-response`: give a concrete, implementable fix for each finding | Routine audit: recommendations only, with implementation steps on request; incident: give the concrete fix for each confirmed cause, and change code or settings only when asked | In an incident the owner needs the fix to stop losses; in a routine audit unrequested implementation detail buries the priorities |
| Recovery timelines | `seo-forensic-incident-response`: phase the plan as fixed day ranges (0 to 3 days, 3 to 14 days, 2 to 8 weeks) | `seo-audit`: avoid timelines unless explicitly requested | Order actions by dependency and severity; add durations only when the user asks, and mark them as estimates | Recovery speed depends on crawl frequency and competition, which the agent cannot measure (EG-12) |
| AEO content format | `seo-aeo-content-quality-auditor`: a TL;DR block and at least 4 FAQ entries are required, and content below 50/100 must not be published | `geo-fundamentals`: an FAQ of 3 to 5 entries; `schema-markup`: FAQ only for real, visible questions | Use summaries, definitions, lists, tables and FAQs where the query intent calls for them; no fixed counts and no score cut-off | The counts and cut-off are unmeasured; forced FAQs add filler and risk misleading FAQ markup |
| Keyword targeting | `seo-aeo-content-quality-auditor`: check keyword density | `seo-audit`: natural keyword usage that satisfies intent | Check that the page covers the intent and the terms searchers use, and flag stuffing; set no density target | No density target is supported by evidence in any member; intent coverage is checkable by reading the page |

Removed while merging: `geo-fundamentals`' retrieval-factor weights (semantic relevance about 40% and so on) and its claim that one engine has the highest citation rate, both unmeasured; `geo-fundamentals`' table of AI crawler user-agent names, which was not verified this session (check each vendor's current crawler documentation instead); `seo-audit`'s deduction points, confidence multipliers and "expected score recovery range"; `seo-aeo-content-quality-auditor`'s projected scores after fixes. `indexing-issue-auditor` was a member until the licence ledger moved it to needs-review on 2026-11-30; it is now a reference only and all text taken from it was removed. Core Web Vitals thresholds were kept after checking them against web.dev/articles/vitals (fetched 2026-11-30, HTTP 200).

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Static check of HTML/JSX/TSX pages for titles, meta, Open Graph, headings and alt text | `skills/2. Business/Marketing/seo-fundamentals/scripts/seo_checker.py` | script (read before running; untrusted) |
| Static check of public pages for AI-citation signals (structured data, author, dates, FAQ) | `skills/3. Data-AI/LLM-NLP/geo-fundamentals/scripts/geo_checker.py` | script (read before running; untrusted) |
| Programmatic pages at scale | `skills/3. Data-AI/Other/programmatic-seo/SKILL.md` | manual |
| Local SEO for professional services | `skills/2. Business/Marketing/local-legal-seo-audit/SKILL.md` | manual |
| HTML metadata fixes (titles, canonicals, Open Graph, robots) | `skills/3. Data-AI/Machine Learning/fixing-metadata/SKILL.md` | manual |
| Page conversion review | `skills/5. General/Other/page-cro/SKILL.md` | manual |
| A/B test set-up | `skills/8. Testing/Unit-QA/ab-test-setup/SKILL.md` | manual |
| Every other skill in this domain | `skills/0. Domains/agnostic/marketing-seo-and-content/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds attributions only.

| Skill | Repo Path | Source | Licence | Role |
|---|---|---|---|---|
| `seo-audit` | `skills/2. Business/Marketing/seo-audit` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `seo-fundamentals` | `skills/2. Business/Marketing/seo-fundamentals` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `geo-fundamentals` | `skills/3. Data-AI/LLM-NLP/geo-fundamentals` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `seo-forensic-incident-response` | `skills/7. Security/Forensic/seo-forensic-incident-response` | original | CC BY 4.0, kazaxlabs/curated-skills | merged |
| `schema-markup` | `skills/3. Data-AI/Other/schema-markup` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `seo-aeo-content-quality-auditor` | `skills/7. Security/Forensic/seo-aeo-content-quality-auditor` | community; part of mrprewsh/seo-aeo-engine | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
