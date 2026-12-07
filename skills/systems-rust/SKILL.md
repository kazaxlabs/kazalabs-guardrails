---
name: systems-rust
description: "Write, scaffold, review and harden low-level and performance-critical code in Rust, C and C++: Cargo project and workspace layout, ownership and lifetimes, error types, async Rust with Tokio, unsafe code and FFI, RAII and smart pointers, manual memory management in C, data races, sanitizers, Miri and profiling. Use when the user asks to start a Rust crate or workspace, fix a borrow-checker or lifetime problem, write async Rust, wrap a C library, write modern C++ or C, find a leak or use-after-free, or make systems code faster. Do not use for Makepad or Robius UI apps, Bevy games, Unreal Engine, ARM Cortex-M firmware or Bazel build tuning: see REFERENCES.md."
kind: domain-merged
purpose: build-and-integrate
stack: rust-systems
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 6
---

# Systems Programming: Rust, C and C++

One loop for systems code: fix the constraints, make ownership explicit, let the compiler and tools catch what they can, keep `unsafe` small and documented, prove behaviour with tests and sanitizers, and measure before optimising. Merged from six Rust, C, C++ and memory-safety skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A Rust binary, library, workspace or Axum service is being scaffolded or structured.
- Ownership, borrowing, lifetimes, trait bounds or error types are the problem.
- Async Rust (Tokio tasks, channels, streams, cancellation, shutdown) is being written or debugged.
- Rust must call C, or expose a safe wrapper over `unsafe` code.
- Modern C++ (RAII, smart pointers, move semantics, templates, concurrency) or C (manual memory, POSIX, pthreads) is being written or reviewed.
- A memory bug (leak, use-after-free, double free, overflow, data race) or a performance problem in native code must be found.

**Do not use when:**
- The app is a Makepad or Robius UI, a Bevy game, an Unreal Engine project, ARM Cortex-M firmware, or a Bazel build: those skills are in `REFERENCES.md`.
- The question is service architecture across systems (software-architecture-and-design) or a bug hunt with an unknown cause (debug-and-diagnose; come back here for the language tools).

## Core Principles & Behavioural Rules

1. **Constraints first.** Before code, state the performance, safety, runtime (async or not, `no_std` or not), platform and minimum toolchain constraints.
2. **Ownership is explicit.** Every resource has one owner. Tie its lifetime to scope: RAII in C++, ownership and `Drop` in Rust, one documented cleanup path in C.
3. **Never transfer ownership through a raw pointer or reference.** In C++ use `std::unique_ptr` by default and `std::shared_ptr` only for genuinely shared ownership; raw pointers and references are non-owning.
4. **`unsafe` is small, wrapped and justified.** Each `unsafe` block carries a `// SAFETY:` comment naming the invariant it relies on, sits behind a safe API, and is tested (Miri where it runs).
5. **Errors are values.** Rust: `Result` with `?`; `thiserror` for library error types, `anyhow` with context for binaries. C: check every return value, especially allocation and system calls. C++: state the exception-safety guarantee of each operation.
6. **Never block an async runtime.** No `std::thread::sleep`, blocking I/O or long CPU work on async tasks; no lock held across `.await`.
7. **The compiler and tools are the first reviewers.** Rust: `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`. C and C++: `-Wall -Wextra` (plus `-Wpedantic`), `clang-tidy`, and AddressSanitizer, UndefinedBehaviorSanitizer and ThreadSanitizer runs.
8. **Measure before optimising.** Profile (perf, flamegraphs, Valgrind tools, VTune), change one thing, benchmark (criterion, Google Benchmark) and report numbers with their configuration. No speed-up claims without a measurement.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Constraints and target.** Read the existing `Cargo.toml`, `rust-toolchain`, `CMakeLists.txt` or `Makefile`, and the CI. Record language standard or edition, minimum supported version, targets, runtime and dependencies policy.
*Exit:* a constraint list, each item read from the repo or stated as an assumption.

**Step 2: Structure.**
- *Rust:* choose binary (CLI, service), library, or workspace (`crates/<name>`, `resolver = "2"`, shared `[workspace.package]` fields). Binaries keep logic in `lib.rs` so `tests/` can reach it; `src/error.rs` holds error types; `tests/`, `benches/`, `examples/` as needed. Commit `Cargo.lock`, which `cargo new` tracks by default. Set `rust-version` to the real minimum.
- *C++:* CMake with target-based settings, `CMAKE_CXX_STANDARD` set and required, extensions off, `CMAKE_EXPORT_COMPILE_COMMANDS` on; `#pragma once` or include guards.
- *C:* C11 (or C99 when required), headers with include guards, a Makefile with warning flags.
*Exit:* the project builds clean with warnings enabled.

