---
name: backend-jvm-dotnet-go
description: "Build, extend or review a backend service in Java/Spring Boot, C#/ASP.NET Core or Go: APIs, data access with JPA, EF Core, Dapper or database/sql, auth, background workers, concurrency, gRPC with Protobuf and mTLS, testing, profiling and production readiness. Use when the user works on a JVM, .NET or Go service, asks for idiomatic modern Java, C# or Go, or hits async, goroutine or thread issues. Do not use for Azure SDK manuals, Node/TypeScript or Python backends, desktop UI (Avalonia), or Rust and C++ systems code."
kind: domain-merged
purpose: build-and-integrate
stack: go-jvm-dotnet
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 8
---

# Backend: JVM, .NET and Go

One way of working for services in Java, C# and Go: pin the toolchain, define the contract, build thin handlers over tested logic, get data access and concurrency right, secure the edges, then measure before tuning. Merged from eight skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Building or refactoring an HTTP or gRPC service in Spring Boot, ASP.NET Core (controllers or Minimal APIs) or Go (`net/http`, gin, fiber).
- Designing data access: Spring Data JPA/Hibernate, EF Core, Dapper, `database/sql` or GORM, plus migrations (Flyway, Liquibase, EF migrations).
- Adding auth (Spring Security, ASP.NET Core Identity or JWT bearer, Go middleware), background workers or scheduled jobs.
- Writing concurrent code: goroutines and channels, C# `async`/`await`, Java virtual threads.
- Defining Protobuf contracts and gRPC services, including streaming and mTLS.
- Reviewing such a service for idioms, performance or production readiness.

**Do not use when:**
- The task is an Azure SDK client manual (`azure-sdks` domain) or cloud and cluster infrastructure (`cloud-infrastructure`).
- The service is Node/TypeScript (`backend-ts-node`) or Python (`backend-python`).
- The work is system design without code (`software-architecture`) or schema and SQL tuning on its own (`data-modeling-and-databases`).
- The work is desktop UI in Avalonia, Minecraft plugins, Scala data jobs or Temporal workflows: use the reference skills in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Confirm the toolchain first.** Read the build file (`pom.xml`, `build.gradle`, `*.csproj`, `go.mod`) for language and framework versions before writing code. Use features the project's version actually has.
2. **Follow the language's idioms.** Go: simple, explicit, standard library first, errors returned and wrapped (`fmt.Errorf("...: %w", err)`), no panic for control flow. C#: nullable reference types on, records for DTOs, constructor injection, `async` all the way. Java: records for data carriers, sealed types and pattern matching where they clarify, Spring conventions.
3. **Contract first.** Define the API (OpenAPI or `.proto`) and its error mapping before handlers. Never expose persistence entities directly; return DTOs.
4. **Validate at the boundary, fail safely inside.** Validate every request (Bean Validation, FluentValidation or data annotations, explicit Go checks). Map errors to stable status codes and return generic messages; keep stack traces and internal errors in logs.
5. **Every I/O call is cancellable and bounded.** Pass `context.Context` (Go) or `CancellationToken` (.NET) through the whole call chain and set timeouts on outbound calls. Never block on async code (`.Result`, `.Wait()`), never use `async void` except for event handlers.
6. **Reuse expensive clients.** One pooled database connection source, `IHttpClientFactory` (never `new HttpClient()` per call), one long-lived `grpc.ClientConn` per target, one `RestClient` or `WebClient` bean.
7. **Measure before optimising.** Profile (pprof, BenchmarkDotNet, JMH, async-profiler) and read query plans before tuning. State the configuration and sample size with any number you report.
8. **Secrets stay out of code.** Use configuration providers, user secrets or environment variables locally and a secrets manager in production. Use parameterised queries only.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Establish context.** Read the build file, existing project layout, test setup and CI. Note the framework style already in use (controllers or Minimal APIs, WebMVC or WebFlux, gin or plain `net/http`) and keep to it.
*Exit:* language, framework and test-runner versions are stated, and the existing conventions are named.

**Phase 2: Define the contract.** Write or extend the OpenAPI spec or `.proto`. For Protobuf: version the package (`api.v1`), set `go_package`, map domain errors to gRPC status codes, and run `buf lint` and `buf breaking` before generating code. Decide pagination, idempotency keys for unsafe retries, and the error body shape (ProblemDetails in .NET).
*Exit:* the contract compiles or lints clean and breaking-change checks pass against the previous version.

