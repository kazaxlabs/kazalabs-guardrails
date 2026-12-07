---
name: business-strategy-and-analysis
description: "Size a market (TAM, SAM, SOM), build a startup financial model, work out unit economics and runway, design pricing and packaging, or map competitors, positioning and durable advantage. Use when the user asks how big a market is, what to charge, whether the numbers work, or who the competitors are. Do not use for marketing campaigns, ad copy or SEO, product requirements or roadmaps, equity research on listed stocks, or accounting and tax work."
kind: domain-merged
purpose: plan-and-discover
stack: agnostic
license: "CC-BY-4.0"
source: curated-consolidation
merged_from_count: 6
---

# Business Strategy and Analysis

One discipline for business analysis: define the question, gather sourced inputs, calculate in the open, test the result against a second method, and state what would change the answer. Merged from six strategy, market and finance skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Estimating a market's size or a segment's opportunity.
- Building or reviewing a revenue, cost, cash-flow or fundraising model.
- Calculating unit economics (CAC, LTV, payback, burn, runway, burn multiple).
- Choosing a value metric, tiers and price levels, or planning a price change.
- Mapping competitors, positioning, differentiation and durable advantage.

**Do not use when:**
- The work is campaign, content, ad or SEO execution (marketing domain).
- The task is product requirements, a PRD, a roadmap or backlog (product-discovery domain).
- The analysis is of a listed company's stock (`xvary-stock-research` in `REFERENCES.md`).
- The work is bookkeeping, statutory accounts, tax or legal entity structuring.
- The question is org design, hiring plans or equity splits (`team-composition-analysis` in `REFERENCES.md`).
- The task is a PESTEL or SWOT audit or a Business Model Canvas: open `kotler-macro-analyzer` or `osterwalder-canvas-architect` from `REFERENCES.md` (not merged; licence needs review).

## Core Principles & Behavioural Rules

1. **Every input has a source or an assumption label.** A figure is either cited (publisher, title, date, URL fetched this session) or written as a named assumption the user can change. Nothing in between.
2. **Show the working.** For each calculation give the formula, the inputs with units, each step, and the result with units. A number without its derivation is not delivered.
3. **Triangulate.** Size or forecast with at least two independent methods and explain any gap between them before reporting either.
4. **No borrowed benchmarks.** Do not quote "healthy" ratios, typical margins, capture rates or growth targets from memory. Use a benchmark only when it was retrieved and cited this session, and say which population it describes.
5. **Conservative by default, ranges over points.** Present low, base and high cases driven by named assumptions; say which assumption moves the result most.
6. **Value sets price; cost is the floor.** Anchor pricing to what the customer gains and to the next-best alternative, never to cost plus margin.
7. **Structure before conclusions.** Fill frameworks (Five Forces, positioning map, strategy canvas) with evidence first; draw the verdict only from what was filled in.
8. **State the limits.** Every deliverable ends with its key assumptions, data gaps and what evidence would change the recommendation. Analysis is advisory, not a substitute for professional financial, legal or investment advice.

## Standard Workflow

**Phase 1: Frame the question.** Establish company stage, business model (subscription, marketplace, transactional, services, consumer), customer, geography, time horizon, the decision the analysis supports and the audience (investors, board, internal strategy). Ask for what is missing; in a non-interactive session proceed on stated assumptions.
*Exit:* a one-paragraph brief naming the decision, the audience and the assumptions taken.

**Phase 2: Gather inputs.** Collect the user's own data first (pricing, customers, pipeline, cohorts, costs), then external data: government statistics, public filings, industry reports, competitor pages and reviews, customer interviews. Record each source with date. Mark unverifiable figures as assumptions.
*Exit:* an input table: item, value, unit, source or "assumption", date.

**Phase 3: Analyse.** Run the method that fits the question (Situational Patterns). Show formulas and steps. Keep every assumption in one table so it can be changed in one place.
*Exit:* results with their working, in units, for each method used.

**Phase 4: Validate.** Cross-check with a second method (top-down against bottom-up; model revenue against SOM; price against the next-best alternative; positioning gaps against customer evidence). Compare against cited comparables where they exist. Run sensitivity on the two or three assumptions that move the result most.
*Exit:* a short note on how the methods agree, why they differ, and which assumption dominates.

