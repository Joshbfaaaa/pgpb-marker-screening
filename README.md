# PGPB Functional Marker Gene Screening

Screens reference genomes of plant-growth-promoting bacteria (PGPB) — Bacillus,
Pseudomonas, and Azospirillum species — for three functional marker genes via BLASTp:

- nifH — nitrogenase iron protein (nitrogen fixation)
- pqqC — pyrroloquinoline-quinone synthase (mineral phosphate solubilization)
- acdS — 1-aminocyclopropane-1-carboxylate (ACC) deaminase (ethylene stress modulation)

## Pipeline

1. scripts/01_download_genomes.sh - pull genome/protein/GFF3 data for all accessions in data/accessions.txt via NCBI datasets
2. scripts/02_build_blast_db.sh - build a per-genome BLAST protein database
3. scripts/03_run_blastp.sh - BLASTp each genome against data/marker_refs/marker_references.fasta

## Reference sequences (data/marker_refs/)

| Gene | Source | Accession |
|------|--------|-----------|
| nifH | Rhizobium etli | UniProt P00462 |
| pqqC | Pseudomonas aeruginosa PAO1 | UniProt Q9I2C2 |
| pqqC | Acinetobacter calcoaceticus | UniProt P07780 |
| acdS | Pseudomonas putida UW4 | NCBI WP_015096487.1 |

## Hit-calling criteria

A hit is called present only above 40% identity, e-value <= 1e-10. Hits in the
30-39% identity range for acdS are treated as inconclusive by default, because the
PF00291 PLP-dependent enzyme superfamily is broad and cross-reacts with unrelated
enzymes (notably D-cysteine desulfhydrase / D-cysteate sulfo-lyase). These are
resolved with a reciprocal BLAST against Swiss-Prot before being called present or absent.

## Results

See results/summary_table.csv for the full presence/absence matrix across all
screened genomes (nifH, pqqC, acdS).

## Requirements

- NCBI datasets CLI
- BLAST+ (makeblastdb, blastp)
- Internet access for reference sequence retrieval (UniProt REST API, NCBI eutils)
