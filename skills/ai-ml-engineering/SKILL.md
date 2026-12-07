---
name: ai-ml-engineering
description: "Build, train, evaluate, ship and monitor machine-learning and LLM-backed systems: classical ML with scikit-learn, training and fine-tuning pipelines, experiment tracking, model registries, model serving, drift monitoring, and reliable typed output from LLM APIs. Use when the user says train a model, build an ML pipeline, MLOps, deploy or serve a model, set up experiment tracking, detect drift, add an LLM feature to an app, or get JSON or typed objects from an LLM. Do not use for designing agents or prompt strategy (ai-agent-and-llm-design), general data pipelines or dashboards (data-engineering-and-analytics), or cloud infrastructure with no ML in it (cloud-infrastructure)."
kind: domain-merged
purpose: build-and-integrate
stack: ai-llm
license: "CC-BY-4.0 AND BSD-3-Clause"
source: curated-consolidation
merged_from_count: 7
---

# AI and ML Engineering

One lifecycle for models in production: frame the task and its metric, version the data, train reproducibly, validate against a baseline, roll out gradually, monitor for drift, and treat every LLM response as untrusted input until it validates. Merged from seven skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Training a classical or deep-learning model, or fine-tuning one, and the work has to be reproducible.
- Building or repairing an ML pipeline: ingestion, validation, features, training, evaluation, deployment.
- Setting up experiment tracking, a model registry, promotion between stages, or rollback.
- Serving a model (real-time, batch or streaming) and monitoring it for drift and degradation.
- Adding an LLM call to an application where the output feeds code: extraction, classification, typed objects.

**Do not use when:**
- The work is agent architecture, multi-agent design, RAG strategy or prompt design as such: `ai-agent-and-llm-design`.
- The task is a data pipeline, dashboard or analytics question with no model in it: `data-engineering-and-analytics`.
- It is cluster, network or IaC work with no ML-specific concern: `cloud-infrastructure`.
- A vendor manual covers the exact SDK call: use the Reference Layer (Claude API, Hugging Face Jobs, Transformers.js) instead of guessing parameters.

## Core Principles & Behavioural Rules

1. **Metric and baseline before model.** Agree the task, the evaluation metric and a simple baseline with the user before training anything. A model is "better" only against that baseline, on held-out data.
2. **No leakage.** Split first. Fit every transform (scaling, encoding, imputation, feature selection) on the training split only and apply it to validation and test. Put preprocessing and model in one pipeline object so cross-validation refits the transforms per fold.
3. **Version everything that changes the result.** Data snapshot, code commit, config, random seeds and the produced model artifact are recorded together for every run. A result that cannot be reproduced from its record is not a result.
4. **The serving transform is the training transform.** Ship the fitted preprocessing with the model (same pipeline, or a shared feature store definition), never a reimplementation. Training-serving skew is a bug, not a tuning issue.
5. **Each pipeline stage is independently runnable, idempotent and observable.** Re-running a stage is safe; each stage logs its inputs, outputs and metrics; failures retry or alert.
6. **Roll out gradually, keep a rollback.** A new model goes shadow, then canary, then full, with an automated or one-command rollback to the previous registry version.
7. **LLM output is untrusted until validated.** Use schema-constrained output where the provider supports it, validate in application code anyway, retry with the validation error, and log input, raw output, parsed result and error.
8. **No invented targets or model names.** Latency, uptime, drift and accuracy thresholds come from the user's requirements or a measured baseline, stated with N and configuration. Model IDs and SDK parameters come from the vendor's current docs, not from memory or skill text.
9. **Data protection.** Do not send sensitive data to an external model without approval; keep keys in environment variables or a secret manager.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason (for example, an LLM extraction feature has no training step).

**Step 1: Frame.** Write down the prediction or generation task, the input and output contract, the metric (balanced data: accuracy or F1; imbalanced: precision, recall, ROC AUC or balanced accuracy; cost-sensitive: a custom scorer), the baseline, and the serving mode (real-time, batch, streaming).
*Exit:* the user has seen the metric, the baseline and what "good enough" means, or the assumption is written down if they are away.

