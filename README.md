# PTvelo-PhySCom
Physics-informed modeling of cell-state dynamics and spatial cell–cell communication.
# PTvelo–PhySCom

Core implementations for *Integrating cell–state dynamics and spatial cell–cell communication through biological priors*.

**PTvelo** models cell-state dynamics using a TF-guided Hill ODE and a conditional fate field. **PhySCom** combines spatial diffusion, coexpression features, GATv2 attention and cell-type specificity to infer candidate ligand–receptor communication.

This compact source release contains the two main models, portable command-line adapters, one prepared pancreas dataset, and the ligand–receptor reference used by PhySCom. 

## Contents

```text
PTvelo-PhySCom/
├── README.md
├── requirements.txt
├── data/
│   ├── pancreas_preprocessed.h5ad
│   └── README.md
├── resources/
│   └── human_lr_database_CellChatDB.csv
├── scripts/
│   ├── run_ptvelo.py
│   └── run_physcom.py
├── src/
│   ├── ptvelo/       
│   └── physcom/    
└── docs/
    └── IMPLEMENTATION_NOTES.md
```

The original three core source files are preserved byte for byte. The `workflow.py` files and CLI scripts adapt input/output paths and record configuration; they were prepared for this release. All outputs are written beneath the chosen output directory.

## Installation

Use Python 3.10 and install the reference dependencies from the repository root:

```bash
conda create -n ptvelo-physcom python=3.10
conda activate ptvelo-physcom
python -m pip install -r requirements.txt
```

## Included example dataset

`data/pancreas_preprocessed.h5ad` is an existing prepared mouse pancreatic endocrinogenesis dataset with **3,696 cells and 2,000 genes**, copied unchanged. It contains cell labels in `obs['clusters']`, embeddings, expression layers and the gene-indexed TF prior in `varm['TFs_id']`.

The public biological dataset is attributed to Bastidas-Ponce et al. (2019); see the [official scVelo dataset description](https://scvelo.readthedocs.io/en/stable/scvelo.datasets.pancreas.html). The bundled object is the project's prepared input, with its own checksum and field description in [data/README.md](data/README.md).

This is the **only bundled expression dataset**. It is an example for PTvelo and contains no spatial coordinates. PhySCom requires a separate spatial input supplied by the user. The human LR CSV is a reference database, not a second expression dataset, and must not be paired with mouse data without an appropriate species-specific mapping.

## PTvelo example

The following command is provided for users who wish to run the example; it has not been executed during release preparation.

```bash
python scripts/run_ptvelo.py \
  --input data/pancreas_preprocessed.h5ad \
  --output results/ptvelo_pancreas \
  --expression-layer X \
  --cell-type-key clusters \
  --phase1-epochs 40 \
  --phase2-epochs 40 \
  --batch-size 64 \
  --seed 42 \
  --device cpu
```

Phase 1 freezes the fate field parameters and trains the remaining parameters. Phase 2 trains both parameter groups with separate learning rates. The adapter uses the original input `X` by default; the core model applies `log1p` and per-gene maximum scaling internally. An alternative expression layer can be selected explicitly with `--expression-layer LAYER_NAME`.

The principal result fields are `obs['ptvelo_time_raw']`, `layers['ptvelo_velocity_raw']`, `layers['ptvelo_expression_normalized']` and `obsm['X_ptvelo_identity']`. Pseudotime is not flipped using known cell labels. The exported velocity is on the `log1p(selected expression)` scale, with global clipping at the 99th percentile of absolute velocity; it is not the untruncated derivative in normalized expression space.

For another dataset, provide nonnegative expression and a valid `varm['TFs_id']`. Each row corresponds to a target gene; entries are regulator indices into the **current** `var_names`, padded with `-1`. Reordering or subsetting genes requires rebuilding these indices. Labels and `X_umap` are optional for model fitting.

## PhySCom on a spatial dataset

Supply a prepared spatial AnnData file with the following fields:

| Field | Required content |
| --- | --- |
| `X` | Nonnegative, log-normalized expression |
| `layers['counts']` | Raw nonnegative integer counts |
| `obsm['spatial']` | Spatial coordinates, with one row per cell |
| `obs['cell_type']` | Cell-type labels; at least two types for COSG weighting |
| `var_names` | Unique gene symbols matching the LR resource |

Example command template; `path/to/spatial_input.h5ad` is a user-supplied file:

```bash
python scripts/run_physcom.py \
  --input path/to/spatial_input.h5ad \
  --lr resources/human_lr_database_CellChatDB.csv \
  --output results/physcom_spatial \
  --cell-type-key cell_type \
  --epochs 200 \
  --seed 42 \
  --device cpu
```

The original final cell-edge score is `Alpha × COSG_L × COSG_R`. Scores and attention weights are computational quantities, not calibrated probabilities of biological communication. An empty edge table can occur when no pair passes the original screening thresholds.