**Phase 5: Recommend and report.** Lead with the answer, then the supporting tables, then assumptions, risks and next steps. For investors, lead with the bottom-up case and show the reconciliation; for strategy, focus on segments, sequencing and resources.
*Exit:* the report contains the answer, the working, the sources list, the assumption table and the limits.

## Situational Patterns

| Situation | Method | Watch for |
|---|---|---|
| Established market with published research | **Top-down:** total category → geographic share → segment share → SAM; SOM from a capture rate justified by competitor shares or the user's own funnel | Reports define categories differently; state which definition is used |
| Niche or B2B market | **Bottom-up:** Σ(segment customer count × annual revenue per customer) = TAM; SAM = servable segments; SOM = realistic penetration from sales capacity and win rate | Customer counts need a named database or census source |
| New category with no market data | **Value theory:** problem cost per customer × share solved = value; price = share of value the buyer will pay (from interviews or WTP research); × customer count | Label the willingness-to-pay share as an assumption unless researched |
| Market-type templates | SaaS: companies × ACV, plus expansion. Marketplace: category GMV × take rate. Consumer: users × ARPU × purchase frequency. B2B services: companies × deal size × deals per year | Keep TAM, SAM and SOM distinct; never present TAM as addressable |
| Financial model | Cohort revenue: MRR = Σ(cohort size × retention at age × ARPU); costs split COGS, S&M, R&D, G&A and fixed vs variable; headcount by role with fully loaded cost; monthly cash flow with payment timing; monthly detail for the first two years, then quarterly or annual | Revenue is not cash: model collection terms; hiring and ramp take time |
| Unit economics | CAC = S&M spend ÷ new customers; LTV = ARPU × gross margin × (1 ÷ churn rate); CAC payback = CAC ÷ (ARPU × gross margin); net burn = expenses − revenue; runway = cash ÷ net burn; burn multiple = net burn ÷ net new ARR | Use consistent periods (monthly with monthly); include salaries and tools in CAC |
| Fundraising scenario | Post-money = pre-money + investment; dilution = investment ÷ post-money; size the raise to reach the next milestone with a stated buffer | The buffer is an assumption; name it |
| Pricing design | Answer the three decisions: packaging (what is in each tier), value metric (what scales with customer value), price level. Map one persona to each tier; make the middle tier the default choice; add an enterprise path for custom contracts and compliance | Test: as customers get more value, do they pay more? If not, the metric is wrong |
| Pricing research | Van Westendorp for acceptable price ranges; MaxDiff or conjoint for packaging; Gabor-Granger for a demand curve; direct WTP questions are directional only | Avoid blind A/B price tests on the same page; test on new customers, by segment or sales-led |
| Freemium or trial | Freemium: large market, network effects, clear upgrade trigger, low marginal cost. Trial: value needs setup, higher price, B2B evaluation. Reverse trials are a hybrid | |
| Price increase | Signals: strong conversion, low churn, customers paying well below value. Options: new customers only, delayed for existing, tied to added value, full restructure | Output who is affected, rollout and how impact will be measured |
| Competitive landscape | Five Forces (entrants, suppliers, buyers, substitutes, rivalry) with the evidence for each rating; competitor profiles (product, pricing, go-to-market, strengths, weaknesses, likely moves) from public sources, reviews, job posts and win/loss notes | A rating without listed evidence is removed |
| Positioning | Positioning map on the two dimensions customers weigh most; verify any white space is a real need; positioning statement: for / who / our product is / that / unlike / our product | A gap on the map can mean no demand |
| Differentiation or new space | Blue Ocean four actions: eliminate, reduce, raise, create; strategy canvas against competitors | Check the resulting cost structure, not only the value curve |
| Durable advantage | Candidates: network effects, switching costs, scale economies, brand, proprietary technology or data, regulatory licences. Keep one only if it matters to customers, is hard to copy, and you execute it better | |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Benchmarks and default rates | `market-sizing-analysis`, `startup-financial-modeling`, `startup-metrics-framework`: fixed figures for capture rates, retention curves, margins, LTV:CAC, payback and burn-multiple bands | `startup-analyst`: cite sources with publication dates, never make unsupported claims | Use a benchmark only when retrieved and cited this session, naming the population it covers; otherwise state the user's own figure as an assumption | The members' figures carry no source, date or sample; quoting them as norms would be invented precision (AGENTS.md EG-12) |
| Burn sign and runway | `startup-financial-modeling`: monthly burn = revenue − expenses, runway = cash ÷ burn | `startup-metrics-framework`: burn multiple = net burn ÷ net new ARR, treating net burn as cash spent | Define net burn = expenses − revenue (positive while losing cash); runway = cash ÷ net burn; use the same quantity in the burn multiple | Member A's formulas give a negative runway for a loss-making company; one sign convention removes the error |
| Scenario labels | `startup-financial-modeling`: conservative, base and optimistic labelled P10, P50, P90 | `startup-analyst`: conservative, base and optimistic scenarios driven by assumptions | Name scenarios by their driving assumptions; use percentile labels only when a probability distribution was actually modelled | P10/P50/P90 claim a calibrated probability the three-case method does not produce |
| Pricing anchor | `pricing-strategy`: price on customer-perceived value; cost is only a floor | `competitive-landscape`: set price position relative to competitors (premium, value, economy) | Value sets the ceiling, the next-best alternative sets the reference, cost sets the floor; competitor prices feed the next-best alternative, not the anchor | Competitor-anchored pricing copies their value metric and ignores what this product delivers |
| Five Forces scoring | `competitive-landscape`: rate each force on a 1–5 intensity scorecard | `startup-analyst`: document assumptions, validate findings and never make unsupported claims | Ratings are allowed only with the evidence for each listed beside it | An unexplained score is an opinion presented as a measurement |

