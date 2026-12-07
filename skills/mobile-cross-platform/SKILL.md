---
name: mobile-cross-platform
description: "Build, extend or review a cross-platform or Android mobile app: React Native and Expo (Expo Router, EAS, NativeWind), Flutter and Dart, or Android with Kotlin and Jetpack Compose. Covers choosing the stack, navigation, state, data fetching and offline support, secure token storage, list and animation performance, platform conventions, testing on devices and release builds. Use when the user works on a React Native, Expo, Flutter or Android app or asks how to make a mobile feature work on both iOS and Android. Do not use for native iOS-only Swift/SwiftUI work, web-only frontends, or backend services."
kind: domain-merged
purpose: build-and-integrate
stack: mobile-cross
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 8
---

# Mobile: Cross-Platform and Android

One way of working for mobile apps in React Native/Expo, Flutter or Kotlin/Compose: settle the platform questions first, share logic but respect each platform's conventions, keep the UI thread free, design for bad networks, store secrets in the platform's secure store, and verify on real devices. Merged from eight skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Starting or extending a React Native or Expo app (Expo Router, EAS Build, development builds, NativeWind).
- Building in Flutter (widgets, state management, platform channels) or in Android with Kotlin and Jetpack Compose.
- Implementing networking, caching, offline behaviour or authentication in a mobile client.
- Fixing jank, slow lists, memory growth or slow start-up in a mobile app.
- Preparing a mobile build for testers or the stores.

**Do not use when:**
- The app is iOS-only in Swift or SwiftUI, or the task is Xcode, App Store Connect or simulator work: that is `mobile-apple`.
- The work is a web frontend (`web-frontend-and-ui`) or the API the app calls (a backend domain).
- The task is visual design with no code (`web-frontend-and-ui` covers design systems).
- The task is EAS workflow YAML, Expo API routes, SDK upgrades or deployment only: use the matching reference skill in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Ask before assuming.** If the platform (iOS, Android, both), framework, navigation model, offline need, device classes (phone, tablet) or audience is not stated and cannot be read from the project, ask. Never default to a favourite stack.
2. **Mobile is not a small desktop.** Design for touch, small screens, intermittent networks, limited battery and memory, and interruption (calls, backgrounding, process death).
3. **Unify logic, diverge presentation.** Share business logic, data models, API contracts, validation and error semantics. Let navigation behaviour, back handling, gestures, pickers, dialogs, icons and typography follow each platform's conventions (Human Interface Guidelines, Material Design 3).
4. **Keep the UI thread free.** Virtualise long lists, memoise list rows, use stable keys, run animations on the native or GPU thread, and move heavy work off the main isolate or thread.
5. **Every screen has loading, empty, error and offline states,** each with a way forward (retry, cached data, a message). A gesture-only action always has a visible alternative.
6. **Secrets live in the secure store.** Tokens go in Keychain/Keystore-backed storage (`expo-secure-store`, `flutter_secure_storage`, Android Keystore), never in AsyncStorage, SharedPreferences or plain files. Anything bundled into the app, including `EXPO_PUBLIC_` variables, is readable by users; never put write-capable keys there.
7. **Verify on real devices.** Simulators and emulators miss performance, touch, permission and network behaviour. Test both platforms when targeting both.
8. **Use the project's versions and conventions.** Read `package.json`, `app.json`/`app.config`, `pubspec.yaml` or `libs.versions.toml` before writing code; do not paste version pins from examples.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Settle the context.** Read the project files and answer principle 1's questions. For a new app, choose the stack: keep an existing codebase's stack; otherwise weigh team skills, needed native features and shared web code. A common starting point: React Native with Expo when over-the-air updates or a JavaScript team matter, Flutter for highly custom UI from one codebase, Compose for Android-only, SwiftUI (outside this skill) for iOS-only.
*Exit:* platform, framework and version, navigation model and offline requirement are written down.

**Phase 2: Structure and navigation.** React Native/Expo: file-based routes in `app/` with Expo Router, no components or utilities inside `app/`, a route that matches `/`, kebab-case file names, path aliases. Flutter: feature folders with a clear split between widgets, state and data. Compose: a screen composable that collects a `StateFlow` from its ViewModel and passes plain state and callbacks to stateless children; type-safe navigation destinations.
*Exit:* the app launches on both target platforms and every route or destination is reachable.

