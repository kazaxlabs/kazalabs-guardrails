---
name: web-frontend-and-ui
description: "Use this skill whenever the user asks to build, style, restyle, review, audit for WCAG accessibility, or fix rendering performance on any browser UI: React, Next.js, Vue, Svelte, Astro or HTML/CSS components, pages, layouts, forms, modals, design tokens/themes, design systems, loading/error/empty async states, CSS/UI motion, responsiveness, or keystroke lag and re-render churn. Load it before writing markup, styles, UI review feedback, or performance advice—even for a single inline JSX/HTML snippet or when the fix looks obvious: it supplies the token-first styling rules, all-four-states async pattern, WCAG 2.2 AA checklist, composition guidelines, and measure-first profiling workflow. Do not use for 3D scenes, Three.js or WebGL shaders, native mobile apps (SwiftUI, Android, React Native, Flutter), backend APIs or database logic with no UI change, SEO audits, or copywriting without UI code."
kind: domain-merged
purpose: build-and-integrate
stack: web-frontend
license: "CC-BY-4.0 AND Apache-2.0"
source: curated-consolidation
merged_from_count: 7
---

# Web Frontend and UI

One path from intent to shipped interface: read the project's existing system, fix a design direction, build components with every state handled, make them accessible, then measure before optimising. Merged from seven front-end and UI design skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Building or changing a component, page, layout, form or flow in a web app (React, Next.js, Vue, Svelte, Astro or plain HTML/CSS).
- Setting up or extending design tokens, a theme, or a component library.
- Handling async UI: loading, error, empty and success states, optimistic updates, form submission.
- Reviewing a UI for hierarchy, accessibility, interaction feedback or responsiveness.
- A component or page is slow to render, load or respond.

