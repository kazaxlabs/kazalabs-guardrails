---
name: mobile-apple
description: "Build, refactor or review native Apple-platform apps in Swift and SwiftUI: new screens, navigation and sheets, state and data flow, splitting large views, Swift concurrency errors (actor isolation, Sendable, MainActor), SwiftUI performance (slow rendering, janky scrolling, hangs), Liquid Glass adoption, UIKit interop, and App Store readiness. Use when the user works on an iOS, iPadOS, macOS or watchOS app, an Xcode or SwiftPM project, or asks about SwiftUI patterns. Do not use for React Native, Flutter or Android, for App Store marketing copy and ASO, or for HIG design questions without code (see REFERENCES.md)."
kind: domain-merged
purpose: build-and-integrate
stack: mobile-apple
license: "MIT AND CC-BY-4.0"
source: curated-consolidation
merged_from_count: 6
---

# Mobile Apple

One way to write SwiftUI on Apple platforms: fix the deployment target first, choose where state lives before choosing a wrapper, keep views small and stable, keep work off the main actor with structured concurrency, diagnose performance from code then from traces, and prove every change with a build. Merged from six Swift and SwiftUI skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Creating or changing SwiftUI screens, navigation, sheets, lists, forms, async loading or previews.
- Refactoring a large or tangled SwiftUI view into smaller types with explicit data flow.
- Fixing Swift concurrency diagnostics: actor isolation, `Sendable`, `@MainActor`, data races after a Swift 6 migration.
- Diagnosing slow rendering, janky scrolling, high CPU, memory growth or hangs in a SwiftUI app.
- Adopting or reviewing Liquid Glass, integrating UIKit, or checking App Store review readiness.

**Do not use when:**
- The app is React Native, Expo, Flutter or Android (mobile-cross-platform).
- The task is App Store keyword and listing optimisation (`app-store-optimization`) or release notes (`app-store-changelog`).
- The question is pure Human Interface Guidelines design with no code: open the `hig-*` skills in `REFERENCES.md`, starting with `hig-project-context`.
- The task is driving a booted simulator to debug (`ios-debugger-agent`), or packaging a SwiftPM macOS app without Xcode (`macos-spm-app-packaging`).

## Core Principles & Behavioural Rules

1. **Deployment target first.** Read the minimum OS and Swift language version before choosing an API. Prefer the newest API the target allows, gate newer ones with `#available` and a fallback, and state the minimum OS whenever a pattern depends on it.
2. **Local conventions win.** Find the nearest similar screen in the repo (`rg "NavigationStack"`, `rg "TabView\("`) and follow its patterns, formatter and file layout. Keep legacy patterns only when editing legacy files.
3. **Ownership before wrapper.** Decide which view owns each piece of state, then use the narrowest tool: `@State` for view-local values; `@Binding` when a child mutates parent-owned values; `@State` holding an `@Observable` model for a root-owned reference model (iOS 17+); pass injected observables as plain stored properties; `@Environment(Type.self)` for app-wide services. On iOS 16 or earlier: `@StateObject` at the owner, `@ObservedObject` when injected, `@EnvironmentObject` only for truly app-wide state.
4. **Model-View by default.** Views express state and orchestrate; business logic lives in services and models. Do not add a view model to mirror local state or wrap dependencies. Keep a view model that already exists, make it non-optional, and create it in the view's `init`.
5. **Small, stable views.** Extract dedicated `View` types (not piles of computed `some View` fragments) for sections with state, async work or branching. Avoid root-level `if/else` that swaps whole view trees; put conditions inside sections and modifiers. Keep non-trivial actions and side effects out of `body`.
6. **Structured concurrency.** Async work starts from `.task` or `.task(id:)` with explicit loading and error states, never from `body`. UI-bound types are `@MainActor`; heavy work runs off the main actor. Prefer value types for `Sendable`; use `@unchecked Sendable` only with a proven reason.
7. **Evidence before performance claims.** Separate code-level suspicion from trace-backed findings; do not report speed-ups that were not measured on the same capture.
8. **Accessibility is part of done:** labels and identifiers on interactive elements, Dynamic Type, VoiceOver order, reduced motion.
9. **A build is the verdict.** Every change ends with a build and the relevant tests run, output shown; previews alone are not proof.

## Standard Workflow

**Step 1: Read the project.** Find the deployment target, Swift version, strict-concurrency setting and default actor isolation (Xcode build settings or `Package.swift`), the architecture in use (MV, MVVM, UIKit coordinators), the router and sheet pattern, and one nearby screen end to end.
*Exit:* you can state the minimum OS, Swift version, concurrency mode and the local pattern you will follow.

**Step 2: Design the view before writing it.** Write down each piece of state and its owner, which dependencies come from `@Environment` (app-wide services) and which are initializer inputs (feature-local models), the route and sheet enums it adds, and its loading, empty and error states.
*Exit:* a short ownership and routing plan; no new reference model where value state suffices.

