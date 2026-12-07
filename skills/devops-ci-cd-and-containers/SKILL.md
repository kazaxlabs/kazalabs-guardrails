---
name: devops-ci-cd-and-containers
description: "Design and fix CI/CD pipelines (GitHub Actions, GitLab CI), build and harden Docker images and Compose stacks, set up GitOps with Argo CD or Flux, and ship releases safely with approval gates, rolling, blue-green or canary strategies, feature flags, verification and rollback. Use when the user mentions CI, CD, a pipeline, a workflow file, Docker, a Dockerfile, Compose, GitOps, a deploy, a release or a rollback. For a pre-deploy audit of a live cloud project use pre-deployment-review. Do not use for provisioning cloud infrastructure or for running an incident."
kind: domain-merged
purpose: ship-and-operate
stack: agnostic
license: "CC-BY-4.0"
source: curated-consolidation
merged_from_count: 7
---

# DevOps, CI/CD and Containers

One path from commit to production: build an immutable artefact once, test and scan it, promote the same artefact through environments behind gates, release with a strategy that can be undone, verify against real signals, and roll back fast when they go wrong. Merged from seven skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Writing, reviewing or debugging a CI/CD workflow (GitHub Actions, GitLab CI, Azure Pipelines and similar).
- Writing or hardening a Dockerfile, a `.dockerignore` or a Compose file.
- Setting up GitOps (Argo CD, Flux) and environment promotion for Kubernetes.
- Choosing a release strategy, adding approval gates, or planning verification and rollback.

**Do not use when:**
- The project is about to go live and needs an evidence-gated audit of auth, data rules and the live target: use `pre-deployment-review`.
- The task is provisioning cloud resources, Terraform or Helm charts for a cluster (cloud-infrastructure domain).
- Production is down and users are affected: use `observability-and-incidents`, then return here for the rollback mechanics.

## Core Principles & Behavioural Rules

1. **Build once, promote the same artefact.** Tag images with the commit SHA; staging and production run the identical digest with environment-specific configuration.
2. **Pin everything that can move.** Base images, CI actions, tool versions and dependencies are pinned to a version or digest, never `latest` or a branch.
3. **Secrets never live in Git, images or logs.** Use the CI secret store, build-time secret mounts, Docker or Compose secrets, or an external secret manager; give jobs the least permissions they need.
4. **Every production change has a tested way back.** Write the rollback before the deploy and exercise it before it is needed.
5. **Automate the path, gate the risk.** Builds, tests, scans and deploys are scripted end to end; production promotion has an explicit gate (approval, automated analysis, or both).
6. **Small, frequent, one change at a time.** Separate infrastructure, schema and code changes so a failure has one suspect.
7. **Verify with real signals, then confirm.** Health endpoint, error logs, key user flows and performance after every deploy, watched by someone who can roll back.
8. **Show the failure.** Never suppress build or validation errors (`2>/dev/null`, `|| true`) in a check; a check that cannot fail proves nothing.
9. **Read the existing setup first.** Match the project's CI platform, Dockerfile conventions and orchestration before adding anything.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Inventory.** Find the CI files, Dockerfiles, Compose files, deploy manifests, environments and secret stores. Note the platform and what deploys where.
*Exit:* a short map of source to build to environments to production, with owners.

**Step 2: Design the stages.** Source, build (compile, package, containerise), test (unit, integration, security scans of code and image), deploy to staging, integration and smoke tests, production gate, production deploy, verification, rollback path. Use job dependencies so a failed stage stops the line.
*Exit:* a written stage list where each stage names the command that decides pass or fail.

