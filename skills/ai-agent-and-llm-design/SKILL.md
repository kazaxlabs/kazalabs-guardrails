---
name: ai-agent-and-llm-design
description: "Design an LLM application or AI agent: choose between a single call, a chain, RAG, a tool-using agent or a multi-agent system; write tool schemas and prompts; plan the context window and memory; build retrieval; and design the evals that prove it works. Use when the user says build an agent, design a RAG pipeline, write or fix a prompt, add function calling or MCP tools, manage context or tokens, add guardrails, or set up LLM-as-judge or regression evals. Do not use for SDK-specific API calls, fine-tuning, ML training or model serving (ai-ml-engineering), for the user's own coding-agent harness and workflow, or for database schema work."
kind: domain-merged
purpose: architect-and-model
stack: ai-llm
license: "Apache-2.0 AND CC-BY-4.0"
source: curated-consolidation
merged_from_count: 8
---

# AI Agent and LLM Design

One path from "we want the model to do X" to a system that does it reliably: pick the simplest architecture that works, give the model good tools and a lean context, ground it with retrieval where facts matter, bound its autonomy, and prove each change with evals. Merged from eight skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Choosing an architecture: single prompt, prompt chain, RAG, ReAct or plan-and-execute agent, multi-agent team.
- Writing or debugging prompts, system prompts, few-shot examples or output formats.
- Defining agent tools (JSON Schema, MCP servers) and their error contract.
- Planning what goes into the context window, how history is trimmed or summarised, and what memory persists.
- Designing a retrieval pipeline: chunking, embeddings, hybrid search, reranking, metadata filters.
- Adding guardrails: step and cost limits, permissions, human approval, checkpoints.
- Designing evaluation: rubrics, LLM-as-judge, pairwise comparison, regression suites, retrieval metrics.

**Do not use when:**
- The task is calling a specific SDK, fine-tuning, training or serving a model: use the ai-ml-engineering domain.
- The work is about how the user's own coding agent should behave in this repository (harness, handoffs, session discipline).
- The task is database schema or SQL tuning, including vector-store table design beyond retrieval choices.
- A framework-specific manual is needed (CrewAI, LangGraph multi-agent, voice, computer use): open the matching entry in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Simplest architecture that passes the eval.** Start with one well-specified call; add retrieval, tools, planning or more agents only when an eval shows the simpler design failing. Every added step is another place to fail, and failures compound across steps.
2. **Reliability before autonomy.** Constrain scope to a domain, treat model output as a proposal, and add guardrails before adding capabilities.
3. **The model sees only the schema and the description.** Tool and prompt wording decide behaviour more than the code behind them.
4. **Errors are data for the model.** A tool never fails silently: it returns what went wrong and how to recover, flagged as an error.
5. **Context is a budget.** Include what the current step needs, ordered by importance; summarise or retrieve the rest. More context is not better context.
6. **Fix retrieval before generation.** Measure retrieval on its own; most wrong RAG answers start with the wrong chunks.
7. **No change ships without an eval.** Prompt, model, tool and retrieval changes each run against the same test set, several times for stochastic behaviour.
8. **Judges need justification and bias control.** Evidence before score; swap positions in pairwise comparisons; do not let a model grade its own output when another judge is available.
9. **No invented numbers.** Do not quote accuracy gains, cost multipliers or success rates that were not measured on this system, with N stated.
10. **Secrets stay out of prompts and logs.** Credentials come from environment variables; traces are redacted.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Define the task and its eval first.** Write what a correct output looks like, the inputs it must handle (typical, edge, adversarial, out-of-scope), and the failure that matters most (wrong fact, wrong action, cost, latency). Turn this into a small test set and a scoring method: exact or programmatic checks for objective criteria, a rubric for subjective ones.
*Exit:* a named test set and a scoring command or rubric exist before any design work.

**Phase 2: Choose the architecture.** Walk up only as far as needed:

| Pattern | Use when | Main cost |
|---|---|---|
| Single call with structured output | The task fits one prompt and the facts are in the input | None beyond the call |
| Prompt chain | Fixed, known sub-steps with checks between them | Latency per step |
| RAG | Answers depend on a corpus the model does not know | Retrieval quality becomes the ceiling |
| Function-calling or ReAct agent | Steps depend on tool results | Loops, tool misuse, cost growth |
| Plan-and-execute | Long tasks where the plan should be reviewed before acting | Plans go stale; needs replanning |
| Supervisor with specialists | Truly independent sub-domains, each needing its own tools | Coordination overhead and harder debugging |

Before choosing multi-agent, answer: could one agent with good tools do this, and are the sub-agents truly independent?
*Exit:* the chosen pattern, the simpler one rejected and the eval result or reason that rejected it.

**Phase 3: Write the prompts.** Order: system context and role, task instruction, examples, input data, output format. Start at the lowest level that might work (direct instruction), then add constraints, then a reasoning step, then 2 to 5 examples that match the real task and cover the ambiguous cases. Request structured output (JSON mode or a schema) instead of parsing free text. Tell the model what to do when information is missing, for RAG: answer only from the given context and say what is missing. Version prompts like code, with the reason for each change.
*Exit:* prompts are in version control and the Phase 1 eval runs against them.

