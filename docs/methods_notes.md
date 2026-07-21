# Methods Notes

## Reference sequences

- **nifH** — UniProt P00462 (NifH, *Rhizobium etli*)
- **pqqC** — UniProt Q9I2C2 (*Pseudomonas aeruginosa* PAO1), P07780 (*Acinetobacter
  calcoaceticus*)
- **acdS** — NCBI WP_015096487.1 (AcdS, *Pseudomonas putida* UW4) — the standard
  reference used in Pseudomonas AcdS phylogeny literature

## Classification threshold

A hit is called present at ≥40% identity, e-value ≤1e-10, against the relevant
reference, with marker identity determined by which reference accession the query
matches (not by string-matching the gene name in the hit header — see bug note below).

## False-positive filter (acdS)

acdS is part of the fold-type III PLP-dependent enzyme superfamily (Pfam PF00291),
which is broad and includes several unrelated enzymes. Multiple Pseudomonas genomes
returned a 30-39% identity hit annotated as "D-cysteine desulfhydrase" or "D-cysteate
sulfo-lyase" rather than "1-aminocyclopropane-1-carboxylate deaminase."

This was confirmed as a false-positive pattern via reciprocal BLAST: the P.
aeruginosa PAO1 hit (YP_008719763.1, 30.1% identity to the acdS reference) was
queried back against Swiss-Prot. A different PLP-dependent enzyme outranked AcdS as
the top hit, confirming the low-identity match was a cross-reaction rather than a
divergent ortholog.

**Rule applied:** any acdS hit annotated as "D-cysteine desulfhydrase" or "D-cysteate
sulfo-lyase" is classified absent, regardless of e-value. Only hits explicitly
annotated as ACC deaminase at high identity (66-88% in this dataset) are counted as
confirmed acdS.

## Known bug (fixed)

An earlier version of 04_build_summary_table.py identified which marker a BLAST hit
belonged to by checking whether "nifH", "pqqC", or "acdS" appeared as a literal
substring in the hit's query ID or subject title. This worked for nifH and pqqC only
by coincidence, since their UniProt reference headers happen to contain the gene name
(e.g. sp|Q9I2C2|PQQC_PSEAE). The acdS reference is an NCBI accession
(WP_015096487.1) with no such substring, so the acdS branch silently failed for every
genome, zeroing out all four true positives.

Fixed by mapping marker identity explicitly by reference accession instead of by
gene-name string matching.

## Notable biological pattern

Azospirillum genomes with confirmed nifH and pqqC but no acdS: GCF_007827425.1,
GCF_013347285.1, GCF_025961225.1, GCF_029594735.1, GCF_030814895.1. Consistent across
five independent strains in the same genus, and consistent with literature reporting
that Azospirillum generally lacks acdS activity (with rare strain-level exceptions
such as A. lipoferum 4B) — treated as a genuine biological absence, not a pipeline
gap.