**Step 3: Build the image.** Multi-stage Dockerfile: dependencies copied and installed before source so layers cache; a minimal runtime stage (slim, distroless or scratch as the stack allows); a non-root user with a fixed UID; a `HEALTHCHECK` or orchestrator probe; a `.dockerignore` that excludes VCS data, secrets and build output. Pass build secrets with secret mounts, not `ARG` or `ENV`. In Compose, gate startup on `depends_on: condition: service_healthy`, split networks by tier, use named volumes for data and `*_FILE` secrets, and set resource limits.
*Exit:* `docker build` succeeds with output shown, an image scan (for example `trivy image` or `docker scout`) has run, and the container starts and passes its health check.

**Step 4: Write the pipeline.** GitHub Actions: pinned actions, a top-level least-privilege `permissions:` block, dependency caching, matrix builds where versions matter, reusable workflows for shared steps, `environment:` with required reviewers for production. GitLab CI: stages, pinned images, `cache` per lockfile, `artifacts` for build output, `environment:` and `when: manual` for production, merge-request pipelines, child pipelines for monorepos. Keep secrets in masked, protected CI variables.
*Exit:* the pipeline runs green on a branch, and a deliberately broken test makes it red.

**Step 5: Choose a release strategy.**
- Rolling: default for stateless services; set surge and unavailability limits.
- Blue-green: high-risk changes needing instant switch-back; costs a second environment while both run.
- Canary: changes needing validation on real traffic; shift traffic in steps with analysis between them (needs a mesh, ingress weights or a rollout controller).
- Feature flags: deploy dark and release separately; the fastest rollback for code paths.
*Exit:* the chosen strategy, its rollback command, and the signals that decide promotion are written down.

**Step 6: GitOps (Kubernetes).** Desired state in Git, pulled and continuously reconciled by Argo CD or Flux. Separate app and infrastructure paths per environment, use app-of-apps or Kustomize overlays, promote by pull request, keep secrets sealed or external. Auto-sync staging; gate production.
*Exit:* a change merged to Git appears in the cluster, and reverting the commit restores the previous state.

**Step 7: Deploy, verify, confirm or roll back.** Before: tests green, build reviewed, environment variables and secrets verified, migrations ready and backwards compatible, backup taken where data changes, rollback written, team told, monitoring open. During: watch it. After: health endpoint, error logs, key user flows, latency. If the service is down or critical errors appear and the deploy is the suspect, roll back first and debug afterwards.
*Exit:* verification results recorded with the commands run, and the deploy either confirmed or rolled back.

## Situational Patterns

| Situation | First technique | Notes |
|---|---|---|
| Slow pipeline | Cache by lockfile hash, parallelise independent jobs, build images with layer cache | Measure before and after; report the run times you saw |
| Flaky CI job | Rerun once to classify, then treat as a bug: isolate the test, pin the environment | Never add blind retries to hide it |
| Image too large | Multi-stage build, smaller runtime base, `.dockerignore`, inspect with `docker history` | Do not drop needed CA certificates or timezone data |
| Container runs as root or leaks secrets | Non-root user, read-only root filesystem, dropped capabilities, secret mounts | Check `docker history` for secrets baked into layers |
| Monorepo | Path filters (Actions) or child pipelines (GitLab) per package | Shared steps as reusable workflows |
| Static site or simple app | Platform git-push deploys (Vercel, Netlify, Railway, Render, Fly.io) | Rollback is redeploying the previous build; see `vercel-deployment` |
| Database migration in the release | Expand, migrate, contract across separate deploys | Code must run against both schemas during the rollout |
| Production approval | GitHub `environment` required reviewers, GitLab `when: manual` with protected environments, Azure `ManualValidation` | A delayed job is a wait, not a review |
| Rollback by platform | Kubernetes `kubectl rollout undo` or revert the GitOps commit; Docker previous image tag; PaaS redeploy previous build | Revert in Git too, or reconciliation re-applies the bad state |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Human gates | `deployment-engineer`: automate everything, no manual deployment steps or human intervention | `deployment-pipeline-design`, `gitops-workflow`: manual approval gate before production; no auto-sync to production without approvals | Automate every step; keep an explicit production gate, which may be automated analysis where the team has trustworthy signals | Automation removes error-prone manual steps; the gate is a decision, not a manual step |
| Pinning CI actions | `github-actions-templates` best practice: use specific versions, not `latest` | `github-actions-templates` security example: `trivy-action@master`, `snyk/actions/node@master` | Never reference a branch; pin to a release tag at least, and to a full commit SHA for third-party actions where the team requires immutability | A branch reference runs whatever is pushed next, inside a job that holds secrets |
| Day of the week | `deployment-procedures`: do not deploy on Friday | `deployment-engineer`: fast feedback, frequent automated deploys | Deploy when someone who can roll back is watching, whatever the day; avoid releases right before nobody is available | The risk is an unwatched deploy, not the date |
| First move when a deploy breaks production | `deployment-procedures` emergency steps: restart if unclear, then roll back | `deployment-procedures` rollback principles and `deployment-pipeline-design`: roll back first, automated rollback on failure | If a recent deploy is the suspect, roll back first; restart only when nothing changed | A restart keeps the bad version running and costs time |
| Validation output | `docker-expert`: validation commands with `2>/dev/null` and success echoes | `deployment-procedures`: verify, trust but verify | Run checks with errors visible and exit codes checked | A suppressed error turns a failed build into a reported success |

