# Tried-drug tables: approved drugs tested in the 13 Batten diseases

Each row of `tried_drugs_all_ncls.csv` is one approved drug tested in one study, in the cells, animals or patients of a Batten disease; the file has 199 rows for 13 diseases. Its main use is to test whether a drug-repurposing model ranks the drugs already tried for a disease higher than random drugs.

## Motivation

We built the tables to test whether Every Cure's drug-repurposing model, MATRIX, ranks drugs already tried in a disease higher than random drugs. A tried-drug table lists the approved drugs (US or EU, for any use, now or in the past) that were tested for an effect on the disease itself, in that disease's cells, animals or patients. Treatment of symptoms, such as seizure medicines given for seizures, is left out. Studies that found no effect are kept as negative samples, because a test set without them can only reward a model.

There is one table for each of the 13 Batten diseases with a known gene (the neuronal ceroid lipofuscinoses, or NCLs, CLN1 to CLN14 without CLN9). This file joins the 13 tables.

## Composition

**File:** `tried_drugs_all_ncls.csv`, 199 rows, 10 columns. One row is one drug in one study.

### Columns

| Column | Meaning and allowed values |
|---|---|
| `disease` | `CLN1` to `CLN14`. CLN9 has no known gene and no table |
| `drug` | Generic name in lower case. Combinations are joined with `+` |
| `model_type` | `cell`, `animal` or `patient` |
| `model_detail` | Free text: the cells, animal model or patients, and often the dose |
| `outcome_direction` | `improved`, `mixed`, `no_effect` or `worse`. "Improved" means that what the study measured moved in the healthy direction. It does not mean the drug slows the disease in people |
| `outcome_summary` | Free text: what was measured and what changed |
| `evidence_level` | `cell`, `animal`, `case_report`, `case_series` or `trial` |
| `pmid_or_nct` | The paper's PubMed number. Two rows carry a ClinicalTrials.gov number and three a thesis handle |
| `link` | A link to the source that opens |
| `source_note` | What was read (abstract, or full text with the section), the citation and caveats. `[DISPUTED]` marks a conflict between sources (11 rows) |

### Counts by disease and direction of result

Counted from the file by `disease` and `outcome_direction`.

| Disease | Rows | Drugs | Improved | Mixed | No effect | Worse |
|---|---|---|---|---|---|---|
| CLN1 | 22 | 13 | 11 | 10 | 1 | 0 |
| CLN2 | 30 | 10 | 23 | 3 | 4 | 0 |
| CLN3 | 67 | 47 | 45 | 14 | 8 | 0 |
| CLN4 | 12 | 8 | 5 | 0 | 6 | 1 |
| CLN5 | 4 | 2 | 3 | 1 | 0 | 0 |
| CLN6 | 10 | 8 | 4 | 2 | 4 | 0 |
| CLN7 | 2 | 2 | 2 | 0 | 0 | 0 |
| CLN8 | 9 | 7 | 5 | 3 | 1 | 0 |
| CLN11 | 22 | 19 | 10 | 2 | 10 | 0 |
| CLN12 | 21 | 11 | 13 | 1 | 5 | 2 |
| All | 199 | | 121 | 36 | 39 | 3 |

CLN10, CLN13 and CLN14 have no row, because the searches found no such study. Most rows are cell or animal studies: by `model_type`, 99 rows are cell studies, 68 animal studies and 32 patient studies (15 case series, 11 trials and 6 case reports by `evidence_level`). The rows cite 109 distinct sources and name 95 distinct drugs or combinations.

The file holds no personal data: the patient rows describe published studies, not individuals.

## Collection process

AI tools drafted the tables for us: Claude Code agents running Anthropic's Claude Opus 5.5 and Claude Sonnet 5.5 (the model that drafted the CLN3 table is not recorded). They searched PubMed and ClinicalTrials.gov for each disease and wrote one row per drug and study. The agents were barred from every file of model ranks and saw none.

Every row was checked against the full text of its source where one could be obtained, by agents that also saw no rank. Rows that rest on an abstract stay in the table, marked as such in `source_note`.

## Preprocessing, cleaning and labeling

`outcome_direction` and `evidence_level` were assigned by the drafting agent from the source, and checked against the full text where one could be obtained. The combined file is built by [`../build_data.py`](../build_data.py), which copies the 13 per-disease tables unchanged and adds the `disease` column. The per-disease tables are `drug_evidence.csv` in [`../../analysis/cln3-check/data/`](../../analysis/cln3-check/data/) and in each disease folder under [`../../analysis/other-ncls-check/diseases/`](../../analysis/other-ncls-check/diseases/).

## Uses

### Intended uses

Use the file as a test set for a drug-repurposing model: do the tried drugs for a disease rank higher than random drugs, and do the `no_effect` rows rank differently from the `improved` ones? Keep the negative samples in. Do not train or score "treats" on these rows: a row says "tested", never "works".

### Known limits

- **Review:** AI tools wrote and checked the rows; no disease expert has reviewed them.
- **Rows that rest on an abstract:** 33 rows rest on the abstract of their source (`source_note` names an abstract and no full text). Every other row was checked against the full text of its source.
- **Few negative results:** about one row in five reports no effect or a worse outcome (42 of 199 rows), because the published record leans toward positive reports.
- **Mostly cell and animal studies:** most patient studies are small, with no comparison group.
- **Empty tables:** an empty table means one search per disease found nothing, not that nothing exists.
- **Approval status:** in the CLN3 table it was taken from general knowledge, not checked against a regulator's database.

## Distribution

The file is part of this repository, as CSV, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite this repository from its [`CITATION.cff`](../../CITATION.cff), with the file name and version, and cite the original paper for any study result.

## Maintenance

The authors of this repository maintain the dataset. Errors can be reported as issues on this repository.
