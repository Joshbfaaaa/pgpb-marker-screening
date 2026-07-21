#!/usr/bin/env python3
"""
Parses BLAST hit files in results/blast_results/ and builds a presence/absence
summary table (genome x marker gene) at results/summary_table.csv.

Marker identity is determined by which reference accession the qseqid matches
(not by string-matching the gene name, which fails for acdS since its NCBI
reference header doesn't contain "acdS" anywhere).

Classification rule: acdS hits annotated as "D-cysteine desulfhydrase" or
"D-cysteate sulfo-lyase" are treated as false positives from the broad PF00291
PLP-dependent enzyme family, not genuine acdS (this is redundant with the
40% identity floor below, but kept explicit for clarity/auditability).
"""
import csv
import glob
import os

# Map each reference accession to its marker gene
REFERENCE_TO_MARKER = {
    "P00462": "nifH",
    "Q9I2C2": "pqqC",
    "P07780": "pqqC",
    "WP_015096487.1": "acdS",
}
MARKERS = ["nifH", "pqqC", "acdS"]
FALSE_POSITIVE_TERMS = ["D-cysteine desulfhydrase", "D-cysteate sulfo-lyase"]
MIN_IDENTITY = 40.0

def marker_for_qseqid(qseqid):
    for ref_acc, marker in REFERENCE_TO_MARKER.items():
        if ref_acc in qseqid:
            return marker
    return None

def main():
    rows = []
    for filepath in sorted(glob.glob("results/blast_results/*_hits.tsv")):
        acc = os.path.basename(filepath).replace("_hits.tsv", "")
        row = {"accession": acc, "nifH": "absent", "pqqC": "absent", "acdS": "absent"}

        with open(filepath) as f:
            for line in f:
                cols = line.strip().split("\t")
                if len(cols) < 7:
                    continue
                qseqid, sseqid, pident, length, evalue, bitscore, stitle = cols[:7]
                marker = marker_for_qseqid(qseqid)
                if marker is None:
                    continue
                pident = float(pident)
                if any(term.lower() in stitle.lower() for term in FALSE_POSITIVE_TERMS):
                    continue
                if pident >= MIN_IDENTITY:
                    row[marker] = "present"

        rows.append(row)

    with open("results/summary_table.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["accession"] + MARKERS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote results/summary_table.csv with {len(rows)} genomes")

if __name__ == "__main__":
    main()
