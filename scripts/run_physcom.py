#!/usr/bin/env python3
"""Train and run the original PhySCom implementation on a prepared AnnData file."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Support a source checkout without requiring an editable installation.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Spatial H5AD with X, counts, spatial coordinates and cell-type annotations")
    parser.add_argument("--lr", type=Path, default=Path("resources/human_lr_database_CellChatDB.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/physcom"))
    parser.add_argument("--epochs", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", choices=["cpu", "cuda", "auto"], default="cpu")
    parser.add_argument("--cell-type-key", default="cell_type")
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs must be at least 1")
    from physcom.workflow import run

    try:
        run(args.input, args.lr, args.output, args.epochs, args.seed, args.device, args.cell_type_key)
    except (ValueError, FileNotFoundError) as exc:
        parser.exit(2, f"Input error: {exc}\n")


if __name__ == "__main__":
    main()
