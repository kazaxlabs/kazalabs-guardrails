---
name: observability-and-incidents
description: "Design monitoring, logging and tracing; define SLIs, SLOs, error budgets and burn-rate alerts; run a production incident from triage to recovery; write runbooks, on-call handoffs and blameless postmortems. Use when the user mentions observability, metrics, Prometheus, Grafana, OpenTelemetry, Jaeger, Tempo, alerts, SLOs, an outage, an incident, on-call, a runbook or a postmortem. Do not use for debugging a single bug with no production incident, or for CI/CD and cloud provisioning."
kind: domain-merged
purpose: ship-and-operate
stack: agnostic
license: "CC-BY-4.0"
source: curated-consolidation
merged_from_count: 7
---

# Observability and Incidents

Two connected loops. Build: decide what users need to be true, measure it as SLIs, set SLOs, alert on error-budget burn, and correlate metrics, logs and traces. Respond: when an alert fires, triage, take command, mitigate, find the cause, recover, hand off, and write a blameless postmortem whose actions feed back into the build loop. Merged from seven skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Designing or reviewing monitoring, logging, tracing or dashboards for a service.
- Defining SLIs, SLOs, error budgets, an error-budget policy or burn-rate alerts.
- An outage or degradation is in progress, or alerts are firing.
- Writing or updating a runbook, an on-call handoff or a postmortem.

**Do not use when:**
- One bug needs a root cause and nothing is on fire: use `debug-and-diagnose`.
- The work is building pipelines, containers or deploys (devops domain) or provisioning cloud resources (cloud domain).
- The task is LLM-call tracing with a dedicated tool: see `langfuse` in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Start from user journeys, not from available metrics.** Pick the services and journeys users depend on, then decide which signals show they work.
2. **Alert on symptoms users feel, tied to SLOs.** Every page must be actionable and link to a runbook; cause-level metrics belong on dashboards.
3. **An SLO is never 100%.** The error budget (1 minus the target) is what makes reliability trade-offs explicit.
4. **Correlate the three signals.** Put the trace ID in every log line and propagate context across every service boundary, so one request can be followed end to end.
5. **No secrets or personal data in telemetry.** Use pseudonymous identifiers in spans, labels and logs; redact before shipping.
6. **Mitigate first, fix second.** During an incident, restore service with the safest reversible action (rollback, feature flag, traffic shift, scale) before the root cause is known; the permanent fix waits for a confirmed cause.
7. **One incident commander.** One person decides; others investigate or communicate.
8. **Write it down as it happens.** A timestamped timeline and the reason for each decision are the raw material of the postmortem.
9. **Blameless means systems, not people.** Ask what conditions allowed the failure, never who caused it.
10. **No invented targets.** Severity response times, SLO targets, sampling rates and update cadences come from the team's agreed policy or from measured data, not from defaults in a template. When none exists, propose one and label it a proposal.

## Standard Workflow

### A. Build observability

**A1. Map what matters.** List critical services, user journeys, dependencies and any contractual SLAs.
*Exit:* a written list of journeys with an owner for each.

**A2. Define SLIs as good events over valid events.** Availability: successful requests / all requests. Latency: requests under a stated threshold / all requests. Durability or correctness where relevant. Write each as a query (for example PromQL `sum(rate(http_requests_total{status!~"5.."}[W])) / sum(rate(http_requests_total[W]))`) and record it with recording rules.
*Exit:* each SLI runs against real data and returns a value.

**A3. Set SLOs and an error-budget policy.** Base the target on current measured performance, user expectations and the cost of reliability, and agree it with stakeholders. Write the policy: what changes (risky releases, feature freeze) as the remaining budget falls. Remember SLA (contract) sits above SLO (internal target), which sits above SLI (measurement).
*Exit:* targets and policy recorded with who agreed them.

**A4. Alert on burn rate, over two windows.** Burn rate = observed error rate / (1 − SLO). Choose the share of budget you accept losing before a page; the threshold is that share × the SLO window ÷ the alert window. Pair a long window with a short one (both must exceed the threshold) so alerts fire fast and clear fast. Use a fast-burn page and a slow-burn ticket.
*Exit:* thresholds computed for the team's own SLO window, and each alert tested by replaying or simulating an error spike.

