# Stack: Deep Learning & Tabular ML (`ml-keras`)

Curated blueprint for reproducible ML & deep learning experiments with **Keras 3** (multi-backend over PyTorch, JAX, or TensorFlow) plus classical tabular tooling (`scikit-learn`, `optuna`, `cleanlab`, `duckdb`).

## Install
```bash
pip install -e ".[ml]"
```

## Multi-Backend Keras 3 Setup
Set `KERAS_BACKEND` before importing `keras` so the same model code runs cleanly on PyTorch (default here), JAX, or TensorFlow:
```bash
# PowerShell
$env:KERAS_BACKEND = "torch"
# Bash
export KERAS_BACKEND=torch
```

## Evidence-Gated Experiment Discipline
Every training or tuning loop must end in a **machine gate** (never prose self-review):
1. Fix the train/validation/held-out split once on disk (`split.json`) before tuning.
2. Never tune hyperparameters (`optuna`) or label weights on the held-out set.
3. Log `N`, seed, backend (`KERAS_BACKEND`), hardware, and held-out metrics to `scores.json`.
4. Run `python stacks/ml-keras/starter_gate.py scores.json --min-accuracy 0.90` — exit `0` to ship, exit `1` to hold.
5. Use `cleanlab` out-of-fold probabilities to flag suspect training labels for human review (HITL) rather than auto-flipping labels silently.
