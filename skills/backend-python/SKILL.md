---
name: backend-python
description: "Build, scaffold, extend or review a Python backend service: FastAPI, Django or Flask apps, async I/O, Pydantic models, SQLAlchemy or the Django ORM, background tasks, project layout, uv and pyproject.toml packaging, testing with pytest, and production configuration. Use when the user says Python API, FastAPI, Django, DRF, Flask, asyncio, uv, pyproject, Pydantic or new Python project. Do not use for data pipelines, ML training or model serving, or for Python scripts with no service."
kind: domain-merged
purpose: build-and-integrate
stack: python
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 7
---

# Backend Python

One loop for Python services: decide framework and concurrency model from the workload, scaffold with modern tooling, keep routes thin and logic in services, validate at the edges with Pydantic, test with pytest, then lint, type-check and measure before calling it done. Merged from seven Python skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Starting a new Python API, web app, library or CLI, or restructuring an existing one.
- Adding endpoints, models, auth, error handling or background work to a FastAPI, Django or Flask service.
- Writing or fixing async code (asyncio, async database or HTTP clients).
- Setting up dependencies, tooling and tests (uv, ruff, mypy or pyright, pytest).

**Do not use when:**
- The work is a data pipeline, ETL or analytics job (`data-engineering-and-analytics` domain).
- The work is ML training, fine-tuning or model serving (`ai-ml-engineering` domain).
- The question is schema design or SQL tuning independent of the framework (`data-modeling-and-databases` domain).
- The work is durable workflow orchestration: load `temporal-python-pro` or `dbos-python` (Situational Patterns).

## Core Principles & Behavioural Rules

1. **Fit the project, then the fashion.** In an existing codebase, follow its framework, layout, tools and Python version. For a new project, ask the user's framework preference when it is unclear; do not default to one framework every time.
2. **Choose async from the workload.** I/O-bound with many concurrent waits: async, with async drivers end to end. CPU-bound: sync code plus multiprocessing or a worker. Never call a blocking library inside `async def`.
3. **Thin edges, real services.** Routes and views parse input, call a service, shape the response. Business logic lives in services; data access in models, managers or repositories. Shared resources (DB sessions, current user, settings) come in through dependency injection.
4. **Validate at the boundary.** Pydantic v2 models (or DRF serializers) for every request, response and settings object. Type every public function, parameter and return value; use `X | None` and built-in generics.
5. **Errors are part of the API.** Raise domain exceptions in services; map them to HTTP responses in one handler layer; return a consistent body (error code, message, field details); log server-side with context; never return stack traces.
6. **Secrets and config from the environment.** Settings via `pydantic-settings` or `django-environ`; commit only an `.env.example` with placeholders; `DEBUG` off and a real secret key outside development.
7. **No database query in a loop.** Eager-load relations (`select_related`, `prefetch_related`, SQLAlchemy `selectinload` or `joinedload`), paginate lists, index what you filter on.
8. **Report what was run.** Show the test, lint and type-check commands and their results. Tests written alongside the code show intent, not proof; say so. Report measured coverage and performance; do not quote targets as results.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Requirements.** Establish API-only or full-stack, need for an admin, expected concurrency, the database and drivers, the team's async familiarity, deployment target, and existing code or infrastructure.
*Exit:* a short note naming framework, Python version, concurrency model (async or sync) and database driver, with the reason for each.

