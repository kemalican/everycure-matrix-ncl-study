# Every Cure's rank tables: per-disease extracts

This folder holds 44 rank tables taken from Every Cure's scores file, one per disease, and two related files. A rank table lists every drug that Every Cure's model, MATRIX, ranked for one disease, in rank order; rank 1 is the model's best guess at a treatment. The tables are stored here so that every number in our analysis can be checked against the same rows it used.

**These tables are Every Cure's model output, not ours.** Every Cure's dataset card describes the scores as follows: "Research use only. These scores are the output of a computational research pipeline and do not constitute medical advice, clinical recommendations, or endorsement of any drug for any use. All findings require independent scientific and clinical validation before any clinical application."

## Source of the tables

- **Dataset:** [`everycure/matrix-scores`](https://huggingface.co/datasets/everycure/matrix-scores) on Hugging Face, Every Cure's published table of the model's score for every drug against every disease (about 39.5 million rows).
- **Release:** revision `4a53314d0d35` (in full, `4a53314d0d354844464abd98409a406c42930691`), released on 9 Nov 2026. The dataset card gives its version as "Every Cure KG v0.15.0 + ARPA 5.5 proteomics edges". It was the current release as of 13 Dec 2026, the version date of this repository.
- **Drug names:** joined from Every Cure's [`everycure/drug-list`](https://huggingface.co/datasets/everycure/drug-list) (1,935 entries, release of 13 Oct 2026).
- **Extraction method:** one disease at a time, through the Hugging Face datasets-server API, with the script [`../../tools/everycure_scores.py`](../../tools/everycure_scores.py). It filters the scores file on the disease's ID and sorts by rank. No value is changed.

## File names

`EVERYCURE_2026-11-09_matrix-scores_<LABEL>_MONDO-<id>.csv`. The date is the release date. `<LABEL>` is our short name for the disease. `MONDO-<id>` is the disease's identifier in MONDO, the disease ontology Every Cure uses. For example, `EVERYCURE_2026-11-09_matrix-scores_CLN3_MONDO-0008767.csv` is the table for CLN3 disease.

## Columns

Every rank table has the same 13 columns; the scores file itself has 25. Where a column is renamed, the original name is given.

| Column | Meaning |
|---|---|
| `rank_drug` | The drug's rank among all drugs the model ranked for this disease. 1 is the top. The file is sorted on it |
| `drug` | The drug's name, from Every Cure's drug list |
| `ec_id` | Every Cure's ID for the drug, such as `EC:01717` (`source_ec_id` in the scores file) |
| `source` | The drug's identifier in the scores file, such as `CHEBI:39867` |
| `drug_class`, `drug_function` | The drug's class and use, from the drug list |
| `approved_usa` | From the drug list: `APPROVED`, `NOT_APPROVED` or `DISCONTINUED` |
| `treat_score` | The model's raw probability that the drug treats the disease (`untransformed_treat_score`) |
| `not_treat_score`, `unknown_score` | The model's probabilities for the other two classes (`not treat score`, `unknown score`). The three add up to about 1 |
| `transformed_treat_score` | The final score, after Every Cure adds ranking terms relative to the drug and to the disease |
| `global_rank` | The rank of that final score across all 39.5 million drug-disease pairs (`rank` in the scores file) |
| `labels` | Flags that the scores file sets for this pair, joined by `;`. Empty for most rows. See [Limitations of the `labels` column](#labels-column) |

<a id="labels-column"></a>

## Limitations of the `labels` column

**Training examples are not in the rank tables.** A training example is a drug-disease pair that the model was told is a real treatment or a real non-treatment (the columns `is_known_positive` and `is_known_negative` of the scores file). Such rows carry no rank, so an extract of ranked drugs leaves them out. This is why a disease with training examples has fewer rows: 1,561 for epilepsy, against 1,748 for each Batten disease. The training examples of the diseases studied are in a file of their own ([below](#other-files)).

**In 15 files an empty `labels` value means "not recorded".** The flags that appear in these files are `ec_indications_list_on_label` and `ec_indications_list_off_label` (the pair is on Every Cure's indications list of approved and established uses), `off_label`, and `trial_sig_better` and `trial_non_sig_better` (clinical-trial outcomes). The 13 Batten disease files, the NCL group file and the Niemann-Pick C1 file do not record the two indications-list flags. One row is known to be affected: cerliponase alfa in the CLN2 table has an empty `labels`, while the scores file flags it `ec_indications_list_on_label`. Ranks and scores are not affected. For flags, use Every Cure's file, or the CLN2 table with flags below.

<a id="other-files"></a>

## Training-label file and CLN2 table with flags

- **`EVERYCURE_2026-11-09_matrix-scores_training-labels.csv`** (1,042 rows): the training examples of the diseases studied in the lysosomal-mechanisms check, one row per pair. Its columns are `disease` (our short label), `mondo`, `source` (the drug's ID in the scores file), `ec_id`, `drug`, `is_known_positive` and `is_known_negative`. Training examples carry no rank and no Every Cure drug ID, so `ec_id` and `drug` are empty.
- **`EVERYCURE_2026-11-09_matrix-scores-with-labels_CLN2_MONDO-0008769.csv`** (1,748 rows): the CLN2 rank table with the indications-list flags recorded. Its `labels` column shows the on-label flag for cerliponase alfa.

## File list

| Group | Label | Disease | MONDO ID | Ranked drugs |
|---|---|---|---|---|
| Batten diseases (NCLs) | CLN1 | CLN1 disease | 0009744 | 1,748 |
| | CLN2 | CLN2 disease | 0008769 | 1,748 |
| | CLN3 | CLN3 disease | 0008767 | 1,748 |
| | CLN4 | CLN4 disease | 0008083 | 1,748 |
| | CLN5 | CLN5 disease | 0009745 | 1,748 |
| | CLN6 | CLN6 disease | 0011144 | 1,748 |
| | CLN7 | CLN7 disease | 0012588 | 1,748 |
| | CLN8 | CLN8 disease | 0010830 | 1,748 |
| | CLN10 | CLN10 disease | 0012414 | 1,748 |
| | CLN11 | CLN11 disease | 0013866 | 1,748 |
| | CLN12 | CLN12 disease | 0017809 | 1,748 |
| | CLN13 | CLN13 disease | 0014147 | 1,748 |
| | CLN14 | CLN14 disease | 0012721 | 1,748 |
| NCL group term | NCL-group | Neuronal ceroid lipofuscinosis, as a group | 0016295 | 1,748 |
| Other lysosomal diseases | GAUCHER1 | Gaucher disease type 1 | 0009265 | 1,745 |
| | GAUCHER3 | Gaucher disease type 3 | 0009267 | 1,747 |
| | FABRY | Fabry disease | 0010526 | 1,747 |
| | POMPE | Pompe disease | 0009290 | 1,748 |
| | NPC1 | Niemann-Pick disease type C1 | 0009757 | 1,748 |
| | NPB | Niemann-Pick disease type B | 0011871 | 1,748 |
| | ASMD | Acid sphingomyelinase deficiency | 0100464 | 1,748 |
| | MPS1 | Mucopolysaccharidosis type 1 | 0001586 | 1,747 |
| | MPS2 | Mucopolysaccharidosis type 2 | 0010674 | 1,747 |
| | CYSTINOSIS | Cystinosis | 0016239 | 1,748 |
| | KRABBE | Krabbe disease | 0009499 | 1,748 |
| | MLD | Metachromatic leukodystrophy | 0018868 | 1,748 |
| | TAYSACHS | Tay-Sachs disease | 0010100 | 1,748 |
| | ML4 | Mucolipidosis type IV | 0009653 | 1,748 |
| | AMANNOSIDOSIS | Alpha-mannosidosis | 0009561 | 1,748 |
| | LALD | Lysosomal acid lipase deficiency | 0800449 | 1,748 |
| | WOLMAN | Wolman disease | 0019148 | 1,744 |
| Brain diseases with no lysosomal cause | DRAVET | Dravet syndrome | 0100135 | 1,747 |
| | RETT | Rett syndrome | 0010726 | 1,748 |
| | HUNTINGTON | Huntington disease | 0007739 | 1,741 |
| | SMA2 | Spinal muscular atrophy type II | 0009673 | 1,748 |
| | ALZHEIMER | Alzheimer disease | 0004975 | 1,710 |
| | MS | Multiple sclerosis | 0005301 | 1,721 |
| | EPILEPSY | Epilepsy | 0005027 | 1,561 |
| | PARKINSON | Parkinson disease | 0005180 | 1,715 |
| Body diseases with no lysosomal cause | ASTHMA | Asthma | 0004979 | 1,660 |
| | T2D | Type 2 diabetes | 0005148 | 1,698 |
| | RA | Rheumatoid arthritis | 0008383 | 1,682 |
| | CF | Cystic fibrosis | 0009061 | 1,719 |
| | HYPERTENSION | Essential hypertension | 0001134 | 1,689 |

The 44 rank tables hold 76,316 rows; with the two other files the folder holds 46 CSV files. CLN9 has no known gene and is not among the Batten diseases studied.

## Data not included

- **Scores for all other diseases:** only these 44 diseases are stored. Every Cure's dataset has all of them, and [`../../tools/everycure_scores.py`](../../tools/everycure_scores.py) extracts any other disease the same way: `python3 tools/everycure_scores.py <out.csv> MONDO:<id>`.
- **Extracts of the knowledge graph:** the analysis also reads extracts of Every Cure's knowledge graph, the network of facts the model learns from. They are not stored here; the script `kg_links.py` rebuilds them from Every Cure's own files, as described in [`../README.md`](../README.md#data-not-stored). The [`../../reproduce/`](../../reproduce/README.md) folder downloads the whole graph to check the findings, but does not write these extracts.

## License

Every Cure states no license for the `matrix-scores` dataset. Its drug list and indications list state CC BY 4.0. We reproduce these extracts with attribution so that the analysis can be checked, and we will remove them if Every Cure asks. If you use the ranks, cite Every Cure's dataset and its release date, not this repository. The full license notes are in [`../../LICENSE-DATA.md`](../../LICENSE-DATA.md).