**Phase 4: Define the tools.** For each tool: a one-sentence purpose, when to use it and when not to, every parameter with type, format, an example and limits, `enum` where values are fixed, `required` set, `additionalProperties: false`. Add input examples for format-sensitive tools. Return text the model can read. On failure return an error flag, the error type (validation, external service, business rule, internal) and a recovery hint. Validate inputs before executing, parameterise SQL, put timeouts on external calls, make external actions idempotent. Give each agent only the tools its task needs; for a large catalogue, add a tool-selection step. Use MCP when the tool should be reusable across clients.
*Exit:* each tool has been called by the model on the test set, including one failing call that it recovered from.

**Phase 5: Plan context and memory.** Count tokens before sending; keep limits per model in configuration, not hard-coded. Put the most important material at the start and the end of the prompt. When history grows, summarise older turns by importance instead of truncating them, keep the system message and recent turns verbatim, and move long-term facts into retrieval. Separate working memory (this task), episodic memory (past runs) and semantic memory (facts); clear working memory between tasks and filter by relevance before storing anything.
*Exit:* a stated budget per context component and a test with the longest expected conversation that stays inside it.

**Phase 6: Build retrieval (RAG only).** Chunk on document structure (headings, paragraphs, sentences) with overlap and metadata; pick the embedding model per content type and benchmark it on the corpus; pre-filter by metadata (date, source, category); combine keyword (BM25) and vector search with reciprocal rank fusion when queries contain names, codes or exact terms; retrieve a wider candidate set and rerank with a cross-encoder; drop chunks below a relevance cut-off and order the rest by relevance. Expand short or ambiguous queries (multi-query, HyDE) only if recall is the measured problem.
*Exit:* retrieval metrics (recall@k, precision@k, MRR or NDCG) measured on the test set separately from answer quality.

**Phase 7: Bound the agent.** Set a maximum number of iterations, tokens per turn, wall-clock timeout and cost cap, with a circuit breaker on repeated tool failures. Grant least-privilege tool sets per task type. Require human approval for destructive, financial or outward-facing actions. Checkpoint state after each successful step so a run can resume or roll back; use durable storage for checkpoints in production. Log every thought, action, tool input and output, token count and latency. Let "I don't know" be a valid answer, and require evidence for factual claims so the agent does not fabricate when stuck.
*Exit:* a test run that hits each limit stops cleanly, and a trace shows every step.

**Phase 8: Evaluate and iterate.** Run the Phase 1 test set several times per change and compare distributions, not single runs. For LLM-as-judge: direct scoring with a rubric for objective criteria, pairwise comparison for preferences; justification before score; one criterion per aspect; level descriptions and edge cases in the rubric. Check the judge against a sample of human labels before trusting it. Add every production failure to the test set. Roll out gradually and watch error rates at each stage.
*Exit:* the change beats or matches the baseline on the same test set and configuration, with N and the run count stated.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Agent picks the wrong tool or bad parameters | Rewrite the tool descriptions and add examples before touching the prompt | Then cut the tool list for that task |
| Agent loops or runs up cost | Check the iteration and cost limits, then the termination condition | Repeated identical tool calls mean the result is not informative enough |
| Output parsing breaks after small prompt edits | Switch to structured output or function calling; retry once with format instructions | Regex on free text is brittle |
| RAG answers are wrong | Look at what was retrieved for the failing questions before changing the prompt | Retrieval metrics separate the two failures |
| Relevant chunks exist but rank low | Add reranking, then hybrid search | Raising top-k alone adds noise |
| Answers drift in long conversations | Summarise older turns, re-place key facts at the start or end, move facts to retrieval | Truncation silently drops constraints |
| Quality must improve over drafts | Generate, critique against named criteria, refine, with an iteration cap | Use a different model or a rubric as critic to limit self-bias |
| Pairwise judge disagrees with itself | Run both orders; on disagreement return a tie with low confidence | Position bias, not a real preference |
| Judge favours long or confident answers | Tell it to ignore length, use rubrics that penalise padding, require cited evidence | Length, verbosity and authority biases |
| External integrations fail mid-task | Idempotency keys, auth refresh, retry with backoff on rate limits, checkpoint before each external call | Treat partial failure as normal |
| Long-running or multi-day task | Durable checkpoints keyed by thread, human interrupt before execution, resume from the last good state | In-memory checkpointing is for development only |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How many tools an agent should have | `ai-agents-architect`: 5 to 10 tools maximum per agent | `agent-tool-builder`: aim for fewer than 20 tools | No fixed number. Give each agent the tools its task needs; when tool selection fails in the eval, split the agent or add a selection step. | Neither figure was measured; the useful signal is wrong-tool errors on this system's test set. |
| Chunking strategy | `llm-app-patterns`: recommended settings of fixed 512-token chunks with 50-token overlap | `rag-engineer`: fixed-size chunking breaks sentences and context; chunk on meaning and structure | Chunk on document structure with overlap; use a fixed size only as a fallback for unstructured text, and tune size against retrieval metrics. | A fixed size splits ideas mid-sentence; any size must be chosen by measured recall, not copied. |
| Fixed context budget split | `context-window-management`: fixed shares per component (system, critical context, history, query, response) | `rag-engineer` and `ai-agents-architect`: include only relevant context, filtered by relevance | Set a budget per component from the task and the model's limit, keep it configurable, and fill it by relevance, not to the cap. | The fixed shares are unmeasured defaults; a budget is a ceiling, not a target. |
| Self-reported confidence | `prompt-engineering-patterns` (ask the model for confidence scores) and `autonomous-agents` (train agents to output confidence, flag low scores) | `advanced-evaluation`: calibrate confidence to position consistency and evidence strength | Do not gate actions on the model's own stated confidence. Derive confidence from checks: position-swap agreement, evidence present, validation passed. | A stated confidence is more model output, not a measurement. |
| Who critiques a draft | `autonomous-agents`: basic reflection loop where the generator critiques its own output | `advanced-evaluation` and `autonomous-agents` (separate evaluator): use a different model to avoid self-enhancement bias | Use a separate judge model or a programmatic check where one exists; self-critique only for drafting, never as the acceptance gate. | Models rate their own output higher; one model grading itself is a review, not a gate. |