**A5. Instrument and correlate.** Prefer OpenTelemetry for traces, metrics and logs, exported to the chosen backends (Jaeger or Tempo for traces, Prometheus for metrics, Loki, ELK or similar for logs). Propagate W3C `traceparent` headers; use structured logs carrying `trace_id`; name spans consistently; record exceptions on spans. Choose a sampling strategy (probabilistic, parent-based, rate-limited or tail-based) and measure its overhead and cost rather than assuming them.
*Exit:* one request can be followed from entry to database across traces and logs.

**A6. Dashboards and review.** One SLO dashboard per service (compliance, budget remaining, SLI trend, burn rate); separate operational dashboards for causes. Review SLOs on a recurring schedule and after major incidents; tune or delete noisy alerts.
*Exit:* every alert has an owner, a runbook link and a recent firing it was useful for, or it is removed.

### B. Respond to an incident

**B1. Triage.** Assess user impact, business impact, blast radius and external factors; assign a severity from the team's own scale; check SLO burn.
*Exit:* severity declared and announced.

**B2. Take command.** Name the incident commander, a communications lead and a technical lead; open the incident channel and the timeline document.
*Exit:* roles named in the channel.

**B3. Mitigate.** Check recent deployments, config and infrastructure changes first; roll back a suspect change; disable flags; shed or reroute traffic; open circuit breakers on slow dependencies; scale if capacity-bound. Follow the runbook when one exists.
*Exit:* user impact is stopped or reduced, confirmed by the SLIs.

**B4. Investigate.** Use traces, metric correlation, logs and the change timeline; check for cascading failures (retry storms, connection-pool exhaustion, thundering herds) and dependency health.
*Exit:* a confirmed cause with evidence, or a stated list of what was ruled out.

**B5. Fix and recover.** Apply the minimal fix with a rollback path, roll it out in stages while watching SLIs, and validate dependencies and capacity headroom.
*Exit:* SLIs back within target and the fix verified on real traffic.

**B6. Communicate throughout.** Internal updates on the agreed cadence; status page and support briefing for external impact; regulatory notification when a framework requires it. Log every communication.
*Exit:* resolution announced to everyone who was told about the incident.

**B7. Hand off and follow up.** If the incident outlasts a shift, hand off (Situational Patterns). Hold a blameless postmortem for incidents that meet the team's trigger (severity, customer impact, data loss, security, near-misses, novel failures).
*Exit:* postmortem published with owned, dated action items that are tracked to completion.

## Situational Patterns

| Situation | First technique | Notes |
|---|---|---|
| New service with no telemetry | OpenTelemetry auto-instrumentation, then one availability and one latency SLI | Add custom spans at business boundaries afterwards |
| Too many alerts | List alerts by firings and actions taken; delete or downgrade those never acted on | Move cause-level alerts to dashboards |
| Latency spike | Find slow traces, compare their spans with normal ones, check database connections and slow queries, then external dependency latency | Circuit-break a slow dependency |
| Service completely down | Pod or process status, crash logs, last deploy; roll back if a recent deploy is suspect | Verify recovery with the SLI, not with "pods running" |
| Partial errors | Group by error type, endpoint and version in the error tracker | Often one bad release or one bad dependency |
| No traces appear | Check collector endpoint, network path, sampler config and exporter errors in application logs | |
| Shift change during an incident | Written handoff (active incidents, investigations, recent changes, known issues and workarounds, upcoming events, escalation contacts), then a live sync | Incoming engineer confirms paging works before the outgoing one leaves |
| Writing a runbook | Overview and impact, detection (alerts, dashboards), triage, mitigation steps with exact commands, investigation, resolution, verification and rollback, communication templates, escalation | Update after every incident that used it; test it in game days |
| Writing a postmortem | Summary, UTC timeline, root cause and contributing factors (five whys or a causal diagram), detection and response (what worked, what did not), impact, lessons (including where you got lucky), action items | Start within days while memory is fresh; no names attached to mistakes |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Severity response times | `incident-responder`: SEV-1 acknowledged within minutes and resolved within an hour, with fixed times for each level | `incident-runbook-templates`: a different set of response times per level | Use the team's own severity policy; if none exists, propose one and label it a proposal | The two members give different figures with no stated basis; a template number is not a commitment |
| Synchronous or async handoff | `on-call-handoff-patterns` best practices: keep handoffs synchronous, async loses context | `on-call-handoff-patterns` template 2: an async quick-handoff format | Always write the handoff; add a live sync whenever an incident or investigation is open; async alone only for a quiet shift | Writing preserves detail; the call catches what writing misses when stakes are high |
| Identifiers in telemetry | `distributed-tracing`: tag spans with `user_id` and `request_id` | `observability-engineer`: avoid logging sensitive data | Request and trace IDs freely; user identifiers only as pseudonymous IDs; never names, emails or secrets | Correlation needs a stable key, not personal data, and telemetry stores often have wide access |
| Fix speed against root cause | `incident-responder`: minimal viable fix, fastest path to restoration | `postmortem-writing`: root cause analysis with five whys before action items | Mitigate with reversible actions immediately; make the permanent change only after the cause is confirmed | Restoring users cannot wait for analysis, but an unconfirmed permanent fix hides the real fault |
| When to write a postmortem | `postmortem-writing` triggers: high-severity or long customer-facing incidents | `postmortem-writing` don'ts: do not skip small incidents, they reveal patterns | Full postmortem at the team's trigger; a short written review for smaller incidents and near-misses, reviewed together periodically | Small incidents show patterns; a full document for each would become busywork |