Removed while merging: unsourced figures in `market-sizing-analysis` (capture-rate band, willingness-to-pay share, method-agreement tolerance, minimum-TAM and maximum-SOM red flags), `startup-financial-modeling` (retention curve, headcount mix, salary loading factor, expense buffer, margin and payback norms, sensitivity ranges, hiring and attrition durations, example projections) and `startup-metrics-framework` (growth targets, LTV:CAC, payback, burn-multiple bands, runway target); `pricing-strategy`'s enterprise ARR threshold; `competitive-landscape`'s example "increases conversion by 40%" and fixed copy-time test; `startup-analyst`'s links to plugin commands and to a `resources/implementation-playbook.md` that does not exist in its folder; every member's "related skills" list naming skills outside this library.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Step-by-step worksheets for each sizing method | `skills/2. Business/Strategy/market-sizing-analysis/references/methodology-deep-dive.md` | manual |
| Where to find market data | `skills/2. Business/Strategy/market-sizing-analysis/references/data-sources.md` | manual |
| Sizing templates by market type | `skills/2. Business/Strategy/market-sizing-analysis/references/industry-templates.md` | manual |
| Worked sizing examples (SaaS, marketplace, value theory) | `skills/2. Business/Strategy/market-sizing-analysis/examples` | examples |
| Financial model templates by business model | `skills/2. Business/Strategy/startup-financial-modeling/references/model-templates.md` | manual |
| CAC, LTV, payback and efficiency in depth | `skills/2. Business/Strategy/startup-financial-modeling/references/unit-economics.md` | manual |
| Funding rounds and dilution | `skills/2. Business/Strategy/startup-financial-modeling/references/fundraising-scenarios.md` | manual |
| Worked models and scenario analysis | `skills/2. Business/Strategy/startup-financial-modeling/examples` | examples |
| Five Forces, Blue Ocean, positioning and competitor profiles in full | `skills/2. Business/Strategy/competitive-landscape/resources/implementation-playbook.md` | manual |
| Metrics by business model (SaaS, marketplace, consumer, B2B) | `skills/2. Business/Strategy/startup-metrics-framework/resources/implementation-playbook.md` | manual |

Benchmark figures inside these files are unsourced; apply principle 4 before quoting any of them. Every other assigned skill is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: text condensed, rules merged across members, unsourced figures removed, formulas corrected where they conflicted.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `startup-analyst` | `skills/2. Business/Strategy/startup-analyst` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `market-sizing-analysis` | `skills/2. Business/Strategy/market-sizing-analysis` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `startup-financial-modeling` | `skills/2. Business/Strategy/startup-financial-modeling` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `startup-metrics-framework` | `skills/2. Business/Strategy/startup-metrics-framework` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `competitive-landscape` | `skills/2. Business/Strategy/competitive-landscape` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `pricing-strategy` | `skills/2. Business/Sales/pricing-strategy` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