Removed while merging: `autonomous-agents`' per-step success arithmetic offered as fact, its per-turn dollar figures, its claim that doubling context quadruples cost, and its fixed traffic and budget-alert percentages; `agent-tool-builder`'s "72% to 90%" accuracy claim for input examples and "10x more tokens" claim; `advanced-evaluation`'s "15-25%" and "40-60%" reliability figures and its unfetched paper citation; `context-window-management`'s fixed budget percentages and model-name tiers; `llm-app-patterns`' embedding prices and vector-database scale figures, which age quickly and were not checked.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Prompt technique manuals: few-shot, chain-of-thought, refinement, templates, system prompts | `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/references/few-shot-learning.md`, `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/references/chain-of-thought.md`, `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/references/prompt-optimization.md`, `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/references/prompt-templates.md`, `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/references/system-prompts.md` | manual |
| Prompt template library | `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/assets/prompt-template-library.md` | manual |
| Prompt optimisation script (read before running) | `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns/scripts/optimize-prompt.py` | script |
| RAG, agent, prompt-chain and LLMOps code samples | `skills/3. Data-AI/LLM-NLP/llm-app-patterns/SKILL.md` | manual |
| Tool schema, error, MCP server and parallel-call code | `skills/3. Data-AI/LLM-NLP/agent-tool-builder/SKILL.md` | manual |
| ReAct, plan-execute, reflection, guardrail and checkpoint code | `skills/3. Data-AI/LLM-NLP/autonomous-agents/SKILL.md` | manual |
| Judge prompts, rubric and position-swap examples | `skills/3. Data-AI/LLM-NLP/advanced-evaluation/SKILL.md` | manual |
| Statistical evaluation of stochastic agents | `skills/6. Infrastructure/Observability/agent-evaluation/SKILL.md` | manual |
| Memory architectures in depth | `skills/7. Security/Other/agent-memory-systems/SKILL.md` | manual |

Every other skill assigned to this domain is listed in `REFERENCES.md` in this folder, with what to use it for.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and Apache-2.0 for the parts derived from Apache-2.0 members, whose licence text and attribution are in `NOTICE.md` in this folder. CC BY 4.0 members come from Agentic Awesome Skills by sickn33 (https://github.com/sickn33/agentic-awesome-skills).

| Member Slug | Repo Path | Licence | Role |
|---|---|---|---|
| `llm-app-patterns` | `skills/3. Data-AI/LLM-NLP/llm-app-patterns` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `ai-agents-architect` | `skills/3. Data-AI/LLM-NLP/ai-agents-architect` | Apache-2.0, vibeship-spawner-skills | merged |
| `autonomous-agents` | `skills/3. Data-AI/LLM-NLP/autonomous-agents` | Apache-2.0, vibeship-spawner-skills | merged |
| `agent-tool-builder` | `skills/3. Data-AI/LLM-NLP/agent-tool-builder` | Apache-2.0, vibeship-spawner-skills | merged |
| `rag-engineer` | `skills/3. Data-AI/LLM-NLP/rag-engineer` | Apache-2.0, vibeship-spawner-skills | merged |
| `context-window-management` | `skills/3. Data-AI/LLM-NLP/context-window-management` | Apache-2.0, vibeship-spawner-skills | merged |
| `prompt-engineering-patterns` | `skills/3. Data-AI/LLM-NLP/prompt-engineering-patterns` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `advanced-evaluation` | `skills/3. Data-AI/LLM-NLP/advanced-evaluation` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `prompt-engineering` | `skills/1. Architecture/Patterns/prompt-engineering` | CC BY 4.0, Agentic Awesome Skills by sickn33 | deduplicated into `prompt-engineering-patterns` |