**Phase 2: Scaffold or orient.** New project: `uv init`, add runtime dependencies with `uv add`, dev tools with `uv add --dev` (uv records them in `[dependency-groups]`, which are not published with the package), commit `uv.lock`, run everything with `uv run`. Use a `src/<package>/` layout for anything installable; a flat `app/` package is acceptable for a service that is never installed. Group code by layer (routes, services, models, schemas, dependencies) or by feature, one style per project. Existing project: read `pyproject.toml`, the lockfile, settings and one complete request path before changing anything.
*Exit:* `uv run python -c "import <package>"` (or the project's equivalent) succeeds, and the layout is written down.

**Phase 3: Contracts first.** Define request and response models (Pydantic, or DRF serializers) and the error format before writing handlers. For FastAPI, use `Annotated` dependencies and declare `response_model` or return types. For Django, choose models, managers and migrations up front; keep views thin.
*Exit:* models exist and are importable; the OpenAPI schema (FastAPI) or URL map (Django) shows the intended endpoints.

**Phase 4: Implement.** Write services and data access, then wire routes. Async specifics: use `async with` for clients and sessions; create one HTTP client or connection pool per process, not per request; set a timeout on every external call (`asyncio.timeout` on Python 3.11+, or the client's own timeout); bound concurrency with a semaphore or a queue; offload unavoidable blocking calls with `asyncio.to_thread` or an executor; on `CancelledError`, clean up and re-raise. In FastAPI, a plain `def` endpoint runs in a thread pool, which is the right choice for sync drivers. Background work: in-process `BackgroundTasks` only for quick fire-and-forget jobs; a queue (Celery, ARQ, RQ, Dramatiq) when work needs retries, persistence or separate workers.
*Exit:* every endpoint in scope is implemented and returns the declared model or error format.

**Phase 5: Test.** pytest with fixtures for settings, DB session (a test database or transaction rollback), client and an authenticated user. Unit-test services; integration-test endpoints with FastAPI's `TestClient`, or `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")` for async tests (HTTPX does not run lifespan events itself); `pytest-django` for Django. Cover error paths and permissions, not only success. Add property-based tests (Hypothesis) for parsing or calculation logic.
*Exit:* `uv run pytest` passes and its output, with measured coverage if collected, is shown.

**Phase 6: Quality gates.** `uv run ruff check .` and `uv run ruff format --check .`, a type checker (`mypy` or `pyright`) on the package, and a dependency audit if the project has one. Fix or explicitly accept each finding.
*Exit:* each command exits 0, or each remaining finding is listed with the reason it stays.

**Phase 7: Production readiness.** Health endpoint; structured logging with a request ID; settings validated at start-up; database migrations (Alembic or Django migrations) committed and applied in a test run; CORS restricted to known origins; an ASGI or WSGI server configuration (Uvicorn, Gunicorn); a container image if the deployment uses one. Profile before optimising (cProfile, py-spy) and change one thing at a time.
*Exit:* the app starts from a clean checkout with only documented environment variables, and the migration and health checks pass.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Choosing a framework | API-first or ML serving: FastAPI; full-stack, CMS or admin-heavy: Django; very small service or script: Flask | Ask about existing infrastructure and team familiarity before choosing |
| Django project | Fat models with custom managers, thin views, DRF viewsets for APIs, `select_related`/`prefetch_related` everywhere a relation is read | Async views and ASGI only where they help (external calls, WebSockets via Channels); load `django-perf-review` for an N+1 hunt |
| FastAPI auth | OAuth2 password or bearer flow with JWT, dependencies for the current user and role checks, hashed passwords | Keep token signing keys in settings; test unauthorised and forbidden paths |
| Async fan-out (many HTTP or DB calls) | `asyncio.TaskGroup` (3.11+) or `gather` with a semaphore; one shared client | Keep a reference to every task you create with `create_task`; see the async playbook |
| Blocking library in async code | Replace with an async driver (httpx, asyncpg, async SQLAlchemy, redis-py asyncio) or offload with `asyncio.to_thread` | Never `time.sleep` in a coroutine |
| Slow endpoint | Measure first: query count and plan, then a profiler | Load `python-performance-optimization` |
| Library or CLI to publish | `src/` layout, `py.typed`, build backend in `[build-system]`, entry points in `[project.scripts]`, publish to TestPyPI first | Load `python-packaging` |
| Moving from pip, pip-tools or Poetry to uv | Load `uv-package-manager` | Keep the old lock until the uv lock reproduces the environment |
| Durable workflows, sagas, long-running jobs | Load `temporal-python-pro` or `dbos-python` | `dbos-python` is reference only (licence needs review) |
| Pydantic model set or router conventions | Load `pydantic-models-py` (base, create, update, response models) or `fastapi-router-py` | |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Async by default | `fastapi-pro`: write async-first code by default | `python-patterns`: choose async or sync from the workload; plain `def` runs in FastAPI's thread pool | Decide per service and per endpoint from the workload and drivers (Phase 1); async only with async drivers end to end | An `async def` endpoint that calls a blocking driver stalls the event loop for every request, which is worse than sync |
| Project layout | `python-patterns`: a flat `app/` package for a medium API, `src/` only for large applications | `python-development-python-scaffold`: `src/<package>/` for every project type | `src/` for anything installable (libraries, CLIs, packages); either for a deployed service, following the existing project | The `src/` layout stops tests from importing the working tree instead of the installed package; a never-installed service gains little from it |
| Where dev tools are declared | `python-development-python-scaffold`: `[project.optional-dependencies] dev` | `uv-package-manager`: `uv add --dev` | Use `uv add --dev` (`[dependency-groups]`); keep `optional-dependencies` for real user-facing extras | uv's documentation (fetched 2026-11-30, HTTP 200) states dev groups are local-only and not published, whereas extras are published metadata |
| Formatter | `python-fastapi-development`: lint with ruff and black | `python-pro`: ruff replaces black, isort and flake8 | `ruff check` and `ruff format` for new projects; keep black where a project already uses it | One tool removes conflicting rules; changing an existing project's formatter rewrites unrelated lines |
| Coverage target | `python-pro`: tests with coverage above 90% | `python-fastapi-development`: quality gate above 80% coverage | No fixed target; report measured coverage and require tests for every changed path and error branch | Neither number has a stated basis (EG-12), and a coverage figure does not show the error paths are tested |
| Target Python version | `python-pro`: Python 3.12+ | `python-development-python-scaffold`, `python-fastapi-development`: `requires-python >=3.11` | Use the project's version; for a new project, pick a version supported by the deployment platform and every dependency, and state it | Version support changes over time and was not checked this session; the choice must be explicit, not inherited from a template |

Source contradictions (EG-4): `async-python-patterns` recommends `gather()` for concurrent work; the Python asyncio documentation (docs.python.org/3/library/asyncio-task.html, fetched 2026-11-30, HTTP 200) says `TaskGroup` gives stronger safety guarantees because it cancels the remaining tasks when one fails, while `gather` leaves them running. Ruling: prefer `TaskGroup` on 3.11+. `python-patterns`' async test example passes `app=` to `httpx.AsyncClient`; the HTTPX transports documentation (python-httpx.org/advanced/transports/, fetched 2026-11-30, HTTP 200) uses `transport=ASGITransport(app=app)`. Ruling: use the transport form.

Removed while merging: the coverage targets above; `python-pro`'s "fastest package manager" claim (unmeasured); `python-fastapi-development`'s copy-paste prompts and calls to skills outside this domain (`app-builder`, `prisma-expert` and others), kept only as routing where a local equivalent exists; `aioredis`, which `python-patterns` lists as an async Redis client (model-prior that it was folded into redis-py, not verified this session; the merged text names redis-py asyncio only); the `resources/implementation-playbook.md` pointers in `fastapi-pro` and `django-pro`, whose folders contain no such file.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Async patterns: gather, tasks, timeouts, async context managers and iterators, producer-consumer, semaphores, locks, pitfalls, async tests | `skills/4. Development/Frontend/async-python-patterns/resources/implementation-playbook.md` | manual |
| FastAPI layered template: config, async database session, repositories, services, endpoints, security, test fixtures | `skills/4. Development/Frontend/fastapi-templates/resources/implementation-playbook.md` | manual |
| Profiling (cProfile, line_profiler, memory_profiler, py-spy) and optimisation patterns | `skills/4. Development/Backend/python-performance-optimization/resources/implementation-playbook.md` | manual |
| uv install, environments, dependencies, lockfiles, CI and Docker use | `skills/4. Development/Frontend/uv-package-manager/resources/implementation-playbook.md` | manual |
| Packaging, `pyproject.toml` examples, CLI entry points, build and publish | `skills/4. Development/Frontend/python-packaging/resources/implementation-playbook.md` | manual |
| Project scaffolds for FastAPI, Django, library and CLI | `skills/4. Development/Backend/python-development-python-scaffold/SKILL.md` | manual |
| Temporal workflows in Python | `skills/6. Infrastructure/DevOps/temporal-python-pro/SKILL.md` | manual |
| Every other skill in this domain | `skills/0. Domains/python/backend-python/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds attributions only.

| Skill | Repo Path | Source | Licence | Role |
|---|---|---|---|---|
| `python-patterns` | `skills/4. Development/Backend/python-patterns` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `python-pro` | `skills/4. Development/Backend/python-pro` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `python-development-python-scaffold` | `skills/4. Development/Backend/python-development-python-scaffold` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `fastapi-pro` | `skills/4. Development/Frontend/fastapi-pro` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `django-pro` | `skills/6. Infrastructure/DevOps/django-pro` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `python-fastapi-development` | `skills/4. Development/Backend/python-fastapi-development` | personal | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `async-python-patterns` | `skills/4. Development/Frontend/async-python-patterns` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
