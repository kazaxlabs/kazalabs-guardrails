# AI Engineer Stack Presets (`stacks/`)

Modular, opt-in engineering blueprints routed by `onboard/scripts/kazalabs-setup.mjs`. Core hooks in `guardrails_lean/` stay zero-dependency Python stdlib; install only the extras you need via `pyproject.toml`.

| Stack | Folder | Install Extra | Primary Tools |
| :--- | :--- | :--- | :--- |
| **Deep Learning & Tabular ML** | [ml-keras/](ml-keras/README.md) | `pip install -e ".[ml]"` | **Keras 3** (PyTorch/JAX/TF multi-backend), `torch`, `scikit-learn`, `optuna`, `cleanlab`, `duckdb` |
| **Local-First RAG & Retrieval** | [rag-local/](rag-local/README.md) | `pip install -e ".[rag]"` | `fastembed`, `faiss-cpu`, `qdrant-client`, `duckdb` |
| **Spec-Driven Engineering** | [spec-driven/](spec-driven/README.md) | _(no extra required)_ | Kiro-style `requirements.md` -> `design.md` -> `tracker.md` + `plan_gate.py` |
