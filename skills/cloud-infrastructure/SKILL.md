---
name: cloud-infrastructure
description: "Design, write, review and safely change cloud infrastructure as code: Terraform or OpenTofu modules, environments, remote state and locking, version constraints, testing and plan/apply pipelines, plus Kubernetes manifests and Helm charts, across AWS and GCP. Use when the user asks to provision cloud resources, write or review Terraform, structure modules or environments, set up a state backend, test IaC, design a cloud architecture, or create Kubernetes manifests or a Helm chart. Do not use for Azure SDK manuals, CI/CD pipelines and container builds in general, monitoring and incident response, or application code."
kind: domain-merged
purpose: ship-and-operate
stack: cloud-gcp-k8s
license: CC-BY-4.0 AND Apache-2.0
source: curated-consolidation
merged_from_count: 8
---

# Cloud Infrastructure

One loop for infrastructure as code: learn the workload's requirements, design the smallest architecture that meets them, express it in versioned, tested modules or manifests, validate statically, show the plan or diff, and change real infrastructure only with approval. Merged from eight Terraform, cloud architecture and Kubernetes skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Cloud resources (network, compute, databases, storage, clusters) must be provisioned or changed.
- Terraform or OpenTofu code must be written, reviewed, refactored, tested or upgraded.
- Modules, environments, remote state, locking or version constraints need structuring.
- A cloud architecture must be designed for scalability, resilience, security and cost.
- Kubernetes manifests (Deployment, Service, ConfigMap, Secret, PVC, StatefulSet) or a Helm chart must be created or reviewed.

