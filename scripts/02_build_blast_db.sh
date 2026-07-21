#!/bin/bash
# Builds a BLAST protein database for each downloaded genome
set -e
mkdir -p blast_db
for dir in pgpb_genomes_raw/ncbi_dataset/data/*/; do
  acc=$(basename "$dir")
  makeblastdb -in "${dir}protein.faa" -dbtype prot -out "blast_db/${acc}"
done