Removed while merging: `deployment-procedures`' fixed verification windows and its performance-degradation rollback threshold; example canary weights and pause durations presented as defaults (`deployment-pipeline-design`); fixed Compose resource limits and health-check timings presented as production-ready (`docker-expert`), all without a measured basis. Also removed: `docker-expert`'s hand-offs to agents that do not exist in this library, and the playbook and asset files that `deployment-pipeline-design`, `gitlab-ci-patterns` and `github-actions-templates` point to but do not contain.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Argo CD installation and set-up | `skills/6. Infrastructure/Containers/gitops-workflow/references/argocd-setup.md` | manual |
| Argo CD and Flux sync policies | `skills/6. Infrastructure/Containers/gitops-workflow/references/sync-policies.md` | manual |
| GitHub Actions workflow patterns (test, image, Kubernetes deploy, matrix, approvals) | `skills/1. Architecture/Patterns/github-actions-templates/SKILL.md` | manual |
| GitLab CI patterns (Docker, multi-environment, Terraform, child pipelines) | `skills/6. Infrastructure/DevOps/gitlab-ci-patterns/SKILL.md` | manual |
| Dockerfile and Compose hardening examples | `skills/7. Security/Protection/docker-expert/SKILL.md` | manual |
| Approval-gate and strategy examples (rolling, blue-green, Argo Rollouts canary) | `skills/6. Infrastructure/DevOps/deployment-pipeline-design/SKILL.md` | manual |
| Evidence-gated pre-deploy review (Core skill, read, not merged) | `skills/6. Infrastructure/DevOps/pre-deployment-review/SKILL.md` | manual |
| Example CI workflow for the pre-deploy review | `skills/6. Infrastructure/DevOps/pre-deployment-review/references/ci-workflow.yml` | example |
| CI/CD workflow automation playbook | `skills/7. Security/Other/cicd-automation-workflow-automate/resources/implementation-playbook.md` | manual |

All other assigned skills are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No member is MIT, Apache-2.0 or BSD, so `NOTICE.md` holds no licence text.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `deployment-pipeline-design` | `skills/6. Infrastructure/DevOps/deployment-pipeline-design` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `deployment-engineer` | `skills/6. Infrastructure/DevOps/deployment-engineer` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `deployment-procedures` | `skills/6. Infrastructure/DevOps/deployment-procedures` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `github-actions-templates` | `skills/1. Architecture/Patterns/github-actions-templates` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `gitlab-ci-patterns` | `skills/6. Infrastructure/DevOps/gitlab-ci-patterns` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `gitops-workflow` | `skills/6. Infrastructure/Containers/gitops-workflow` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `docker-expert` | `skills/7. Security/Protection/docker-expert` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