**Step 3: Implement.** Build the hierarchy from small subviews with explicit inputs (data, bindings, callbacks). Navigation: one `NavigationStack` per tab with enum routes. Sheets: `.sheet(item:)` driven by an enum or a selected model, never several booleans for mutually exclusive presentations; the sheet owns its actions and calls `dismiss()`. Async: `.task(id:)` for loads that depend on changing input, with cancellation and debounce where needed. Order view members: environment, `let`s, `@State` and stored properties, non-view computed vars, `init`, `body`, view helpers, then actions and async helpers.
*Exit:* it compiles; build before moving to the next view.

**Step 4: Previews and accessibility.** Add `#Preview`s for the main and secondary states with fixture data and mock environment values; add accessibility labels and identifiers to interactive elements.
*Exit:* previews render without crashing.

**Step 5: Verify.** Build and test with the project's own scheme: `xcodebuild -scheme <Scheme> -destination '<simulator or platform>' build test`, or `swift build && swift test` for a package. Resolve each compiler error at its source before touching call sites. For concurrency changes, confirm no new warnings and run the tests: a clean build can still race at runtime.
*Exit:* build and tests exit 0, output shown; no new warnings.

## Situational Patterns

| Situation | Do this | Notes |
|---|---|---|
| New app shell | Wire `TabView`, one `NavigationStack` per tab, an `AppTab` enum, a router path and a sheet enum at the root | `swiftui-ui-patterns` `references/app-wiring.md` |
| Deep link or external URL | Parse into a route enum and push onto the right tab's path | `references/deeplinks.md` |
| Large view to refactor | Reorder members, move actions out of `body`, extract subview types, remove root branch swapping, then check Observation usage; keep layout and behaviour unchanged unless asked | Split hard once a file runs to several hundred lines |
| Concurrency diagnostic | Capture the exact diagnostic and symbol, check language mode and default isolation, then apply the smallest safe fix | Fixes below |
| UI-bound type flagged for data races | Annotate the type or members `@MainActor` | |
| Protocol conformance on a `@MainActor` type | Isolate the conformance: `extension Foo: @MainActor SomeProtocol` | Swift 6.2+ |
| Heavy work on the main actor | Move it to a `@concurrent` async function (Swift 6.2+) or a `nonisolated` async function, or guard mutable state with an `actor` | `Task.detached` drops priority and task-locals; prefer the others |
| Global or static mutable state | Isolate to `@MainActor` or move into an actor | |
| Slow rendering or janky scroll | Code first: broad observation or environment reads, unstable `ForEach` identity, heavy work in `body`, `GeometryReader` and preference chains, main-thread image decode, wide animations | `swiftui-performance-audit` `references/code-smells.md` |
| Code review cannot explain it | Ask for a trace from the SwiftUI and Time Profiler instruments, on device, in Release, with exact repro steps; compare before and after on the same capture | `references/profiling-intake.md`, report with `references/report-template.md` |
| Liquid Glass | Native `glassEffect`, `GlassEffectContainer` for grouped elements, glass modifiers after layout and appearance modifiers, `.interactive()` only on tappable elements, `glassEffectID` with `@Namespace` for morphing, `#available` gate with a material fallback | Confirm API names against Apple's docs for the SDK in use |
| UIKit interop | Wrap with `UIViewRepresentable` or `UIViewControllerRepresentable`; host SwiftUI in UIKit with `UIHostingController` | Keep the coordinator inside the wrapper |
| Secrets and tokens | Keychain, never `UserDefaults` or source | |
| Before submission | Check review guidelines, privacy manifest and nutrition labels, App Tracking Transparency if tracking, and TestFlight builds | Release notes: `app-store-changelog` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Default architecture | `ios-developer`: MVVM with Combine, coordinator pattern, DI containers such as Swinject | `swiftui-view-refactor`, `swiftui-ui-patterns`: Model-View by default; view models only when existing or requested | Model-View for new SwiftUI code; keep MVVM where the codebase already uses it | SwiftUI's state and environment already bind views to models; an extra layer per screen adds code without adding testability that services do not already give |
| Observation wrappers | `ios-developer`: `@ObservedObject` and `@StateObject` | `swiftui-ui-patterns`, `swiftui-view-refactor`: `@Observable` held in `@State` on iOS 17+, legacy wrappers only when the target includes iOS 16 or earlier | Choose by deployment target, as in Core Principle 3 | The Observation API tracks only the properties a view reads; the legacy wrappers stay correct on older targets |
| How dependencies reach a view | `swiftui-view-refactor`: inject services and shared models through `@Environment` | `swiftui-ui-patterns`: environment for app-wide services, initializer injection for feature-local dependencies and models | `@Environment` for app-wide services and configuration; initializer inputs for feature-local models | Explicit inputs make a view's needs visible and its previews simple; the environment hides dependencies |
| Navigation | `ios-developer`: coordinator pattern | `swiftui-ui-patterns`: `NavigationStack` with enum routes and a router path per tab | Enum routes on `NavigationStack` for SwiftUI; coordinators only in UIKit code | Value-based routes make deep links and state restoration straightforward |
| Asynchrony | `ios-developer`: Combine publishers and GCD thread management | `swiftui-ui-patterns`, `swift-concurrency-expert`: async/await, `.task`, actors and `@MainActor` | Swift concurrency for new code; keep Combine or GCD only in code being preserved | Compiler-checked isolation catches data races that queues and publishers leave to review |
| Moving work off the main actor | `swift-concurrency-expert` example 1: `Task.detached` inside a `nonisolated` function | `swift-concurrency-expert` example 2: a `@concurrent` async function (Swift 6.2+) | `@concurrent` on Swift 6.2+; a `nonisolated` async function otherwise; `Task.detached` only when its loss of priority and task-local inheritance is wanted | A detached task is not cancelled with its caller and does not inherit priority or task-local values, so it is the wrong default for work a view awaits |