**Phase 3: Implement in layers.** Keep handlers thin: parse, validate, call a service, map the result. Put business rules in services that depend on interfaces, registered through DI (Spring, the .NET container) or passed explicitly (Go constructors). Use typed configuration (`@ConfigurationProperties`, `IOptions<T>`, a Go config struct loaded once). Add global error handling (Spring `@ControllerAdvice`, .NET exception middleware, Go middleware).
*Exit:* the feature works end to end locally and no handler contains business logic or raw SQL.

**Phase 4: Get data access right.** Use read-only, no-tracking queries for reads (`AsNoTracking`, JPA read-only transactions, projections into DTOs). Check every list endpoint for N+1 queries (`Include`, fetch joins or batch loading). Keep transactions short and explicit. Write migrations for every schema change and run them in CI.
*Exit:* the query log or plan for each new endpoint shows no N+1 pattern, and migrations apply cleanly to an empty database.

**Phase 5: Concurrency and background work.** Give every goroutine or task an exit path tied to cancellation. Use worker pools or bounded semaphores rather than one goroutine or task per item. In .NET background services, create a DI scope per unit of work. Implement graceful shutdown: stop accepting work, drain in-flight work with a deadline, then close resources.
*Exit:* tests pass under the race detector (`go test -race`) or equivalent stress tests, and shutdown completes without dropped work.

**Phase 6: Test.** Unit-test business logic (JUnit 5 with Mockito, xUnit with Moq, Go table-driven tests). Integration-test the HTTP or gRPC surface with the real framework (`@SpringBootTest` slices, `WebApplicationFactory`, `httptest`) and real dependencies in Testcontainers.
*Exit:* new tests fail on the old code or a deliberate break, and pass on the new.

**Phase 7: Production readiness.** Add health and readiness endpoints (Actuator, `AddHealthChecks`, a Go `/healthz`), structured logs with correlation IDs (Serilog, Logback JSON, `slog`), metrics and traces via OpenTelemetry or Micrometer, and a multi-stage container build. Run the static analysers (golangci-lint, .NET analyzers, SpotBugs or SonarQube) and a dependency vulnerability scan.
*Exit:* analysers and scans pass or each finding is triaged, and health endpoints respond in the container.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Go worker pool or pipeline | Fixed workers reading a job channel; the sender closes the channel; `errgroup` with a context for first-error cancellation | Never close a channel from the receiver |
| Go: channel or mutex | Channels to hand over ownership or coordinate stages; `sync.Mutex` to guard shared state | Choose the one that keeps the code simplest |
| Go select with timeout | `select` on the work channel, `ctx.Done()` and a timer | Never use `time.Sleep` to synchronise |
| gRPC streaming handler | Check `ctx.Done()` in the loop; send errors as status codes | Prevents leaked streams |
| gRPC service-to-service auth | mTLS with the CA in an `x509.CertPool` on both sides | Handshake errors are usually a missing CA |
| .NET async code | `async`/`await` through the stack; `ConfigureAwait(false)` in library code; `ValueTask` only on measured hot paths | Mixing sync and async causes deadlocks |
| .NET background job | `BackgroundService` creating a scope per iteration; Hangfire or Quartz.NET for schedules | DbContext is scoped; never inject it into a singleton |
| .NET caching | `IMemoryCache` in-process, `IDistributedCache` (Redis) across instances, with a defined invalidation rule | Use a lock or single-flight to prevent stampedes |
| Java high-concurrency blocking I/O | Virtual threads on Java 21+ (Spring Boot: enable virtual threads) | Watch for pinning in `synchronized` blocks around I/O |
| Java reactive stack already in use | Stay on WebFlux end to end | Do not mix blocking calls into reactive chains |
| Slow endpoint | Profile, then read the query plan; fix N+1, missing indexes or over-fetching before caching | |
| JVM startup or memory limits in containers | Container-aware heap settings; GraalVM Native Image only after checking library support | |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Errors for business outcomes (.NET) | `dotnet-backend-patterns`: return Result types instead of throwing for business logic | `dotnet-backend`: throw, and catch in global exception-handling middleware | Return a Result for expected outcomes (not found, validation failed, conflict); throw for unexpected faults and let global middleware map them to ProblemDetails | Expected outcomes are part of the contract and should be visible in signatures; exceptions for them are costly and hide control flow. `dotnet-architect` already says "Result types or exceptions as appropriate". |
| EF Core or Dapper | `dotnet-backend-patterns`: prefer Dapper for read-heavy, performance-critical queries | `dotnet-backend`: EF Core throughout, with `AsNoTracking` for reads | Default to EF Core with no-tracking projections; move a specific query to Dapper or EF raw SQL only when profiling shows EF is the bottleneck | Two data-access styles double the surface to maintain; the switch must be earned by a measurement (principle 7). |
| Repository layer over EF Core | `dotnet-architect`: repository and unit-of-work patterns | `dotnet-backend`: use `DbContext` directly in handlers and services | Use `DbContext` directly for straightforward CRUD; add a repository when a service must hide multiple stores (EF and Dapper) or a domain model needs an aggregate boundary | `DbContext` is already a unit of work; wrapping it by default adds a layer without new behaviour. |
| DTO mapping | `dotnet-backend`: AutoMapper for DTO mapping | `dotnet-architect`: prefer explicit over implicit; records for DTOs | Map explicitly, ideally as a `Select` projection into a record; keep a mapping library only where the project already uses it | Explicit maps are checked by the compiler and projections fetch only needed columns. |
| How much to cache | `dotnet-backend-patterns`: cache aggressively with invalidation | `dotnet-architect`: consider performance but avoid premature optimisation | Cache reads that profiling shows are hot, each with a stated invalidation rule and stampede protection | Unmeasured caching adds stale-data bugs without a known gain. |
| Channels versus shared memory (Go) | `go-concurrency-patterns`: prefer channels over mutexes; avoid shared memory | `golang-pro`: sync primitives, atomics and lock-free code as tools | Use channels to transfer ownership or sequence work, mutexes to protect a small piece of shared state | Forcing every guard through a channel adds goroutines and complexity without making the code safer. |

