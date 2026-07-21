#!/bin/bash
# Downloads genome, protein, and GFF3 data for all accessions in data/accessions.txt
set -e
datasets download genome accession --inputfile data/accessions.txt \
  --include genome,protein,gff3 \
  --filename pgpb_genomes.zip

unzip pgpb_genomes.zip -d pgpb_genomes_raw
