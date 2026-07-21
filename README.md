# PGPB Marker Gene Screening

A BLASTp-based pipeline to screen bacterial genomes for functional marker genes
associated with plant-growth-promoting bacteria (PGPB) traits: nitrogen fixation
(nifH), phosphate solubilization / mineral phosphate mobilization (pqqC), and
stress-ethylene modulation via ACC deaminase (acdS).

## What this does

24 genomes (Bacillus, Pseudomonas, and Azospirillum species, plus a few outgroups)
were screened against curated Swiss-Prot/NCBI reference sequences for three marker
genes, using BLASTp with an identity/e-value threshold and a false-positive filter
for a known cross-reacting enzyme family.Genome accessions can be queried in the NCBI Assembly database to retrieve organism names and associated metadata

## Pipeline

1. `scripts/01_download_genomes.sh` — pull genome/protein/GFF3 data for all 24
   accessions via NCBI datasets
2. `scripts/02_build_blast_db.sh` — build a per-genome BLASTp database from each
   protein FASTA
3. `scripts/03_run_blastp.sh` — query all genomes against the marker reference set
   (`data/marker_refs/marker_references.fasta`)
4. `scripts/04_build_summary_table.py` — parse BLAST hits into a presence/absence
   table (`results/summary_table.csv`), applying identity thresholds and false-positive
   filtering

## Key finding

Two patterns fell out of the data worth flagging:

- **Systematic false positives in Pseudomonas acdS hits.** Most Pseudomonas genomes
  return a 36–39% identity hit annotated as "D-cysteine desulfhydrase" or "D-cysteate
  sulfo-lyase" — a cross-reaction from the broad PF00291 PLP-dependent enzyme
  superfamily, not genuine ACC deaminase. This was confirmed via reciprocal BLAST on
  the P. aeruginosa PAO1 hit and filtered out accordingly (see `docs/methods_notes.md`).
- **Azospirillum nifH+pqqC without acdS.** Five independent Azospirillum strains carry
  both nifH and pqqC but genuinely lack acdS — consistent across strains, so treated as
  a real biological absence rather than a pipeline gap.

## Results

| Marker | Present | Total |
|--------|---------|-------|
| nifH   | 8       | 24    |
| pqqC   | 15      | 24    |
| acdS (confirmed) | 4 | 24 |

Full per-genome breakdown: `results/summary_table.csv`

## Requirements

- BLAST+ (`makeblastdb`, `blastp`)
- NCBI `datasets` CLI
- Python 3
