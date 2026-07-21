#!/bin/bash
# BLASTp each genome's protein DB against the marker gene references
set -e
mkdir -p results/blast_results
for dir in pgpb_genomes_raw/ncbi_dataset/data/*/; do
  acc=$(basename "$dir")
  blastp -query data/marker_refs/marker_references.fasta \
         -db "blast_db/${acc}" \
         -out "results/blast_results/${acc}_hits.tsv" \
         -outfmt "6 qseqid sseqid pident length evalue bitscore stitle" \
         -evalue 1e-10 \
         -max_target_seqs 5
done