**Step 2: Data.** Ingest, validate (schema, ranges, missing values, duplicates, label balance) with a validation library or explicit checks, and version the snapshot (DVC, lakeFS or the platform's dataset versioning). Split with stratification for classification and by time for temporal data.
*Exit:* a versioned dataset, a validation report, and fixed splits that later steps reuse.

**Step 3: Train reproducibly.** Build one pipeline (preprocessing plus model); set seeds; log params, metrics and artifacts to an experiment tracker (MLflow, Weights & Biases or equivalent). Start with the simplest model that can beat the baseline; tune hyperparameters with cross-validated search on the training split only. Scale features for SVM, KNN, neural networks, PCA, regularised linear models and k-means; tree models and Naive Bayes do not need it.
*Exit:* a tracked run that a second invocation from the same record reproduces.

**Step 4: Validate.** Evaluate once on the untouched test split; compare against the baseline and the current production model; check slices for bias and the failure cases the user cares about; add model tests (invariance, directional expectations) and data-transform unit tests. Register the model with its lineage.
*Exit:* a written comparison against baseline and incumbent, on stated N, and a registry entry in a staging stage.

**Step 5: Deploy.** Package the model with its fitted transforms; serve through the platform the project already uses (FastAPI, TorchServe, BentoML, KServe, a managed endpoint) or a batch job. Promote dev to staging to production through the registry; run shadow, then canary, with rollback ready. Gate the CI pipeline on the Step 4 checks.
*Exit:* production traffic served by the new version, the previous version one command away, and the gate result recorded.

**Step 6: Monitor and retrain.** Track latency, throughput and errors; prediction distribution; input feature drift (for example KS test or PSI per feature); and, once labels arrive, live accuracy. Alert on thresholds agreed in Step 1. Retrain on a schedule or on a drift trigger through the same pipeline, never by hand.
*Exit:* dashboards and alerts exist, and a retraining run has been triggered at least once end to end.

**LLM feature path (Steps 1, 5, 6 apply; replace 2 to 4 with this):** define the target schema with a type and a description for every field and enums for categorical values; choose the provider's constrained method (see Situational Patterns); validate with Pydantic `model_validate()` or Zod `.parse()`; on failure resend the input, the failed output and the error, with a capped retry count; check for refusals before reading the parsed value; log every call. Evaluate on a fixed set of real inputs with known answers before shipping, since valid structure does not mean correct values.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Tabular classification or regression | scikit-learn `Pipeline` with a `ColumnTransformer` (scale numeric, one-hot categorical) and `GridSearchCV` or randomised search | Report `classification_report` on the test split once |
| `ConvergenceWarning` | Scale features, then raise `max_iter` | Do not silence the warning |
| Overfitting (train good, test poor) | Regularise, simplify the model, cross-validate | Check for leakage first |
| Dataset too large for memory | `SGDClassifier` or `MiniBatchKMeans`; batch or out-of-core loading | Or move to Spark, Dask or Ray |
| Fine-tuning an LLM (SFT, DPO, GRPO) | TRL on managed GPUs; save to the Hub on every checkpoint | Hugging Face manuals in the Reference Layer |
| Pipeline needs orchestration | Start linear (data, train, evaluate, deploy) in the scheduler the team runs (Airflow, Dagster, Kubeflow, Prefect) | Add tuning, A/B and multi-model stages only when needed |
| OpenAI structured output | `response_format` with `json_schema` and `strict: true`; every object needs `additionalProperties: false` | `json_object` mode guarantees syntax, not schema |
| Anthropic structured output | Native schema-constrained output where current docs show it for the model; otherwise one tool with the schema as `input_schema` and a forced `tool_choice`, then read the `tool_use` block, not the text | See Conflicts & Rulings |
| Gemini structured output | `responseSchema` with `responseMimeType: "application/json"` | Check the current API reference |
| Local models | Grammar or JSON-schema constrained decoding (llama.cpp GBNF, vLLM) | Validate anyway |
| Input longer than the context window | Chunk, extract per chunk, merge in code | Do not trust a truncated read |
| Model degrading in production | Compare live feature distributions to training; check upstream schema changes | Retrain through the pipeline |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How to organise pipeline work | `machine-learning-ops-ml-pipeline`: one subagent per phase (data engineer, data scientist, ML engineer, MLOps, observability) passing outputs forward | `ml-pipeline-workflow`: one workflow, progressive levels starting from a linear pipeline | Run the phases in one session as Steps 1 to 6; split across agents only when the user asks or the work is truly parallel | The phase list is useful; spawning five agents by default costs context and handoff loss with no gain on most tasks |
| Where preprocessing lives | `scikit-learn`: inside the model pipeline, fitted on training data only | `ml-engineer`, `mlops-engineer`: in a feature store or separate feature pipeline | Either, provided the fitted transform is versioned with the model and the same definition serves training and inference | Both prevent different failures (leakage vs skew); the rule that matters is one definition, fitted on train only |
| First deployment strategy | `ml-pipeline-workflow`: start with shadow, then canary | `machine-learning-ops-ml-pipeline`: blue-green, canary, shadow or A/B as alternatives | Shadow, then canary, then full; blue-green when the platform cannot mirror traffic; A/B only when the goal is a business-metric comparison | Shadow exposes no user to an unvalidated model; the others remain valid under stated constraints |
| Fixed success targets | `machine-learning-ops-ml-pipeline`: preset uptime, latency, drift-detection and spot-usage figures | `ml-engineer`, `ai-engineer`: clarify requirements and success metrics with the user | Targets come from the user's requirements or a measured baseline | The preset figures were unmeasured; AGENTS.md EG-12 forbids invented precision |
| Anthropic structured output method | `llm-structured-output`: force a tool call and read its `tool_use` input | `claude-api` (reference, vendor): native structured outputs via `output_config.format` or `client.messages.parse()` | Use the native method when the current vendor docs list it for the model in use; fall back to a forced tool call otherwise | The vendor file is newer and primary; the docs page could not be fetched this session (connection reset), so check it before relying on either |
| Model names in guidance | `ai-engineer`, `llm-structured-output`: name specific model versions in examples | `claude-api` (reference): defaults to a named current model | Name no model ID in merged text; read the vendor's current model list at use time | Model lists change faster than skills; a stale ID fails at request time |

Removed while merging: `machine-learning-ops-ml-pipeline`'s Success Criteria percentages and latency, uptime, rollback-time and spot-usage targets (unmeasured); `ml-engineer`'s throughput figure in an example request; `llm-structured-output`'s field-count and nesting-depth accuracy claims (unmeasured); the long tool and vendor capability lists of `ml-engineer`, `mlops-engineer`, `ai-engineer` and `machine-learning-ops-ml-pipeline` (catalogue, not procedure). `ml-pipeline-workflow` points to `references/` and `assets/` files, `scikit-learn` to `references/` files, and `ml-engineer`, `mlops-engineer` and `machine-learning-ops-ml-pipeline` to `resources/implementation-playbook.md`; none of those files exist in the members' folders.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Claude API: language detection, defaults, surfaces | `skills/3. Data-AI/LLM-NLP/claude-api/SKILL.md` | manual |
| Claude tool use and structured outputs (Python) | `skills/3. Data-AI/LLM-NLP/claude-api/python/claude-api/tool-use.md` | manual |
| Claude tool use and structured outputs (TypeScript) | `skills/3. Data-AI/LLM-NLP/claude-api/typescript/claude-api/tool-use.md` | manual |
| Claude model list | `skills/3. Data-AI/LLM-NLP/claude-api/shared/models.md` | manual |
| Choosing a TRL training method (SFT, DPO, GRPO) | `skills/5. General/Other/hugging-face-model-trainer/references/training_methods.md` | manual |
| Fine-tuning troubleshooting and reliability | `skills/5. General/Other/hugging-face-model-trainer/references/troubleshooting.md` | manual |
| Inspect a dataset before training | `skills/5. General/Other/hugging-face-model-trainer/scripts/dataset_inspector.py` | script |
| GPU and hardware choice for managed jobs | `skills/7. Security/Other/hugging-face-jobs/references/hardware_guide.md` | manual |
| Saving job results to the Hub | `skills/7. Security/Other/hugging-face-jobs/references/hub_saving.md` | manual |
| Local model evaluation with lighteval on vLLM | `skills/3. Data-AI/Machine Learning/hugging-face-community-evals/scripts/lighteval_vllm_uv.py` | script |
| Experiment metric logging with Trackio | `skills/6. Infrastructure/Observability/hugging-face-trackio/references/logging_metrics.md` | manual |
| Running Hugging Face models in JS or the browser | `skills/4. Development/Backend/transformers-js/references/PIPELINE_OPTIONS.md` | manual |
| Vector index tuning (HNSW, quantisation) | `skills/3. Data-AI/Other/vector-index-tuning/resources/implementation-playbook.md` | manual |

Every other assigned skill is listed with its use in `REFERENCES.md` in this folder. The Hugging Face skills are `needs-review` for licence: read them, do not copy their text.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and BSD-3-Clause for the parts derived from `scikit-learn`, whose copyright and licence notice is in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `ml-engineer` | `skills/6. Infrastructure/Observability/ml-engineer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `mlops-engineer` | `skills/3. Data-AI/Machine Learning/mlops-engineer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `ml-pipeline-workflow` | `skills/6. Infrastructure/DevOps/ml-pipeline-workflow` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `machine-learning-ops-ml-pipeline` | `skills/6. Infrastructure/DevOps/machine-learning-ops-ml-pipeline` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `ai-engineer` | `skills/3. Data-AI/LLM-NLP/ai-engineer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `llm-structured-output` | `skills/3. Data-AI/LLM-NLP/llm-structured-output` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `scikit-learn` | `skills/3. Data-AI/Machine Learning/scikit-learn` | community; metadata skill-author K-Dense Inc. | BSD-3-Clause, ledger attribution: community | merged |
