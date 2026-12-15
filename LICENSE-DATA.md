# Licenses for data and text

The code in this repository is under the MIT license ([`LICENSE`](LICENSE)). This page covers everything else: our own text and data, Every Cure's data, and the tables derived from other databases.

## This study's text and data: CC BY 4.0

The following are released under the **Creative Commons Attribution 4.0 International** license (https://creativecommons.org/licenses/by/4.0/):

- the report, the findings and the proposed changes;
- the gene lists, the tried-drug tables, the CLN3 link set and the graph-gap tables in `data/`;
- the result tables written by the analysis scripts in `analysis/`, except those named below.

You may copy, change and reuse them for any purpose if you give credit.

Credit: Oral Cansizlar, *MATRIX and the Batten diseases: an independent assessment of Every Cure's drug-repurposing model for the 13 neuronal ceroid lipofuscinoses*, 2026.

The tables quote or paraphrase short passages from published papers. Those passages remain the work of their authors and publishers; they are quoted here for scholarly comment, each beside a link to its source. Cite the original papers. No paper's full text is stored in this repository.

## Every Cure's data: rank tables, drug and indications lists, knowledge graph

- **The rank tables in `datasets/everycure/`** are taken from Every Cure's `matrix-scores` dataset (https://huggingface.co/datasets/everycure/matrix-scores, release of 9 Nov 2026, revision `4a53314d0d354844464abd98409a406c42930691`). They are Every Cure's model output, not ours. **Every Cure states no license for this dataset** as of 13 Dec 2026, and a public question about it on Every Cure's repository (https://github.com/everycure-org/matrix/issues/2327) had no answer as of the same date. We reproduce the rows the analysis reads, with attribution, so that the analysis can be checked. If Every Cure asks, we will remove them; the scripts can fetch them again from the source. The tables in `analysis/` that carry a rank per drug (`matched_drugs.csv` and others) are covered by the same note.
- **The drug list and the indications list** are CC BY 4.0. The scripts read them from Hugging Face, and they are not stored here.
- **The knowledge graph** is CC BY 4.0 for Every Cure's own compilation, and each upstream source keeps its own license (https://huggingface.co/datasets/everycure/kg-edges/blob/main/LICENSE.md). Graph extracts are not stored here; the scripts fetch them. Where our tables say what the graph holds for a given pair, that is a statement about the graph, credited to Every Cure.

Every Cure's dataset card says the scores are for research use only and do not constitute medical advice. The same holds for everything in this repository.

## Tables derived from ChEMBL: CC BY-SA 3.0

`drug_gene_map.csv` and `drug_gene_actions.csv` in the analysis folders are derived from ChEMBL 37 (EMBL-EBI), which is licensed under Creative Commons Attribution-ShareAlike 3.0 Unported (https://creativecommons.org/licenses/by-sa/3.0/). These tables carry the same license. Cite ChEMBL as its site asks: https://www.ebi.ac.uk/chembl/.

## Data that is not redistributed here

- **KEGG** pathway files are free for academic use from https://www.kegg.jp and may not be redistributed (https://www.kegg.jp/kegg/legal.html). The gene sets derived from them are rebuilt by a script (`kegg_sets.py`) after `tools/fetch_datasets.py` fetches the files.
- **Open Targets Platform** data (release 26.09) is CC0 1.0 (https://platform-docs.opentargets.org/licence). `tools/fetch_datasets.py` fetches it, to keep the repository small.

`PROVENANCE.csv` lists every other file in this repository with its checksum, and each file held back with the reason.
