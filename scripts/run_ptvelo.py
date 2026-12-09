#!/usr/bin/env python3
"""Run PTvelo on prepared expression with an existing, validated TF prior."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / "ptvelo-numba-cache"))
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "ptvelo-matplotlib"))
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/pancreas_preprocessed.h5ad", help="Prepared H5AD with expression and varm/TFs_id")
    parser.add_argument("--output", default="results/ptvelo", help="New or empty output directory")
    parser.add_argument("--phase1-epochs", type=int, default=40)
    parser.add_argument("--phase2-epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--cell-type-key", default="clusters")
    parser.add_argument("--expression-layer", default="X", help="X retains native input X; any other value selects that named layer")
    parser.add_argument("--subset", help="Optional comma-separated cell types; omitted means all cells")
    parser.add_argument("--checkpoint", help="Reuse model.pt on the exact same input and selected cells")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    from ptvelo.workflow import run

    run(args)
