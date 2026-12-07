---
name: sales-and-customers
description: "Write outreach and follow-up sequences, proposals and sales scripts, handle the objections a buyer will raise, design onboarding that gets new customers to a first win, and set up or run customer support. Use when the user asks for cold or follow-up emails, a quote or proposal, objection handling, a pitch, customer onboarding, support workflows, ticket triage or a help-centre plan. Do not use for marketing campaigns, SEO or ads, for pricing or market analysis, or for building a chat widget or LinkedIn automation (see REFERENCES.md)."
kind: domain-merged
purpose: grow-and-communicate
stack: agnostic
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 4
---

# Sales and Customers

One path from first contact to a retained customer: research the buyer, send short honest outreach with one ask, answer the doubts that actually block the decision, get the new customer to a first win, and support them with clear resolution and escalation. Merged from four skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Drafting cold emails, follow-up sequences after a quote, proposals, case studies or sales scripts.
- A pitch, sales page or sequence keeps losing people on the same doubts.
- Customers drop off before they get value from the product or service.
- Designing or improving support: triage, routing, escalation, knowledge base, satisfaction measurement.

**Do not use when:**
- The work is a marketing campaign, SEO, ads or content strategy (marketing-seo-and-content domain).
- The work is pricing, market sizing or competitive analysis (business-strategy-and-analysis domain).
- The work is building a support chat system or automating LinkedIn: use `chat-widget` or `linkedin-cli` from REFERENCES.md.
- The question is legal compliance beyond a consent check: use the compliance-privacy-and-legal domain.

## Core Principles & Behavioural Rules