**Do not use when:**
- The work is a 3D scene, shader or WebGL canvas (domain `3d-graphics-and-media`).
- The target is a native iOS, Android, React Native or Flutter app (mobile domains).
- The task is a server API, database or auth flow with no UI change.
- The task is landing-page copy or conversion strategy without implementation (marketing domain).
- A framework-specific manual is what is needed (Angular, SvelteKit, Astro, Electron, browser extensions, PWAs): open it from `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Read the existing system first.** Find the project's framework and version, styling approach, tokens, component library and data layer before writing code. Match them; a second system next to the first is a defect.
2. **Tokens, not literals.** Colours, spacing, type scale, radii, shadows and durations come from named tokens in three tiers: primitive (raw values), semantic (role: `surface.canvas`, `text.muted`), component (`button.primary.bg`). No hard-coded hex values or pixel sizes in components.
3. **Every async boundary has all its states.** Loading, error with a recovery action, empty with a next step, and success. Never swallow an error; never leave a list without an empty state.
4. **Accessible by default.** Semantic HTML first, ARIA only to fill gaps. Visible focus, full keyboard operation, labelled inputs, text alternatives, colour never the only signal, `prefers-reduced-motion` honoured.
5. **One stated design direction.** Name the intent (purpose, tone, the one element that makes it recognisable) before styling. Every flourish serves it; decoration without intent is removed.
6. **Composition over configuration.** Small single-purpose components; props down, events up; compound components or slots instead of boolean-flag sprawl.
7. **Measure before optimising.** Profile the interaction, change one thing, profile again. Memoisation, splitting and virtualisation are fixes for measured costs, not defaults.
8. **No invented numbers.** Do not report scores, speed-ups or "conversion" effects that were not measured; state the tool and configuration for any figure given.

## Standard Workflow

**Phase 1: Context.** Read the package manifest, the styling setup (Tailwind config or `@theme`, CSS variables, CSS-in-JS theme), the component folder and one existing feature end to end. Note the data-fetching library and whether it uses Suspense.
*Exit:* a short note naming framework and version, styling system, token source, component library, data layer and any house rules found.

**Phase 2: Direction.** State purpose (what action the screen enables), audience, tone (at most two directions blended), and the differentiation anchor. For an existing product, the direction is the current system; say so. Ask the user only when purpose or audience is unknown.
*Exit:* a design-direction summary of a few lines, plus a token snapshot: fonts, colour roles, spacing rhythm, motion approach.

**Phase 3: Structure.** Sketch the component tree and where state lives: local state for local concerns, lifted or context state for shared UI, a server-state library for remote data, URL for shareable view state. Place domain code in a feature folder with its own API module; keep shared primitives separate. Lazy-load heavy routes, editors, charts and large dialogs.
*Exit:* a component list with each one's props, owned state and data source.

**Phase 4: Build.** Write working code, not mock-ups. For each component, in order: types and props, hooks, derived values, handlers, render. Implement all four async states (see Situational Patterns). Disable triggers and show progress during submissions. Use the spacing scale for every gap; keep hover effects to colour, opacity or shadow so layout does not shift.
*Exit:* the feature renders in the dev server with real or realistic data, and each state can be triggered.

**Phase 5: Accessibility and responsiveness.** Check: keyboard-only pass through the flow (tab order matches visual order, Escape closes overlays, focus moves into and back out of dialogs); text contrast at least 4.5:1, large text 3:1 (WCAG 2.2 SC 1.4.3, level AA); pointer targets at least 24 by 24 CSS pixels (SC 2.5.8, AA), 44 by 44 for primary touch controls (SC 2.5.5, AAA); labels on every input; alt text on meaningful images; no horizontal scroll at small widths; both light and dark themes if the product has them.
*Exit:* each check run and its result stated; failures fixed or listed.

**Phase 6: Performance.** Only if a cost is suspected or required: record a baseline (browser performance panel, React DevTools Profiler, Lighthouse or bundle analyser), find the cause (request waterfall, oversized bundle, re-render churn, long list, layout thrash), apply one fix, re-measure.
*Exit:* before and after measurements with the tool named, or a stated reason the phase was skipped.

**Phase 7: Hand-off.** Remove dead styles and unused animations. Report: direction summary, files changed, states covered, accessibility checks and results, measurements if any, and open items.
*Exit:* the report lists every check as run or not run.

## Situational Patterns

| Situation | Do this | Notes |
|---|---|---|
| Remote data in a component | Order: error (with retry) → loading with no data yet → empty → data | Never show a spinner over cached data on refetch; reserve the content's space to avoid layout shift |
| Suspense-capable data layer | Suspense boundary at feature level with a skeleton of the content's shape, plus an error boundary with retry | See Conflicts row 1 |
| Skeleton or spinner | Skeleton for known content shape (lists, cards, first load); spinner for unknown shape, button submits, inline actions | |
| Error placement | Field-level inline → toast for retryable actions → banner when the page is still usable → full screen when nothing works | Every error message says what happened and offers the recovery action |
| Empty collection | Icon, one sentence of context, primary action (create, clear filters, seed demo data) | Search with no results differs from "nothing yet" |
| Form submission | Validate, disable the submit while pending, show progress, surface server errors next to the field or in a toast | Optimistic update only when rollback is implemented |
| Destructive action | Prefer immediate action with undo (soft delete) over a confirm dialog when the action is reversible | Irreversible actions still need explicit confirmation |
| New design system | Primitive → semantic → component tokens; expose them as CSS variables; build headless or primitive-based components on top | Tailwind v4 `@theme`, Radix and shadcn manuals in the reference layer |
| Expressive surface (landing, portfolio, campaign) | Commit to one dominant colour, one accent, one neutral scale; one display and one body font; one strong entrance sequence | Avoid unmodified template layouts |
| Dense product UI (dashboard, admin) | Neutral substrate, one semantic accent per signal, hairline dividers, high information density, at most a handful of primary actions per view | Restraint over decoration |
| Motion | CSS transitions on `transform` and `opacity` for micro-interactions; a motion library only for orchestration (exit, layout, gesture) | Respect `prefers-reduced-motion`; motion must communicate state or spatial origin |
| Long list or table | Virtualise; stable keys (not index when order changes) | Measure first |
| Re-render churn | Move fast-changing state (timers, input, scroll) into the smallest child; stabilise props passed to memoised children | `react-component-performance` examples in the reference layer |
| Request waterfalls / bundle size | Start independent requests in parallel; dynamic-import heavy, rarely used modules; avoid barrel imports in hot paths | Rule catalogue in `react-best-practices` |
| Choosing a palette, font pairing or style | Query the bundled design dataset, then adapt the result to the project's tokens | `ui-ux-pro-max` search script; read the script before running it |
| UI review of existing screens | Observe → diagnose against hierarchy, contrast, target size, state completeness, affordance, motion, density → prescribe token-level fixes → re-check | Output findings as `file:line` with the fix |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Loading state rendering | `frontend-dev-guidelines`: Suspense only; never return early loaders or use `isLoading` | `react-ui-patterns`: early-return order error → loading-without-data → empty → data | Use Suspense boundaries when the project's data layer supports them; otherwise use the early-return order. In both cases reserve the content's space with a shape-matched skeleton | Both are guarding against the same faults (layout shift, flashing spinners); the Suspense mandate is tied to that member's TanStack Query stack |
| Accessibility target | `product-design`: WCAG 2.2 AAA by default, 7:1 body text, 44×44 targets | `ui-ux-pro-max`: 4.5:1 minimum contrast, 44×44 touch targets | Level AA is the floor: 4.5:1 text, 3:1 large text, 24×24 CSS px targets; use 44×44 for primary touch controls and 7:1 for long reading where the palette allows; full AAA only when the project requires it | WCAG 2.2 (w3.org/TR/WCAG22, fetched 2026-11-30): SC 1.4.3 and 2.5.8 are AA, SC 1.4.6 (7:1) and 2.5.5 (44×44) are AAA |
| Default fonts | `frontend-design`: Inter, Roboto and system fonts are an immediate failure | `product-design`: pair Montserrat or Inter with a monospace for figures | The project's brand tokens win. On expressive surfaces choose a deliberate display and body pairing; in dense product UI a neutral sans such as Inter is acceptable | The anti-default rule targets generic marketing pages; tools need legibility and consistency more than novelty |
| Tailwind and shadcn defaults | `ui-ux-pro-max`: default stack is HTML + Tailwind; shadcn guidance included | `frontend-design`: default Tailwind/shadcn layouts are an immediate failure | Use the project's stack; Tailwind or shadcn are fine as tools. What fails is shipping their template layout and palette unchanged | The defect is generic output, not the library |
| Memoisation by default | `frontend-dev-guidelines`: `useCallback` for passed handlers and `useMemo` for derivations as standard | `cc-skill-frontend-patterns`: memoise expensive computations and pure components | Memoise when a profile shows the cost, or when a memoised child needs stable props; otherwise write plain code | Memoisation has its own cost and adds dependency-array bugs; measure first (principle 7) |
| Motion approach | `frontend-design`: CSS first, Framer Motion only when justified, sparse high-impact motion | `cc-skill-frontend-patterns`: Framer Motion components for entrance and list animation | CSS transitions first; reach for a motion library for exit, layout or gesture orchestration | Fewer dependencies and less JS for the common case; the library earns its weight only for what CSS cannot do |

Removed while merging: `frontend-design`'s DFII score and `frontend-dev-guidelines`' FFCI score (invented 1–5 scales and thresholds with no basis); `ui-ux-pro-max`'s catalogue counts and its Python install steps; `frontend-design`'s "remembered 24 hours later" test; `product-design`'s second-by-second onboarding timings, fixed undo and opacity values, and slash commands that do not exist; version-pinned capability lists in `frontend-developer`; every member's "integration with other skills" list naming skills outside this library; `frontend-dev-guidelines`' MUI v7, TanStack Router and import-alias mandates (house style of one project; follow them only where that project's stack is in use).

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Component structure, lazy loading, Suspense patterns | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/component-patterns.md` | manual |
| Data fetching with a feature API layer | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/data-fetching.md` | manual |
| Loading and error states without layout shift | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/loading-and-error-states.md` | manual |
| Feature-folder layout | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/file-organization.md` | manual |
| Styling with a typed theme | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/styling-guide.md` | manual |
| Front-end performance defaults | `skills/3. Data-AI/Other/frontend-dev-guidelines/resources/performance.md` | manual |
| Search styles, palettes, font pairings, UX rules by stack | `skills/4. Development/Mobile/ui-ux-pro-max/scripts/search.py` | script |
| The dataset behind that search | `skills/4. Development/Mobile/ui-ux-pro-max/data` | data |
| React and Next.js performance rule catalogue (read, not merged) | `skills/3. Data-AI/Other/react-best-practices/rules` | manual |
| Re-render fixes with before and after code | `skills/4. Development/Frontend/react-component-performance/references/examples.md` | manual |
| Review against the Web Interface Guidelines | `skills/7. Security/Compliance/web-design-guidelines/SKILL.md` | manual |
| Tailwind v4 CSS-first tokens | `skills/1. Architecture/Patterns/tailwind-patterns/SKILL.md` | manual |
| Headless primitives with Radix | `skills/1. Architecture/Patterns/radix-ui-design-system/SKILL.md` | manual |
| Core Web Vitals and loading performance | `skills/5. General/Other/web-performance-optimization/SKILL.md` | manual |

Every other assigned skill, including framework manuals, is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and Apache-2.0 for the parts derived from `frontend-design`, whose licence text is in `NOTICE.md` in this folder. Changes: text condensed, rules merged across members, scoring formulas and unmeasured figures removed.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `product-design` | `skills/2. Business/Other/product-design` | curated; author kazaxlabs | CC BY 4.0, kazaxlabs/curated-skills | merged |
| `frontend-design` | `skills/4. Development/Frontend/frontend-design` | community | Apache-2.0, community (LICENSE.txt in skill folder) | merged |
| `ui-ux-pro-max` | `skills/4. Development/Mobile/ui-ux-pro-max` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `frontend-developer` | `skills/4. Development/Frontend/frontend-developer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `frontend-dev-guidelines` | `skills/3. Data-AI/Other/frontend-dev-guidelines` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `react-ui-patterns` | `skills/3. Data-AI/Other/react-ui-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `cc-skill-frontend-patterns` | `skills/4. Development/Frontend/cc-skill-frontend-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
