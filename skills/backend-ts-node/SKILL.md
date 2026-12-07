---
name: backend-ts-node
description: "Build or change a Node.js or TypeScript server: REST endpoints, routes, controllers, services, repositories, middleware, input validation, error handling, auth checks, config, caching, and TypeScript compiler, module and tooling problems on the server. Use when the user asks to add an API endpoint, structure an Express, Fastify, Hono or NestJS backend, fix a tsconfig or ESM/CJS error, or choose a Node framework or runtime. Do not use for frontend UI, schema design or SQL tuning, Python, Go or JVM services, or vendor-specific queue, auth and bot SDKs (see REFERENCES.md)."
kind: domain-merged
purpose: build-and-integrate
stack: ts-node
license: "CC-BY-4.0"
source: curated-consolidation
merged_from_count: 6
---

# Backend TypeScript and Node

One way to build a Node or TypeScript server: read the project first, validate at the boundary, keep business rules out of HTTP code, fail loudly through one error path, and prove the change with a typecheck and a test. Merged from six backend skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Adding or changing an HTTP endpoint, route, controller, service, repository or middleware in Node.js or TypeScript.
- Structuring a new Node API, or choosing a framework (Express, Fastify, Hono, NestJS) or runtime (Node, Bun, Deno).
- Validating requests, shaping error responses, adding authentication or authorization checks, rate limits or a cache layer.
- Fixing TypeScript server problems: strict mode, `tsconfig`, module resolution, ESM/CJS interop, slow type checking, JS-to-TS migration.

**Do not use when:**
- The work is browser UI or a frontend framework (web-frontend-and-ui).
- The question is schema design, indexing or query tuning (data-modeling-and-databases).
- The service is Python, Go, Java or .NET.
- A vendor SDK is the subject: queues (BullMQ, Inngest, Trigger.dev, QStash), auth providers (Clerk, Supabase Auth), bots (Slack, Discord, Telegram), Convex, Cloudflare Workers. Open the matching entry in `REFERENCES.md`.
- The code is written in fp-ts style (`Either`, `TaskEither`, `ReaderTaskEither`): the fp-* entries in `REFERENCES.md` cover it; the rules below still apply to boundaries and config.

## Core Principles & Behavioural Rules

1. **The project's conventions win.** Detect the framework, module system, validation library, logger, test runner and folder layout before writing anything, and follow them. A new pattern needs a stated reason.
2. **Validate every external input at the boundary** with a schema library (Zod or the one already in use): body, query, route params, headers you rely on, webhook payloads, third-party API responses, and environment variables at startup. Infer types from the schema instead of writing them twice.
3. **HTTP code routes; services decide.** Route handlers parse input, call a service and format the response. Business rules live in services that do not import the framework. Data access lives in repositories with intent-named methods (`findActiveUsers`), never in handlers.
4. **Dependencies come in through constructors or factory arguments,** so each layer can be tested with fakes.
5. **One error path.** Throw typed errors (a class with `code` and `statusCode`) from any layer; catch them once in error middleware that maps them to a status and a consistent body. Never swallow an error, never return internal details or stack traces to the client, and always log the full error with request context.
6. **Config is read once.** Load and validate `process.env` in one config module at startup; everything else imports typed values from it. Secrets stay in the environment, never in code or logs.
7. **Do not block the event loop.** No synchronous file, crypto or compression calls on request paths; stream large payloads; move CPU-heavy work to worker threads or a job queue.
8. **Strict TypeScript.** `strict: true`; prefer `unknown` to `any`; justify every `as`; use discriminated unions and exhaustive `switch` with `never` for result and error shapes.
9. **Verify before claiming done:** run the project's typecheck and tests as one-shot commands (no watch or serve processes) and show the result.
10. **No invented numbers.** Do not quote speed-ups, package-count thresholds or risk scores without a measurement; profile before optimising.

## Standard Workflow

**Step 1: Read the project.** Check `package.json` (`type`, scripts, dependencies), `tsconfig.json`, lockfile and workspace files (`pnpm-workspace.yaml`, `nx.json`, `turbo.json`), and one existing endpoint end to end. Note the framework, validation library, error class, response envelope, logger and test runner.
*Exit:* you can name each of those, or state that the project has none and you are choosing.

**Step 2: Decide the shape.** For a new service, pick a framework from the deployment target (see Situational Patterns) and ask the user when the target or team preference is unknown. For a change, list the files per layer you will touch. Assess risk in words: does it touch auth, money, messaging or critical data paths; can it be tested? If risk is high and it cannot be tested, isolate it or redesign before coding.
*Exit:* a short plan naming route, schema, service method, repository method and tests.