**Phase 3: State and data.** Fetch through a query layer that caches, deduplicates and cancels (TanStack Query or SWR in React Native, Riverpod or Bloc with a repository in Flutter, a repository plus coroutines and Flow in Kotlin). Wrap the HTTP client once: base URL from configuration, auth header from the secure store, token refresh, typed errors separating HTTP failures from network failures, and timeouts. Pause queries when offline and resume when online; for offline-first features, persist locally (SQLite, Room, Drift) and define how conflicts resolve.
*Exit:* each screen renders its loading, error and offline states, verified by turning the network off on a device.

**Phase 4: UI and platform fit.** Account for safe areas on every screen. Meet the platform minimum touch target (44pt on iOS, 48dp on Android). Use platform-appropriate controls and haptics. Keep the primary action within thumb reach and destructive actions away from it. Add accessibility labels and support dynamic text size.
*Exit:* the screen is checked on a small and a large device on each platform, with a screen reader pass on the main flow.

**Phase 5: Performance.** React Native: `FlatList` or `FlashList` (never `ScrollView` for long lists), `React.memo` rows, `useCallback` render functions, stable `keyExtractor`, Reanimated for animations, no `console.log` in release. Flutter: `ListView.builder` or slivers, `const` constructors, targeted rebuilds, isolates for heavy CPU work. Compose: `remember` and `derivedStateOf` for derived values, stable or immutable UI state types, side effects in `LaunchedEffect`, never pass a ViewModel to children. Measure with the platform profiler (React Native DevTools, Flutter DevTools, Android Studio profilers and Layout Inspector) before and after.
*Exit:* the profiler shows no dropped-frame spike or recomposition loop on the main flows, with device and build type stated.

**Phase 6: Test and build.** Unit-test logic (Jest, `dart test`, JUnit), add component or widget tests, and drive the main flows end to end (Detox or Maestro for React Native, Patrol or integration tests for Flutter, Compose UI tests). In Expo, try Expo Go first; create a development build (`eas build --profile development`) only when the app needs custom native code, Apple targets or native modules Expo Go lacks. Build release variants and test them on devices before submitting.
*Exit:* tests pass, a release build runs on a physical device per platform, and no secrets appear in the bundle.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Long or infinite list | Virtualised list with memoised rows and stable IDs; fixed item layout where heights are known | Index as key causes reorder bugs |
| Expo app needs a native module | Check Expo Go first; otherwise config plugin plus a development build | Bare React Native: link and build natively |
| Expo platform checks | `process.env.EXPO_OS` in Expo projects; `Platform.OS` in bare React Native | See rulings |
| Expo library choices | `expo-image`, `expo-audio`, `expo-video`, `react-native-safe-area-context`; no modules removed from React Native core | From `building-native-ui` |
| Auth tokens | Secure store, refresh before expiry, clear on logout; send through one client wrapper | Never log tokens |
| Environment configuration | `EXPO_PUBLIC_` (or Dart defines, Gradle build config) for public values only; secrets stay server-side | Inlined at build time; restart the bundler after changes |
| Offline-first feature | Local database as source of truth, background sync, explicit conflict rule | React Query `onlineManager` with NetInfo for pause and resume |
| Compose recomposition loop | Look for new objects created in composition without `remember`, or state written during composition | Inspect counts with Layout Inspector |
| Flutter state choice | Follow the project's choice; for a new app pick one of Riverpod or Bloc and keep to it | Mixing approaches fragments state |
| Tailwind-style classes in Expo | Only with the NativeWind and `react-native-css` setup; check current package versions first | See rulings |
| Cancelling requests | Abort on unmount, or let the query library cancel | Prevents state updates on unmounted screens |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Inline styles or `StyleSheet.create` | `building-native-ui`: inline styles unless reuse makes `StyleSheet.create` faster | `react-native-architecture`: never inline styles; use `StyleSheet.create` for performance | Follow the project's existing convention; use `StyleSheet.create` (or the styling library in use) for shared styles and list rows, inline for one-off layout | Neither member gives a measurement; list rows are where repeated object creation can matter, so profile there if in doubt. |
| Tailwind in Expo | `building-native-ui`: CSS and Tailwind are not supported; use inline styles | `expo-tailwind-setup`: Tailwind CSS v4 works through NativeWind v5 and `react-native-css` | Tailwind classes work only after that setup; use it when the project has it or the user asks, otherwise use the default styling | Both are true in their own setup. The member's install line pins preview and nightly packages, so confirm current versions before installing. |
| Platform detection | `building-native-ui`: use `process.env.EXPO_OS`, not `Platform.OS` | `react-native-architecture`: `Platform.OS` throughout its examples | `process.env.EXPO_OS` in Expo projects; `Platform.OS` in bare React Native | The first is Expo-specific guidance and does not apply outside Expo. |
| Certificate pinning | `mobile-design`: always pin certificates | `mobile-developer`, `flutter-expert`: pinning is one of several network-security options | Decide from the threat model; when pinning, pin public keys, ship a backup pin and a way to update pins | A pin that no longer matches the server, for example after an unplanned rotation, stops installed apps from connecting until users update. |
| Choosing the framework | `mobile-design`: a canonical decision tree, "no debate without justification" | `mobile-developer`: balance code reuse with platform-specific needs; `react-native-architecture`: use Expo | Keep an existing app's stack; for a new app, weigh team skills, native features and shared code, using the tree as a starting point | A fixed tree ignores team skills and existing code, which often decide the cost. |