**Step 3: Model ownership and errors.** Decide who owns each resource and how long it lives. In Rust, prefer borrowing and moves to `Rc`/`Arc` clones; use `Arc<Mutex<_>>` only when sharing is required, and prefer channels for passing work between tasks. In C++, apply the Rule of Zero, or the Rule of Five when a class owns a resource directly. In C, give each allocating function a matching release function and use a single cleanup path (`goto cleanup`) on errors. Define error types before the code that returns them.
*Exit:* every allocation or handle has a named owner and release point, and every fallible call has a handled error path.

**Step 4: Implement.** Keep `unsafe`, FFI and raw pointer work in one module behind a safe interface (bindgen for C headers). Prefer standard algorithms and iterators over hand-written loops; use `const` correctness and `constexpr`. For async code, follow the async patterns below.
*Exit:* `cargo clippy -- -D warnings` (or the C/C++ warning set) reports nothing new, and each `unsafe` block has its SAFETY comment.

**Step 5: Test.** Unit tests next to the code; integration tests through the public API; property tests (proptest) for invariants; doc tests for examples in Rust. C++: GoogleTest or Catch2. C: CUnit or the project's harness. Test error paths and edge cases, not only the happy path.
*Exit:* the test suite passes, with the command and its result reported.

**Step 6: Check memory and concurrency.** Run the sanitizers that apply: ASan and UBSan (`-fsanitize=address,undefined -g`), TSan for threaded code (`-fsanitize=thread`), `valgrind --leak-check=full` where sanitizers are unavailable, and `cargo +nightly miri test` for Rust `unsafe` code.
*Exit:* sanitizer and Miri runs are clean, or each finding is listed with its fix.

**Step 7: Optimise only with a baseline.** Benchmark the current code, profile to find the hotspot, change one thing, benchmark again. Consider data layout and cache behaviour, allocation counts, and release-profile settings (`opt-level`, `lto`, `codegen-units`) only after the hotspot is known.
*Exit:* a before and after measurement with the configuration, or a note that optimisation was not needed.

## Situational Patterns