Removed while merging: fixed severity response and resolution times (`incident-responder`, `incident-runbook-templates`), a fixed status-update interval (`incident-responder`), fixed shift-overlap minutes (`on-call-handoff-patterns`), the production sampling range and tracing CPU-overhead figure (`distributed-tracing`), and the postmortem trigger duration and day-by-day schedule (`postmortem-writing`), all unmeasured. `slo-implementation`'s burn-rate thresholds were replaced by the formula in A4, because the thresholds matched a different SLO window from the 28-day window its own rules use. `slo-implementation`, `distributed-tracing` and `incident-responder` point to `references/` and `resources/` files that do not exist in their folders.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| SLI recording rules, burn-rate alert rules, SLO dashboard layout | `skills/6. Infrastructure/Other/slo-implementation/SKILL.md` | manual |
| Extended SLO framework and review agenda | `skills/6. Infrastructure/DevOps/observability-monitoring-slo-implement/resources/implementation-playbook.md` | manual |
| Jaeger, Tempo and OpenTelemetry set-up in Python, Node.js and Go | `skills/6. Infrastructure/DevOps/distributed-tracing/SKILL.md` | manual |
| Prometheus scrape config and recording rules | `skills/6. Infrastructure/Observability/prometheus-configuration/SKILL.md` | manual |
| Grafana dashboard patterns | `skills/6. Infrastructure/Observability/grafana-dashboards/SKILL.md` | manual |
| Monitoring stack set-up playbook | `skills/6. Infrastructure/DevOps/observability-monitoring-monitor-setup/resources/implementation-playbook.md` | manual |
| Error tracking set-up playbook | `skills/6. Infrastructure/DevOps/error-diagnostics-error-trace/resources/implementation-playbook.md` | manual |
| Outage, latency and partial-failure runbook templates | `skills/7. Security/Forensic/incident-runbook-templates/SKILL.md` | template |
| Standard postmortem and five-whys templates | `skills/7. Security/Forensic/postmortem-writing/SKILL.md` | template |
| Shift handoff templates and pre-shift checklist | `skills/7. Security/Forensic/on-call-handoff-patterns/SKILL.md` | template |
| Incident severity, command roles and communication plan | `skills/7. Security/Forensic/incident-responder/SKILL.md` | manual |

All other assigned skills are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No member is MIT, Apache-2.0 or BSD, so `NOTICE.md` holds no licence text.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `observability-engineer` | `skills/7. Security/Forensic/observability-engineer` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `slo-implementation` | `skills/6. Infrastructure/Other/slo-implementation` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `distributed-tracing` | `skills/6. Infrastructure/DevOps/distributed-tracing` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `incident-responder` | `skills/7. Security/Forensic/incident-responder` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `incident-runbook-templates` | `skills/7. Security/Forensic/incident-runbook-templates` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `postmortem-writing` | `skills/7. Security/Forensic/postmortem-writing` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `on-call-handoff-patterns` | `skills/7. Security/Forensic/on-call-handoff-patterns` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