Removed while merging: `ios-developer`'s pointer to `resources/implementation-playbook.md` (the folder has no such file) and its fixed version labels ("iOS 18", "Xcode 16", "SwiftUI 5.0+"), replaced by "read the deployment target"; `swiftui-performance-audit`'s request for effort estimates in its output, which had no basis.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Index of SwiftUI component guides | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/components-index.md` | manual |
| App shell and dependency wiring | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/app-wiring.md` | manual |
| NavigationStack and enum routing | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/navigationstack.md` | manual |
| Enum-driven sheets | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/sheets.md` | manual |
| Deep links | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/deeplinks.md` | manual |
| `.task`, cancellation and debouncing | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/async-state.md` | manual |
| Previews with fixtures and mocks | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/previews.md` | manual |
| Identity, observation scope, lazy containers | `skills/1. Architecture/Patterns/swiftui-ui-patterns/references/performance.md` | manual |
| Model-View rationale | `skills/3. Data-AI/Other/swiftui-view-refactor/references/mv-patterns.md` | manual |
| Performance code smells and fixes | `skills/5. General/Other/swiftui-performance-audit/references/code-smells.md` | manual |
| Profiling intake checklist | `skills/5. General/Other/swiftui-performance-audit/references/profiling-intake.md` | manual |
| Performance audit report template | `skills/5. General/Other/swiftui-performance-audit/references/report-template.md` | template |
| Instruments for SwiftUI | `skills/5. General/Other/swiftui-performance-audit/references/optimizing-swiftui-performance-instruments.md` | manual |
| Hangs | `skills/5. General/Other/swiftui-performance-audit/references/understanding-hangs-in-your-app.md` | manual |
| Swift 6.2 concurrency changes | `skills/5. General/Other/swift-concurrency-expert/references/swift-6-2-concurrency.md` | manual |
| Approachable concurrency mode | `skills/5. General/Other/swift-concurrency-expert/references/approachable-concurrency.md` | manual |
| SwiftUI concurrency tour | `skills/5. General/Other/swift-concurrency-expert/references/swiftui-concurrency-tour-wwdc.md` | manual |
| Liquid Glass guide | `skills/5. General/Other/swiftui-liquid-glass/references/liquid-glass.md` | manual |
| SwiftPM macOS packaging, signing, notarising | `skills/5. General/Tools/macos-spm-app-packaging/references/packaging.md` | manual |
| Release notes from git history (read before running) | `skills/5. General/Other/app-store-changelog/scripts/collect_release_changes.sh` | script |
| HIG accessibility foundations | `skills/5. General/Learning/hig-foundations/references/accessibility.md` | manual |
| HIG, App Store, packaging and debugger skills | `skills/0. Domains/mobile-apple/mobile-apple/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: MIT for the parts derived from the five Dimillian/Skills members, whose copyright and permission notice is in `NOTICE.md` in this folder, and CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text and the part derived from `ios-developer`. Reference skills are listed in `REFERENCES.md`.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `swiftui-ui-patterns` | `skills/1. Architecture/Patterns/swiftui-ui-patterns` | Dimillian/Skills (MIT) | MIT, Copyright (c) 2026 Thomas Ricouard, https://github.com/Dimillian/Skills | merged |
| `swiftui-view-refactor` | `skills/3. Data-AI/Other/swiftui-view-refactor` | Dimillian/Skills (MIT) | MIT, Copyright (c) 2026 Thomas Ricouard, https://github.com/Dimillian/Skills | merged |
| `swiftui-performance-audit` | `skills/5. General/Other/swiftui-performance-audit` | Dimillian/Skills (MIT) | MIT, Copyright (c) 2026 Thomas Ricouard, https://github.com/Dimillian/Skills | merged |
| `swift-concurrency-expert` | `skills/5. General/Other/swift-concurrency-expert` | Dimillian/Skills (MIT) | MIT, Copyright (c) 2026 Thomas Ricouard, https://github.com/Dimillian/Skills | merged |
| `swiftui-liquid-glass` | `skills/5. General/Other/swiftui-liquid-glass` | Dimillian/Skills (MIT) | MIT, Copyright (c) 2026 Thomas Ricouard, https://github.com/Dimillian/Skills | merged |
| `ios-developer` | `skills/3. Data-AI/Other/ios-developer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