1. **Know the person before writing to them.** Establish who the recipient is, their stage of awareness and trust, and why the message matters to them now. If the offer or the first win is unclear, ask.
2. **One message, one ask.** Every email, page or step has a single clear next action.
3. **Lead with the customer's problem in their words**, not with features.
4. **Proof, not reassurance.** Back every claim with something verifiable: real work, reviews used with consent, credentials, a demo. Never fabricate a personal detail, testimonial or result.
5. **Respect the right to hesitate.** No pressure tactics, false urgency or manipulative streaks. Objection handling clarifies reality; it does not bulldoze doubt.
6. **Consent before sending.** Commercial email is regulated in many jurisdictions (Canada's CASL, for example). Check on the current official guidance that the required consent exists, include sender identification and an unsubscribe mechanism, and do not send when in doubt.
7. **Measure the business's own numbers.** Track replies, conversions, drop-off and satisfaction from its own data; quote no benchmark rate as a target.
8. **Escalate on purpose.** Automation handles routine cases; a person handles high-stakes, emotional or unresolved ones, with full context passed along.

## Standard Workflow

**Phase 1: Context.** Record the target person (role, situation, trust and awareness stage), the objective (the one action or first success), the output (sequence, proposal, objection map, onboarding flow, support process) and the constraints (category risk, compliance, ethics, channel). Pull history from the CRM or intake notes when available.
*Exit:* the four items are written down, or the missing ones are asked about.

**Phase 2: Outreach and follow-up.** Write a sequence of a few touches, each with a goal: make it easy to say yes (scope, price, validity, next step); answer the most common doubt; show one relevant proof; remind before the decision date; close the loop after it. Keep each message short and scannable, with personalisation variables and a fallback for each missing variable. Offer subject-line variants for testing, with the metric that will decide between them.
*Exit:* every touch has a goal, one call to action, and no invented detail.

**Phase 3: Objections.** List likely objections by type: practical, emotional, trust, cost, effort, identity. Rank them by how much resistance they cause, not by how easy they are to answer. Handle only as many as the stage warrants: early stage, the biggest one; mid stage, the main two or three; late stage, the final barrier. Pick a mode per objection (see Situational Patterns) and place each answer where the doubt arises in the reader's journey.
*Exit:* each handled objection has a mode, a placement and supporting evidence, and the wording passes a check for sounding patronising, coercive or defensive.

**Phase 4: Onboarding to a first win.** Define the smallest meaningful success that proves value. Remove setup steps, fields and decisions not needed for it. Keep one meaningful action for the customer to take themselves, so they own the result. Attach the next use to a stable cue in their routine, then reflect their progress back to them. Prove value before introducing habits or routines.
*Exit:* the flow names the first win, every remaining step is needed for it, and nothing relies on pressure.

**Phase 5: Support and retention.** Listen and restate the issue, check the customer's history, give step-by-step resolution, confirm it worked, and follow up. Route and prioritise tickets by category and urgency, with escalation rules and response targets the business sets. Turn repeated questions into knowledge-base articles and troubleshooting guides. Track satisfaction and effort from the business's own surveys, and feed patterns back to product and sales.
*Exit:* each ticket path ends in a resolution or a named escalation, and repeated issues have an owner.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Practical objection ("how does it work?") | Process clarity, demo or specs | Show, don't promise |
| Trust objection ("can I rely on you?") | Proof, transparency, credentials | Pair any reassurance with evidence |
| Cost objection | Framing, value and comparison | Be specific about what is and is not included |
| Identity objection ("not for people like me") | Autonomy-preserving language and choice | Avoid commands; high reactance risk |
| Effort objection | Reduce friction; offer support | Remove a step rather than explain it |
| Quote sent, no answer | Follow-up sequence up to the validity date, then close the loop | Ask whether to close the file or update the quote |
| User not ready (onboarding) | Shorten the path; make the first win near-effortless | Ready users can move straight to configuration |
| High-stakes product | Optimise for confidence, not streaks | Daily-use products optimise for a stable cue; occasional ones for quick re-entry |
| Surge in support volume | Status update to all affected customers, then triage by urgency | Prepared incident templates help |
| Repeated support question | Write or improve the help article; link it from replies | Measure whether contacts on that topic fall |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How many objections to answer | `sales-automator`: produce objection-handling scripts as a standard output of every sequence | `objection-preemptor`: address only the highest-risk objections; long objection lists plant new doubts | Rank objections and answer only as many as the buyer's stage warrants; keep a fuller list as internal notes for live calls | Written copy that raises unasked doubts can add resistance; a rep in a live call still needs the full list |
| How hard to push | `sales-automator`: focus on conversions, use proactively for outreach | `objection-preemptor`, `onboarding-psychologist`: respect hesitation, no pressure or compulsive engagement | Optimise for conversion only through honest claims, one clear ask and consent; no false urgency or pressure | Pressure trades a short-term conversion for trust, reactance and, for email, legal exposure |
| How much to automate | `customer-support`: automate routing, responses, follow-ups and outreach | `onboarding-psychologist`: do not over-automate the first session; keep one meaningful user action | Automate routine support and triage; in onboarding, keep one action the customer does themselves; keep a person on escalations | Ownership needs the customer's own action; routine tickets do not |

Removed while merging: `customer-support`'s unmeasured outcome claims (reduced resolution times, improved satisfaction scores) and its pointer to a `resources/implementation-playbook.md` that does not exist in its folder; the academic citations in `objection-preemptor` and `onboarding-psychologist`, which were not fetched in this session, so their mechanisms are kept as working rules without the citations; both skills' chaining lists, which name skills not checked to exist in this library; `sales-automator`'s "use proactively" trigger.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Follow-up sequence, personalisation table and proposal templates (repaired file, not upstream) | `skills/2. Business/Marketing/sales-automator/resources/implementation-playbook.md` | template |
| Objection mapping method in full | `skills/5. General/Learning/objection-preemptor/SKILL.md` | manual |
| Onboarding decision matrix in full | `skills/5. General/Learning/onboarding-psychologist/SKILL.md` | manual |
| Building a support chat widget and admin dashboard | `skills/2. Business/Sales/chat-widget/SKILL.md` | manual (reference skill) |
| LinkedIn automation through a CLI | `skills/2. Business/Sales/linkedin-cli/SKILL.md` | manual (reference skill) |

Revenue operations, sales collateral, churn and cold-email skills are also assigned to this domain but have no cleared licence; they are listed in `REFERENCES.md` in this folder, to read and never copy.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `sales-automator` | `skills/2. Business/Marketing/sales-automator` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `objection-preemptor` | `skills/5. General/Learning/objection-preemptor` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `customer-support` | `skills/3. Data-AI/Other/customer-support` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `onboarding-psychologist` | `skills/5. General/Learning/onboarding-psychologist` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
