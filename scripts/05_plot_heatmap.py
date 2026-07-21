#!/usr/bin/env python3
"""
05_plot_heatmap.py

Builds a presence/absence heatmap of PGPB marker genes (nifH, pqqC, acdS)
across screened genomes, from results/summary_table.csv.

Expected input (as produced by 04_build_summary_table.py):
    A CSV with one row per genome and, at minimum, columns for genome/organism
    identity plus one column per marker gene containing presence calls.

    This script is deliberately flexible about exact column names so it
    doesn't break if 04_build_summary_table.py's headers differ slightly.
    Edit the CONFIG block below to match your actual column names.

Output:
    results/marker_presence_heatmap.png

Usage:
    python scripts/05_plot_heatmap.py
    python scripts/05_plot_heatmap.py --input results/summary_table.csv --output results/marker_presence_heatmap.png
"""

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# CONFIG — adjust these to match your summary_table.csv headers if needed
# ---------------------------------------------------------------------------
GENOME_COL_CANDIDATES = ["genome", "organism", "species", "accession", "strain"]
GENOME_ID_COL_CANDIDATES = ["accession", "genome", "genome_id"]  # used for --labels lookup
MARKER_COLS = ["nifH", "pqqC", "acdS"]

# Values in the CSV that should map to each state. Extend if your table
# uses different tokens (e.g. "1"/"0", "yes"/"no", "TRUE"/"FALSE").
PRESENT_TOKENS = {"present", "1", "yes", "true", "y"}
ABSENT_TOKENS = {"absent", "0", "no", "false", "n"}
FILTERED_TOKENS = {"filtered", "false_positive", "fp", "filtered_fp", "excluded"}

STATE_COLORS = {
    "Present": "#2a7f62",      # green
    "Absent": "#e8e8e8",       # light grey
    "Filtered FP": "#d98c3d",  # amber — flags the confirmed cross-reaction cases
}
STATE_ORDER = ["Absent", "Filtered FP", "Present"]


def parse_accession_labels(path: Path) -> dict:
    """
    Parses a file structured like accession_candidates.txt:

        === Organism name ===
        GCF_000009045.1 Bacillus subtilis subsp. subtilis str. 168 Complete Genome

    Returns {accession: "Organism name"}.
    """
    if not path.exists():
        sys.exit(f"Labels file not found: {path}")

    mapping = {}
    current_organism = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith("===") and line.endswith("==="):
                current_organism = line.strip("= ").strip()
                continue
            if current_organism and line:
                accession = line.split()[0]
                mapping[accession] = current_organism
    return mapping


def find_genome_col(df: pd.DataFrame) -> str:
    for cand in GENOME_COL_CANDIDATES:
        for col in df.columns:
            if col.strip().lower() == cand:
                return col
    # fall back to first non-marker column
    for col in df.columns:
        if col not in MARKER_COLS:
            return col
    raise ValueError("Could not identify a genome/organism identifier column.")


def classify(value) -> str:
    if pd.isna(value):
        return "Absent"
    v = str(value).strip().lower()
    if v in FILTERED_TOKENS:
        return "Filtered FP"
    if v in PRESENT_TOKENS:
        return "Present"
    if v in ABSENT_TOKENS:
        return "Absent"
    # Unrecognized token: treat non-empty/non-zero as present, else absent
    return "Present" if v not in {"", "0", "nan"} else "Absent"


def main():
    parser = argparse.ArgumentParser(description="Plot PGPB marker gene presence/absence heatmap.")
    parser.add_argument("--input", default="results/summary_table.csv", help="Path to summary_table.csv")
    parser.add_argument("--output", default="results/marker_presence_heatmap.png", help="Output image path")
    parser.add_argument(
        "--labels",
        default=None,
        help=(
            "Optional path to accession_candidates.txt-style file "
            "(blocks of '=== Organism name ===' followed by lines starting with "
            "the accession). If given, y-axis labels use organism names instead "
            "of raw accessions."
        ),
    )
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        sys.exit(f"Input file not found: {in_path}")

    df = pd.read_csv(in_path)
    df.columns = [c.strip() for c in df.columns]

    if args.labels:
        label_map = parse_accession_labels(Path(args.labels))
        id_col = None
        for cand in GENOME_ID_COL_CANDIDATES:
            for col in df.columns:
                if col.strip().lower() == cand:
                    id_col = col
                    break
            if id_col:
                break
        if id_col is None:
            sys.exit("--labels given but no accession/genome id column found to map against.")
        df["organism_label"] = df[id_col].map(lambda a: label_map.get(a, a))
        # Prefer the friendly label as the display column
        GENOME_COL_CANDIDATES.insert(0, "organism_label")

    missing_markers = [m for m in MARKER_COLS if m not in df.columns]
    if missing_markers:
        sys.exit(
            f"Expected marker columns not found in {in_path}: {missing_markers}\n"
            f"Available columns: {list(df.columns)}\n"
            f"Edit MARKER_COLS in this script to match your actual headers."
        )

    genome_col = find_genome_col(df)
    df = df.sort_values(genome_col).reset_index(drop=True)

    # Build a numeric matrix by mapping each cell to a state index
    state_index = {s: i for i, s in enumerate(STATE_ORDER)}
    matrix = np.zeros((len(df), len(MARKER_COLS)), dtype=int)
    for j, marker in enumerate(MARKER_COLS):
        states = df[marker].apply(classify)
        matrix[:, j] = states.map(state_index).values

    cmap = plt.matplotlib.colors.ListedColormap([STATE_COLORS[s] for s in STATE_ORDER])

    n_genomes = len(df)
    fig_height = max(4, 0.28 * n_genomes)
    fig, ax = plt.subplots(figsize=(6, fig_height))

    ax.imshow(matrix, cmap=cmap, aspect="auto", vmin=0, vmax=len(STATE_ORDER) - 1)

    ax.set_xticks(range(len(MARKER_COLS)))
    ax.set_xticklabels(MARKER_COLS, fontsize=11, fontweight="bold")
    ax.set_yticks(range(n_genomes))
    ax.set_yticklabels(df[genome_col], fontsize=8)

    ax.set_xticks(np.arange(-0.5, len(MARKER_COLS), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_genomes, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.set_title("PGPB Marker Gene Presence/Absence Across Screened Genomes", fontsize=12, pad=14)

    legend_handles = [
        plt.Rectangle((0, 0), 1, 1, color=STATE_COLORS[s], label=s) for s in STATE_ORDER
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.02 - 0.15 * (4 / fig_height)),
        ncol=3,
        frameon=False,
        fontsize=9,
    )

    fig.tight_layout()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    print(f"Saved heatmap to {out_path}")


if __name__ == "__main__":
    main()
