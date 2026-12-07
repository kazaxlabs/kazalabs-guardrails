#!/usr/bin/env python3
"""Minimal machine gate for ML/Keras experiment runs (stdlib only).

Reads a JSON scores file with `held_out_accuracy`, `n_held_out`, and `backend`,
and exits 0 only when the held-out metric meets or exceeds `--min-accuracy`.
"""
import argparse
import json
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Held-out accuracy gate for ML/Keras runs.")
    ap.add_argument("scores_json", type=Path, help="Path to scores.json")
    ap.add_argument("--min-accuracy", type=float, default=0.90, help="Pass bar (default: 0.90)")
    ap.add_argument("--min-n", type=int, default=20, help="Minimum held-out sample size N (default: 20)")
    args = ap.parse_args(argv)

    data = json.loads(args.scores_json.read_text(encoding="utf-8"))
    acc = float(data["held_out_accuracy"])
    n = int(data["n_held_out"])
    backend = data.get("backend", "unknown")

    ok = acc >= args.min_accuracy and n >= args.min_n
    status = "PASS" if ok else "FAIL"
    print(f"ML-GATE {status}: accuracy={acc:.4f} (bar>={args.min_accuracy:.2f}) N={n} (min>={args.min_n}) backend={backend}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