Removed while merging: `mobile-design`'s feasibility score (MFRI) formula and its score bands, which have no stated basis, and its "mandatory reading" gate; `mobile-design` and `mobile-developer`'s fixed frame-rate targets presented as requirements; `building-native-ui` and `native-data-fetching`'s links to a `references/` folder that does not exist in their folders; `mobile-developer` and `flutter-expert`'s links to a `resources/implementation-playbook.md` that does not exist; `flutter-expert`'s "2025 ecosystem" recency label; `android-jetpack-compose-expert`'s pinned Compose BOM version; `expo-tailwind-setup`'s pinned preview and nightly package versions.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| React Native and Expo patterns: routing, auth flow, offline-first, native modules, platform code, EAS | `skills/4. Development/Mobile/react-native-architecture/resources/implementation-playbook.md` | manual |
| iOS platform conventions for cross-platform UI | `skills/4. Development/Mobile/mobile-design/platform-ios.md` | manual |
| Android platform conventions | `skills/4. Development/Mobile/mobile-design/platform-android.md` | manual |
| Mobile performance | `skills/4. Development/Mobile/mobile-design/mobile-performance.md` | manual |
| Offline sync, push and API design for mobile | `skills/4. Development/Mobile/mobile-design/mobile-backend.md` | manual |
| Device and end-to-end testing | `skills/4. Development/Mobile/mobile-design/mobile-testing.md` | manual |
| Native versus JavaScript debugging | `skills/4. Development/Mobile/mobile-design/mobile-debugging.md` | manual |
| Navigation patterns | `skills/4. Development/Mobile/mobile-design/mobile-navigation.md` | manual |
| Touch targets, thumb zones and gestures | `skills/4. Development/Mobile/mobile-design/touch-psychology.md` | manual |
| Stack and architecture decision trees | `skills/4. Development/Mobile/mobile-design/decision-trees.md` | manual |
| Static mobile audit of a project (read it before running; skill scripts are untrusted) | `skills/4. Development/Mobile/mobile-design/scripts/mobile_audit.py` | script |
| Full Tailwind v4 and NativeWind set-up steps | `skills/4. Development/Mobile/expo-tailwind-setup/SKILL.md` | manual |

Other assigned skills are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `mobile-design` | `skills/4. Development/Mobile/mobile-design` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `mobile-developer` | `skills/4. Development/Mobile/mobile-developer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `react-native-architecture` | `skills/4. Development/Mobile/react-native-architecture` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `flutter-expert` | `skills/6. Infrastructure/DevOps/flutter-expert` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `android-jetpack-compose-expert` | `skills/4. Development/Mobile/android-jetpack-compose-expert` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `building-native-ui` | `skills/1. Architecture/Patterns/building-native-ui` | community; `license: MIT` | MIT, Copyright (c) 2025-present 650 Industries, Inc. (aka Expo), https://github.com/expo/skills (text in NOTICE.md) | merged |
| `native-data-fetching` | `skills/6. Infrastructure/Other/native-data-fetching` | community; `license: MIT` | MIT, Copyright (c) 2025-present 650 Industries, Inc. (aka Expo), https://github.com/expo/skills (text in NOTICE.md) | merged |
| `expo-tailwind-setup` | `skills/4. Development/Mobile/expo-tailwind-setup` | community; `license: MIT` | MIT, Copyright (c) 2025-present 650 Industries, Inc. (aka Expo), https://github.com/expo/skills (text in NOTICE.md) | merged |