| Situation | Pattern | Notes |
|---|---|---|
| Many concurrent async tasks | `tokio::task::JoinSet`; cap concurrency with a `Semaphore` | Never spawn without a bound |
| Racing futures or timeouts | `tokio::select!`; `tokio::time::timeout` | Every branch must be cancellation-safe |
| Passing work between tasks | `mpsc` for queues, `broadcast` for fan-out, `watch` for latest value, `oneshot` for a reply | Bounded channels give backpressure |
| Graceful shutdown | A `CancellationToken` or shutdown channel; stop accepting, drain, then exit | Test it: a hung shutdown is a common production bug |
| Async methods in a trait | Native `async fn` in traits (Rust 1.75 and later) | Use the `async-trait` crate only for `dyn Trait` or older toolchains |
| Debugging async | `tracing` spans with `#[instrument]`; `tokio-console` (needs `--cfg tokio_unstable`) | Blocking calls show up as stalled workers |
| Wrapping a C library | `-sys` crate with bindgen, then a safe crate that owns handles and implements `Drop` | Document thread-safety before implementing `Send` or `Sync` |
| Lifetime errors in generic code | Shrink the borrow, return owned data, or split the struct; reach for explicit lifetimes last | Cloning to satisfy the borrow checker is a smell, not a fix |
| C++ resource type | Rule of Zero with standard members; custom deleter on `unique_ptr` for C handles | Mark moves `noexcept` |
| C++ shared state | `std::mutex` with `std::scoped_lock`, `std::shared_mutex` for read-heavy, atomics only with a stated memory order | Lock-free structures only with a benchmark showing the need |
| C cleanup | Single exit with `goto cleanup`; `__attribute__((cleanup))` only when the compiler is fixed to GCC or Clang | Set freed pointers to `NULL` |
| Bounds safety | Rust slices and `get()`; C++ `std::span`, `at()` in checked paths; C explicit lengths with every buffer | Never trust a length from input without checking it |
| Embedded or constrained target | `no_std` in Rust; minimal stack use and no hidden allocation in C | Cortex-M detail is in `REFERENCES.md` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Committing `Cargo.lock` for libraries | `systems-programming-rust-project`: add `Cargo.lock` to `.gitignore` for libraries | Cargo FAQ (doc.rust-lang.org, fetched 2026-11-30, HTTP 200): `cargo new` tracks `Cargo.lock` by default; the choice depends on the package's needs | Commit it by default; ignore it only with a stated reason | The member follows older guidance; the vendor default gives reproducible CI and `git bisect` |
| Async methods in traits | `rust-async-patterns`: `#[async_trait]` for async traits | `rust-pro`: targets Rust 1.75 and later; Rust blog (fetched 2026-11-30, HTTP 200): 1.75 stabilised `async fn` in traits, keep `async-trait` only for older toolchains or dynamic dispatch | Native `async fn` in traits; `async-trait` only for `dyn Trait` or toolchains before 1.75 | Native support avoids a boxed future on every call where static dispatch is enough |
| Raw pointers in C++ | `memory-safety-patterns`: do not use raw pointers unless interfacing with C | `cpp-pro`: follow the C++ Core Guidelines, which (fetched 2026-11-30) forbid transferring ownership by raw pointer or reference and treat pointers as non-owning by default | No owning raw pointers; non-owning raw pointers and references are allowed | The Core Guidelines are the cited authority, and a blanket ban pushes code towards needless `shared_ptr` |
| Warnings as errors | `cpp-pro` build reference: `-Werror` or `/WX` in `CMakeLists.txt` | `c-pro`: `-Wall -Wextra` in the Makefile, no `-Werror` | Enable the warning set everywhere; make warnings errors in CI and developer builds, not in build files shipped to users | `-Werror` in a shipped build breaks when a newer compiler adds a warning |
| C cleanup idiom | `memory-safety-patterns`: `__attribute__((cleanup))` auto-free macro | `c-pro`: C99/C11 standards, every `malloc` has a matching `free` | Portable single-exit cleanup by default; the attribute only on a fixed GCC or Clang toolchain | The attribute is a compiler extension, not standard C |
| Shared state or channels in async code | `rust-pro`: `Mutex` and `RwLock` among the core tools | `rust-async-patterns`: prefer channels over shared state | Channels for passing work and ownership between tasks; a mutex for small shared state that is never held across `.await` | Both are right for different shapes; the hazard is a lock held across an await |

Removed while merging: `c-pro`'s pointer to a `resources/implementation-playbook.md` that does not exist in its folder; `systems-programming-rust-project`'s placeholder author and email and its arbitrary `clippy.toml` complexity threshold; `rust-pro`'s ecosystem and crate catalogue, kept only where it carries a procedure.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Async Rust patterns with code (tasks, channels, errors, shutdown, streams, resources) | `skills/4. Development/Frontend/rust-async-patterns/resources/implementation-playbook.md` | manual |
| Rust project templates (binary, library, workspace, Axum API, dev tools) | `skills/4. Development/Backend/systems-programming-rust-project/SKILL.md` | manual |
| Memory-safety patterns by language, with sanitizer commands | `skills/1. Architecture/Patterns/memory-safety-patterns/resources/implementation-playbook.md` | manual |
| Modern C++ features | `skills/5. General/Other/cpp-pro/references/modern-cpp.md` | manual |
| C++ templates and concepts | `skills/5. General/Other/cpp-pro/references/templates.md` | manual |
| C++ memory management and performance | `skills/5. General/Other/cpp-pro/references/memory-performance.md` | manual |
| C++ concurrency, atomics and thread pools | `skills/5. General/Other/cpp-pro/references/concurrency.md` | manual |
| CMake and C++ tooling | `skills/5. General/Other/cpp-pro/references/build-tooling.md` | manual |
| C++ implementation playbook | `skills/5. General/Other/cpp-pro/resources/implementation-playbook.md` | manual |

Every other skill assigned to this domain (Makepad, Robius, MolyKit, Bevy, Unreal, ARM Cortex-M, Bazel) is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` in this folder carries no further licence text.

| Member Slug | Repo Path | Licence | Attribution (from the ledger) | Role |
|---|---|---|---|---|
| `rust-pro` | `skills/4. Development/Backend/rust-pro` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `rust-async-patterns` | `skills/4. Development/Frontend/rust-async-patterns` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `systems-programming-rust-project` | `skills/4. Development/Backend/systems-programming-rust-project` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `memory-safety-patterns` | `skills/1. Architecture/Patterns/memory-safety-patterns` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `cpp-pro` | `skills/5. General/Other/cpp-pro` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `c-pro` | `skills/5. General/Other/c-pro` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