**Do not use when:**
- The work is Azure SDK usage (azure-sdks) or Azure Container Apps deployment (`azd-deployment` in `REFERENCES.md`).
- The work is CI/CD, Docker images or release automation in general (devops-ci-cd-and-containers).
- The work is monitoring, alerting or an incident (observability-and-incidents).
- A one-off manual change with no IaC is wanted: say that it will drift from code, then use the provider's own tools.
- Detailed service-mesh, serverless, Firebase, CDK, CloudFormation, hybrid networking or cost-cleanup work: see `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Never change real infrastructure without explicit approval.** `apply`, `destroy`, `kubectl apply` without `--dry-run`, `helm install` or `upgrade`, state surgery (`import`, `state mv`, `state rm`) and `force-unlock` each need the user's go-ahead for that environment. Approval for one environment does not extend to another.
2. **Plan before apply, and apply what was planned.** Show the plan or diff, call out every destroy or replace, and apply the saved plan that was reviewed.
3. **State is critical infrastructure.** Remote backend, locking on, encryption at rest, access restricted, never committed to Git.
4. **No secrets in code, variables, state or Git.** Use a secret manager; mark sensitive variables and outputs `sensitive = true`; for Kubernetes, use an external secret mechanism rather than plain Secrets in Git.
5. **Separate environments from modules.** Reusable modules hold no environment values; environments compose modules.
6. **Stable identity.** Prefer `for_each` over `count` whenever items may be reordered or removed; use `moved` blocks to refactor without destroy and recreate.
7. **Pin deliberately and commit the lock file** (`.terraform.lock.hcl`).
8. **Least privilege and secure defaults.** No default VPC, no `0.0.0.0/0` ingress without a stated reason, encryption at rest on, containers non-root.
9. **No invented costs or capacities.** Give cost figures only from a pricing calculator or billing data used this session, with inputs stated; otherwise list the cost drivers.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Requirements and current state.** Read existing IaC, state backend configuration, environments and provider versions before proposing anything. Establish: workload type (stateless or stateful), scale and availability needs, security and compliance constraints, environments, target cloud and region, budget, and who approves changes.
*Exit:* a requirements list with each item known or assumed, and an inventory of what IaC already manages.

**Step 2: Design.** Choose managed services that fit the workload; design for failure (multi-zone where availability needs it, graceful degradation, backups); apply least-privilege IAM and network segmentation; plan observability from the start; record lock-in and trade-offs, with an ADR for hard-to-reverse choices.
*Exit:* a design naming each component, why it was chosen over a simpler alternative, and its cost drivers.

**Step 3: Structure the code.** Hierarchy: resource module (one logical group, such as VPC and subnets) inside an infrastructure module (one purpose in one region or account) inside a composition (the whole estate). Layout: `environments/<env>/` and `modules/<name>/` with `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`, `examples/minimal` and `examples/complete` (examples double as test fixtures), and `tests/`.
*Exit:* a directory plan where no module contains environment-specific values.

**Step 4: Write it.**
- Naming: `this` for a module's single resource of a type; descriptive names otherwise; context-prefixed variables (`vpc_cidr_block`, not `cidr`).
- Block order: `count` or `for_each` first, then arguments, `tags`, `depends_on`, `lifecycle` last. Variables: `description`, `type`, `default`, `validation`, `nullable`.
- Every variable and output has a description; explicit types; validation for constrained inputs; `optional()` for optional object attributes.
- Tag consistently, for example with the provider's `default_tags`.
- Versions: in root modules, bound each provider with `~>` (lower and upper bound); in reusable modules, set only minimum provider versions (`>=`) so callers can upgrade; pin third-party module versions exactly in production.
- Backend: remote state with locking and encryption. On the S3 backend, use `use_lockfile = true`; DynamoDB locking (`dynamodb_table`) is deprecated and kept only while migrating.
*Exit:* `terraform fmt -check` and `terraform validate` pass.

**Step 5: Test.** Choose by need: static checks (`fmt`, `validate`, `tflint`) for every change; security scanning (`trivy config .`, `checkov -d .`) before review; native `terraform test` (Terraform or OpenTofu 1.6 and later) for module logic, with mock providers (1.7 and later) to avoid creating resources; Terratest or real-infrastructure tests only for complex integration, in a test account, tagged and cleaned up afterwards. In native tests, `command = plan` checks inputs; `command = apply` is needed for computed values and set-type blocks, which cannot be indexed with `[0]`.
*Exit:* the chosen test layers pass, with their commands and results reported.

**Step 6: Plan and review.** Run `terraform plan -out=<file>` for the target environment. Report counts of add, change and destroy, and list every destroy or replace with its cause. Check for drift.
*Exit:* the plan is shown and the user has explicitly approved or declined it.

**Step 7: Apply and verify.** Apply only the approved saved plan, only in the approved environment. Then verify: a follow-up plan shows no changes, and the resources answer as expected.
*Exit:* a clean follow-up plan, or a failure reported with its output and no retries beyond what the user approved.

**Step 8: Automate.** In CI: validate, test, plan on pull requests (plan output in the review), apply on merge with an approval gate for production. Run cheap tests on every pull request and real-infrastructure tests only on the main branch.
*Exit:* the pipeline runs validate and plan, and production apply requires approval.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| New Kubernetes workload | Deployment (StatefulSet with headless Service and PVC template if stateful), Service, ConfigMap, Secret reference | Requests and limits, liveness and readiness probes, a specific image tag (never `:latest`), consistent labels; replica count from the availability need |
| Pod security | Non-root, drop all capabilities, read-only root filesystem, no privilege escalation, seccomp profile | Enforce with Pod Security Standards |
| Validate manifests | `kubectl apply --dry-run=client`, then `--dry-run=server` against the cluster; linters such as kube-score or kube-linter | A server dry run reads the cluster: confirm the context first |
| New Helm chart | `Chart.yaml` with semantic chart and app versions; documented `values.yaml`; helpers in `_helpers.tpl`; conditions for optional resources; `NOTES.txt` | Pin dependency versions; per-environment values files |
| Validate a chart | `helm lint`, `helm template` with each environment's values, `helm install --dry-run --debug` | Use the chart's `validate-chart.sh` only after reading it |
| Refactor resource addresses | `moved` blocks (Terraform 1.1 and later) | Never destroy and recreate to rename |
| Bring existing resources under IaC | `import` blocks or `terraform import`, then plan until it shows no changes | State operation: needs approval |
| Stuck state lock | Confirm no other run is active, then `terraform force-unlock <LOCK_ID>` with approval | Never unlock to get past a lock you did not investigate |
| Secret in state | Write-only arguments (Terraform 1.11 and later) or a secret-manager reference | State is readable by anyone with backend access |
| Terraform or OpenTofu | Both work with this workflow; follow what the repo uses | Check feature availability against the version in `versions.tf` |
| Multi-cloud or hybrid | Justify each extra provider by a requirement (lock-in, data residency, existing estate) | Detail is in `REFERENCES.md` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| `count` or `for_each` for repeated resources | `terraform-module-library`: VPC example builds subnets with `count` over a list | `terraform-skill`, `terraform-aws-modules`: `for_each` where identity matters; `count` only for on/off toggles | `for_each` for collections; `count` for a boolean toggle | Removing one item from a `count` list shifts indexes and recreates the resources after it |
| Module testing | `terraform-module-library`: test modules with Terratest | `terraform-skill`: native `terraform test` on 1.6 and later; Terratest for complex integration only | Native tests with mocks first; Terratest or real infrastructure only where integration needs it | Native tests need no separate language toolchain and mocks create no resources |
| Provider version constraints | `terraform-skill`: `~> 5.0` described as "5.0.x only", and providers pinned to a major version everywhere | Terraform documentation (fetched 2026-11-30, HTTP 200): `~>` lets only the right-most component increase, so `~> 5.0` allows any 5.x; reusable modules should set only minimum versions | Root modules: `~>` bounds; reusable modules: `>=` minimums; commit the lock file | The vendor documentation outranks the member; the member's reading would let minor upgrades in unexpectedly |
| S3 state locking | `terraform-aws-modules`: S3 with a DynamoDB lock table | Terraform S3 backend documentation (fetched 2026-11-30, HTTP 200): `use_lockfile` is the S3-native option; DynamoDB locking is deprecated | `use_lockfile = true`; keep `dynamodb_table` only during migration from older versions | The member's advice predates the deprecation |
| Resource naming | `terraform-module-library`: `main` for primary resources | `terraform-skill`: `this` for singletons, descriptive names otherwise, avoid `main` | `this` for singletons; descriptive names otherwise | `main` says nothing about the resource and is not the common module convention |
| Who applies | `terraform-infrastructure`: phases run from setup to applied, tested infrastructure without a stop | `terraform-specialist`: always review the plan before applying; `terraform-skill`: approvals for production | The agent stops at the plan; apply needs the user's approval per environment | Applying changes real, sometimes billable or destructive, resources |
| Cost estimates | `cloud-architect`: include cost estimates in designs | Repository contract (AGENTS.md EG-12): no figures without a basis | List cost drivers; give figures only from a pricing tool or billing data used this session, with inputs | An estimate from memory is invented precision |
| Replica count | `k8s-manifest-generator`: three replicas for a stateless web app | `k8s-manifest-generator` best practice: set replicas from availability needs | Replicas from the stated availability need and zone layout | A fixed count ignores the workload |

Removed while merging: `terraform-skill`'s pointers to guide files that are not in its folder (Testing Frameworks, Module Patterns, CI/CD Workflows, Security & Compliance, Quick Reference), and its cost labels per testing approach; `terraform-module-library`'s and `cloud-architect`'s pointers to a `resources/implementation-playbook.md` that does not exist in their folders; `terraform-infrastructure`'s copy-paste prompts and routing to skills outside this domain; `cloud-architect`'s vendor and tool catalogue, which adds no procedure.

## Reference Layer (On-Demand Manuals & Scripts)

Member scripts are unreviewed: read them before running, and run them only with the user's consent.

| Need | Repo Path | Kind |
|---|---|---|
| AWS module contents (VPC, EKS, RDS, S3) | `skills/6. Infrastructure/Cloud/terraform-module-library/references/aws-modules.md` | manual |
| Full Terraform guidance (naming, testing, versions, features by version) | `skills/6. Infrastructure/Other/terraform-skill/SKILL.md` | manual |
| Kubernetes manifest walkthrough and patterns | `skills/7. Security/Other/k8s-manifest-generator/resources/implementation-playbook.md` | manual |
| Deployment and Service field references | `skills/7. Security/Other/k8s-manifest-generator/references/deployment-spec.md` | manual |
| Service spec reference | `skills/7. Security/Other/k8s-manifest-generator/references/service-spec.md` | manual |
| Deployment, Service and ConfigMap templates | `skills/7. Security/Other/k8s-manifest-generator/assets/deployment-template.yaml` | template |
| Helm chart walkthrough, hooks and multi-environment values | `skills/6. Infrastructure/Containers/helm-chart-scaffolding/resources/implementation-playbook.md` | manual |
| Helm chart layout | `skills/6. Infrastructure/Containers/helm-chart-scaffolding/references/chart-structure.md` | manual |
| Chart and values templates | `skills/6. Infrastructure/Containers/helm-chart-scaffolding/assets/values.yaml.template` | template |
| Chart validation script | `skills/6. Infrastructure/Containers/helm-chart-scaffolding/scripts/validate-chart.sh` | script |

Every other skill assigned to this domain (AWS serverless, Cloud Run, Firebase, service meshes, networking, cost optimisation, CDK, CloudFormation and more) is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and Apache License 2.0 for the parts derived from the Apache-2.0 member, whose licence text is in `NOTICE.md` in this folder. Changes from that member: rewritten, condensed and merged; version-constraint and locking advice corrected against vendor documentation.

| Member Slug | Repo Path | Licence | Attribution (from the ledger) | Role |
|---|---|---|---|---|
| `terraform-skill` | `skills/6. Infrastructure/Other/terraform-skill` | Apache-2.0 | https://github.com/antonbabenko/terraform-skill (the skill states Copyright 2026 Anton Babenko) | merged |
| `terraform-specialist` | `skills/6. Infrastructure/DevOps/terraform-specialist` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `terraform-module-library` | `skills/6. Infrastructure/Cloud/terraform-module-library` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `terraform-aws-modules` | `skills/6. Infrastructure/Cloud/terraform-aws-modules` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `terraform-infrastructure` | `skills/6. Infrastructure/Cloud/terraform-infrastructure` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `cloud-architect` | `skills/6. Infrastructure/Cloud/cloud-architect` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `k8s-manifest-generator` | `skills/7. Security/Other/k8s-manifest-generator` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `helm-chart-scaffolding` | `skills/6. Infrastructure/Containers/helm-chart-scaffolding` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