**Step 3: Define the contract.** Write the request schema and the response type first. Choose method and status codes: 200 read or update, 201 created, 204 no content, 400 malformed or schema-invalid input, 401 missing or bad credentials, 403 authenticated but not allowed, 404 not found, 409 duplicate or state conflict, 429 rate limited, 500 our fault. Use the project's response envelope; if none exists, use one envelope for every endpoint with a machine-readable error `code` and a human message.
*Exit:* schema and types compile.

**Step 4: Implement inside out.** Repository method (parameterised queries only, select only needed columns, batch lookups instead of a query per item, a transaction for multi-write operations), then service (business rules, ownership and permission checks), then handler (parse with the schema, call the service, format), then wiring (route, auth middleware, rate limit if public). Wrap async handlers so a rejected promise reaches the error middleware (Express 4 needs a wrapper; check the framework version).
*Exit:* no business logic in the handler and no database client import outside repositories.

**Step 5: Security pass.** Authentication on protected routes; authorization checks that the user owns or may act on the resource; no passwords, tokens or internal fields in responses; passwords hashed with bcrypt or argon2; JWTs verified for signature and expiry; CORS, security headers and request size limits set; secrets only from config.
*Exit:* every item checked or recorded as not applicable with a reason.

**Step 6: Test and verify.** Unit tests for service rules (with fake repositories); an integration test per endpoint covering success, invalid input, unauthorised and not-found or conflict (Supertest or the framework's inject helper); repository tests for non-trivial queries. Then run `npm run -s typecheck` (or `npx tsc --noEmit`) and the test script once, plus the build if config or outputs changed.
*Exit:* typecheck and tests exit 0, output shown.

## Situational Patterns

| Situation | Do this | Notes |
|---|---|---|
| New service, edge or serverless target | Hono | Runs on Workers, Deno, Bun and Node; see `hono` reference |
| New service, long-running Node API | Fastify or Express; Fastify when you want schema-based validation and serialisation built in | Express has the largest middleware ecosystem |
| Large team wanting DI, modules and decorators | NestJS | See `nestjs-expert` reference |
| Full-stack TypeScript with one client | tRPC or framework API routes | See `trpc-fullstack` reference |
| Small script or prototype | One file is fine; ask "will this grow?" before adding layers | Layer as soon as a second endpoint shares rules |
| Node runs the compiled output | `"module": "nodenext"` (implies `moduleResolution: nodenext`), `"type": "module"` for ESM | `bundler` resolution only when a bundler, Bun or tsx resolves the imports |
| "Cannot find module" though the file exists | Check `moduleResolution` matches the real resolver, `baseUrl`/`paths`, workspace protocol, then clear `.tsbuildinfo` | `paths` are compile-time only: Node needs relative imports, package `imports`, or a resolved build |
| Need a CJS package from ESM | `await import('pkg')` inside an async function or with top-level await | |
| Slow type checking | `npx tsc --generateTrace trace --incremental false`, then simplify the hot types; `incremental`, precise `include`, project references in monorepos | `skipLibCheck` speeds builds but can hide declaration errors |
| "Type instantiation is excessively deep" | Replace intersections with interfaces, bound recursive types with a depth counter, break circular generic constraints | |
| JS to TS migration | `allowJs` + `checkJs`, rename file by file, enable strict flags one at a time | |
| Read-heavy endpoint | Cache-aside: read cache, on miss read DB and set with a TTL; invalidate on write | Key by resource id; never cache per-user data under a shared key |
| Rate limiting | In-memory limiter only for a single instance; a shared store (Redis) when there are several | Return 429 |
| Flaky upstream call | Retry with exponential backoff only for idempotent requests and transient errors, with a cap and a timeout | Never retry 4xx validation errors |
| Parallel independent awaits | `Promise.all`; `Promise.allSettled` when some may fail; `Promise.race` for a timeout | |
| Background work beyond the request | Hand off to a queue or job runner | See queue references |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How strict the layering is | `backend-dev-guidelines`: routes → controllers → services → repositories is mandatory, no layer skipping, ever | `nodejs-best-practices`: layer growing projects; a single file is fine for scripts and prototypes | Layer any service with business rules or more than one endpoint; allow a single file for scripts and prototypes; in an existing codebase, follow its structure | Mandatory layers on a script add files without benefit; skipping them on a real service puts rules in HTTP code |
| Reading configuration | `backend-dev-guidelines`: never touch `process.env`, only a unified config object | `cc-skill-backend-patterns`, `api-endpoint-builder`: read `process.env.JWT_SECRET!` inside handlers | Read and validate `process.env` once, in one config module, at startup; import typed values elsewhere | A non-null assertion on an env var fails at request time, not boot time; one module keeps the rule without inventing a framework |
| Error tracking and logging | `backend-dev-guidelines`: every error goes to Sentry; `console.log` banned | `cc-skill-backend-patterns`, `api-endpoint-builder`: `console.error` in the handler or error middleware | Log through the project's structured logger and report to its error tracker (Sentry only if the project uses it), once, in the error middleware | The member's Sentry mandate is a house rule of one codebase; the durable part is "never swallow, log with context" |
| How to validate input | `api-endpoint-builder`: hand-written checks such as `email.includes('@')` | `backend-dev-guidelines`, `nodejs-best-practices`: a schema library (Zod) at every boundary | Use a schema library and infer types from it | Hand checks drift from the types and miss fields; schemas give one source for runtime and compile-time shape |
| Default framework | `backend-dev-guidelines`: Express is the stack | `nodejs-best-practices`: choose by deployment target; do not use Express for new edge projects; ask the user | Existing framework wins; for new projects pick by target per Situational Patterns and ask when unclear | Express is not built for edge runtimes; a fixed default ignores the target |
| Error response body | `api-endpoint-builder`: `{ error, details }`; `cc-skill-backend-patterns`: `{ success: false, error }` | `nodejs-best-practices`: status plus a machine-readable code plus a user-safe message | Keep the project's envelope; when there is none, include a stable error `code` and a safe message, same shape on every endpoint | Clients branch on codes, not on message text; mixed shapes break clients |
| Status code for invalid input | `api-endpoint-builder`: 400 for validation failure | `nodejs-best-practices`: 400 for bad input, 422 when the schema passes but business rules fail | 400 for malformed or schema-invalid input; 422 or 409 for rule failures only if the API already uses them; document the choice | Either is defensible; consistency within one API matters more than the choice |
| `moduleResolution` | `typescript-expert`: configure `"moduleResolution": "bundler"` for modern tools | TypeScript modules reference (fetched 2026-11-30): `node16`/`nodenext` are the only correct `module` options for code that runs in Node; `bundler` models bundlers | Use `nodenext` when Node runs the output; `bundler` only when a bundler, Bun or tsx resolves imports | A server compiled with `bundler` can typecheck imports that Node then fails to resolve |
| Monorepo tool choice | `typescript-expert`: Turborepo under 20 packages (and elsewhere under 10), Nx above | `typescript-expert` (same file): choose by need for visualisation, boundaries and plugins | Choose by need, not package count; keep the tool already in place | The member contradicts itself and the thresholds were not measured |

Removed while merging: `backend-dev-guidelines`' numeric risk index (score formula, bands and "BFRI ≥ 3" gate, no measured basis) and its links to skills not in this library; `nodejs-best-practices`' "Fastify 2-3x faster than Express" claim (unmeasured here); `typescript-expert`'s package-count thresholds, "64 vs 100+ rules" count and its redirect to subagents that do not exist; `cc-skill-backend-patterns`' fixed retry and cache durations, which were examples, not rules.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Strict `tsconfig` starting point | `skills/4. Development/Backend/typescript-expert/references/tsconfig-strict.json` | config |
| TypeScript syntax and utility-type cheatsheet | `skills/4. Development/Backend/typescript-expert/references/typescript-cheatsheet.md` | manual |
| Utility type examples | `skills/4. Development/Backend/typescript-expert/references/utility-types.ts` | code |
| TypeScript project diagnostic script (read before running) | `skills/4. Development/Backend/typescript-expert/scripts/ts_diagnostic.py` | script |
| Layered Express architecture overview | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/architecture-overview.md` | manual |
| Routing and controller patterns | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/routing-and-controllers.md` | manual |
| Services, repositories and DI | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/services-and-repositories.md` | manual |
| Middleware (auth, validation, errors) | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/middleware-guide.md` | manual |
| Async handlers and error classes | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/async-and-errors.md` | manual |
| Validation patterns | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/validation-patterns.md` | manual |
| Typed configuration module | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/configuration.md` | manual |
| Database access patterns | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/database-patterns.md` | manual |
| Error tracking and monitoring | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/sentry-and-monitoring.md` | manual |
| Backend testing guide | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/testing-guide.md` | manual |
| Complete worked examples | `skills/3. Data-AI/Other/backend-dev-guidelines/resources/complete-examples.md` | manual |
| Express and Fastify playbook (middleware, JWT, pools, caching) | `skills/4. Development/Frontend/nodejs-backend-patterns/resources/implementation-playbook.md` | manual |
| Framework, queue, auth, bot and fp-ts skills | `skills/0. Domains/ts-node/backend-ts-node/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds no further licence texts. Reference skills are listed in `REFERENCES.md`.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `typescript-expert` | `skills/4. Development/Backend/typescript-expert` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `backend-dev-guidelines` | `skills/3. Data-AI/Other/backend-dev-guidelines` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `nodejs-best-practices` | `skills/7. Security/Protection/nodejs-best-practices` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `cc-skill-backend-patterns` | `skills/3. Data-AI/Database/cc-skill-backend-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `api-endpoint-builder` | `skills/7. Security/Protection/api-endpoint-builder` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `nodejs-backend-patterns` | `skills/4. Development/Frontend/nodejs-backend-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