Removed while merging: `dotnet-backend`'s years-of-experience persona line; `java-pro`'s mention of string templates as a current feature (not merged: its status could not be verified, as openjdk.org/jeps/465 returned HTTP 403 on 2026-11-29); `dotnet-backend-patterns`'s "(2024/2025)" recency label; `dotnet-architect`, `java-pro` and `csharp-pro`'s links to a `resources/implementation-playbook.md` that does not exist in their folders; `grpc-golang`'s pointers to related skills outside this domain; `csharp-pro`'s unquantified "high test coverage" target, replaced by Phase 6's fail-then-pass check.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| .NET patterns playbook: DI, async, IOptions, Result, EF Core, Dapper, caching, tests | `skills/4. Development/Frontend/dotnet-backend-patterns/resources/implementation-playbook.md` | manual |
| EF Core optimisation guide | `skills/4. Development/Frontend/dotnet-backend-patterns/references/ef-core-best-practices.md` | manual |
| Dapper usage patterns | `skills/4. Development/Frontend/dotnet-backend-patterns/references/dapper-patterns.md` | manual |
| C# service template | `skills/4. Development/Frontend/dotnet-backend-patterns/assets/service-template.cs.template` | template |
| C# repository template | `skills/4. Development/Frontend/dotnet-backend-patterns/assets/repository-template.cs.template` | template |
| Go concurrency playbook: worker pool, pipeline, semaphore, graceful shutdown, errgroup, race detection | `skills/4. Development/Frontend/go-concurrency-patterns/resources/implementation-playbook.md` | manual |
| gRPC-Go playbook: Buf, mTLS, interceptors, streaming, anti-patterns | `skills/7. Security/Other/grpc-golang/resources/implementation-playbook.md` | manual |
| Temporal Go SDK patterns (read, not merged) | `skills/7. Security/Other/temporal-golang-pro/resources/implementation-playbook.md` | manual |
| Temporal Go testing strategies (read, not merged) | `skills/7. Security/Other/temporal-golang-pro/resources/testing-strategies.md` | manual |

Other assigned skills are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` carries no further licence texts.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `dotnet-backend` | `skills/7. Security/Protection/dotnet-backend` | self | CC BY 4.0, kazaxlabs/curated-skills | merged |
| `dotnet-architect` | `skills/4. Development/Backend/dotnet-architect` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `dotnet-backend-patterns` | `skills/4. Development/Frontend/dotnet-backend-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `csharp-pro` | `skills/4. Development/Backend/csharp-pro` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `java-pro` | `skills/6. Infrastructure/Other/java-pro` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `golang-pro` | `skills/4. Development/Backend/golang-pro` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `go-concurrency-patterns` | `skills/4. Development/Frontend/go-concurrency-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `grpc-golang` | `skills/7. Security/Other/grpc-golang` | self | CC BY 4.0, kazaxlabs/curated-skills | merged |
