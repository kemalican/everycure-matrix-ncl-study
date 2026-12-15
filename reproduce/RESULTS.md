# Results of the reproduction script

Every value the study's public pages state about Every Cure's own files matches what the script recomputes from those files: 149 values match and none differs. The script computes 156 more values that those pages do not state. This page reports what the last run of [`check_everycure_files.py`](check_everycure_files.py) found, part by part. The full output, with every record behind each value, is [`results.json`](results.json), and the values the study's pages state are in [`expected.json`](expected.json), each with the section, finding or proposal that states it. How to run the script is in [`README.md`](README.md).

Four terms recur on this page. Every Cure's model, MATRIX, gives each drug a **rank** for every disease, and rank 1 is its best guess at a treatment. The **NCLs** (neuronal ceroid lipofuscinoses) are the 13 Batten diseases. A **training example** is a drug-disease pair the model was told is a real treatment (a known positive) or a real non-treatment (a known negative). Every Cure's **indications list** records approved uses ("on-label") and established unapproved ones ("off-label"). The study's report is [`../REPORT.md`](../REPORT.md), its findings are in [`../FINDINGS.md`](../FINDINGS.md), and the corrections we propose to Every Cure's data are in [`../PROPOSED-CHANGES.md`](../PROPOSED-CHANGES.md).

## Run details

- **Command:** `python check_everycure_files.py --cache <folder> --skip-download`, all six parts, with the 60 files already in the cache.
- **Run time:** 37 seconds, including the sha256 check of all 6.5 GB. Downloading the 60 files took about 7 minutes on our connection.
- **Peak memory:** about 3 GB.
- **Software:** Python 3.14.4, duckdb 2.0.1, macOS-26.5.1-arm64-arm-64bit-Mach-O, 16 cores (the script uses 4 threads).
- **Script:** sha256 `0c7c90dd3ad39571bec422b5a5954f4a1ce1fa0a605564babcefa801a77a9b80`.
- **Files read:** 60 parquet files from six Hugging Face datasets, each pinned to one revision. Every file had the sha256 that Hugging Face lists for it. The list is in [Files read: revisions, sizes and checksums](#files-read).

<a id="comparison-with-the-study-report"></a>

## Comparison with the study report

| | Values |
|---|---|
| Match what the study's pages state | 149 |
| Differ from what the study's pages state | 0 |
| New: computed by the script, not stated in the study's pages | 156 |

**Every value the study's pages state matches, so the script ends with exit code 0.** The study's pages are the report ([`../REPORT.md`](../REPORT.md)), the findings register ([`../FINDINGS.md`](../FINDINGS.md)) and the proposed changes ([`../PROPOSED-CHANGES.md`](../PROPOSED-CHANGES.md)). By part, the matches are 74, 40, 11, 21, 2 and 1, and the new values 39, 47, 18, 10, 13 and 29.

**Values computed by the script that the study's pages do not state.** The main ones:

1. **Layout of the scores file.** The 63,454 training examples are 25,046 known positives and 38,408 known negatives, and none carries a score, a rank or an Every Cure drug ID ([Layout of the scores file](#layout-of-the-scores-file)).
2. **Lysosomal disease terms.** Of the 185 terms under "lysosomal storage disease", 165 have ranked rows and 16 have a known positive ([part 2](#part-2), section c).
3. **Levacetylleucine has two graph nodes.** The node the model scores (`UMLS:C4547971`) has 18 links and no DrugBank identifier; the other (`CHEBI:17786`) carries the DrugBank identifier the drug list gives for the drug ([part 5](#part-5)).
4. **Links and cited papers around each NCL node.** The newest paper cited around the 13 NCL nodes and the CLN3 gene node has PubMed ID 38895469, and the CLN12 node cites no paper ([part 6](#part-6)).

<a id="layout-of-the-scores-file"></a>

## Layout of the scores file

Two features of the scores file explain much of what follows, and part 1 counts both.

- **A training example is a row of its own.** Of 39,508,102 rows, 63,454 are training examples (25,046 known positives, 38,408 known negatives). Such a row holds the drug ID, the disease ID and the label, and nothing else. It has no Every Cure drug ID, no score, no rank, and no value in the indications-list columns (0 with a rank, 0 with an Every Cure drug ID, 0 with an indications-list value).
- **Every other row is a ranked row,** 39,444,648 in all, for 1,748 drugs and 22,581 diseases. No ranked row is a training example. So a pair that is a training example is missing from its disease's ranking, and the indications-list flags can only be seen on pairs that are not training examples.

Across both kinds of row, the file names 3,432 drug IDs and 24,371 disease IDs.

One difference between the dataset card and the file: the card says the column `y` is 2 for an unknown pair. In the file, `y` is empty on those rows.

The definitions relied on, quoted from the matrix-scores dataset card at the pinned revision:

- `is_known_positive`: "`true` if this pair is a confirmed drug-disease treatment association in the training data"
- `is_known_negative`: "`true` if this pair is a confirmed non-treatment association in the training data"
- `rank_drug`: "Rank of this pair among all drugs for the same disease (1 = top drug for this disease)"
- `ec_indications_list_on_label`: "`true` if the pair appears as an on-label indication in the Every Cure indications list"
- `ec_indications_list_off_label`: "`true` if the pair appears as an off-label indication in the Every Cure indications list"

<a id="part-1"></a>

## Part 1. Training examples: none for the 13 NCLs

None of the 13 NCLs has a training example, and neither does the NCL parent term: each has 1,748 ranked drugs and no known positive or known negative. Among the NCL terms checked, only the CLN8 northern epilepsy variant has any (one known positive, four known negatives). Common diseases have many: type 2 diabetes has 110, and the generic epilepsy term 303. All 74 values the study's pages state match.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Rows in the scores file | 39,508,102 | 39,508,102 | match |
| Training examples in the file | 63,454 | 63,454 | match |
| Training examples that carry a rank | 0 | 0 | match |
| Each of the 13 NCLs (CLN1 to CLN8, CLN10 to CLN14): drugs ranked | 1,748 | 1,748 for each of the 13 | match |
| Each of the 13 NCLs: known positives, known negatives | 0 and 0 | 0 and 0 for each of the 13 | match |
| How many of the 13 NCLs have a training example | 0 | 0 | match |
| NCL parent term (MONDO:0016295): training examples | 0 | 0 | match |
| NCL8 northern epilepsy variant (MONDO:0012391): training examples | 5 | 5 | match |
| The same term: known positives | 1 | 1 | match |
| The same term: known negatives | 4 | 4 | match |
| The same term: the known positive | primidone | primidone | match |
| The same term: the known negatives | bethanechol, clozapine, mefloquine, metoclopramide | bethanechol, clozapine, mefloquine, metoclopramide | match |
| Type 2 diabetes: training examples | 110 | 110 | match |
| Type 2 diabetes: known positives | 89 | 89 | match |
| Type 2 diabetes: known negatives | 21 | 21 | match |
| Epilepsy (generic term): training examples | 303 | 303 | match |
| Epilepsy: known positives | 27 | 27 | match |
| Epilepsy: known negatives | 276 | 276 | match |
| Epilepsy: drugs ranked | 1,561 | 1,561 | match |
| Gaucher disease type 1: training examples | 4 | 4 | match |
| Fabry disease: training examples | 2 | 2 | match |
| Fabry disease: known positives, known negatives | 2 and 0 | 2 and 0 | match |

Per disease term:

| Term | ID | Name in the disease list | Rows | Ranked | Known positives | Known negatives |
|---|---|---|---|---|---|---|
| CLN1 | MONDO:0009744 | Neuronal ceroid lipofuscinosis 1 | 1,748 | 1,748 | 0 | 0 |
| CLN2 | MONDO:0008769 | Neuronal ceroid lipofuscinosis 2 | 1,748 | 1,748 | 0 | 0 |
| CLN3 | MONDO:0008767 | Neuronal ceroid lipofuscinosis 3 | 1,748 | 1,748 | 0 | 0 |
| CLN4 | MONDO:0008083 | Ceroid lipofuscinosis, neuronal, 4 (kufs type) | 1,748 | 1,748 | 0 | 0 |
| CLN5 | MONDO:0009745 | Neuronal ceroid lipofuscinosis 5 | 1,748 | 1,748 | 0 | 0 |
| CLN6 | MONDO:0011144 | Ceroid lipofuscinosis, neuronal, 6a | 1,748 | 1,748 | 0 | 0 |
| CLN7 | MONDO:0012588 | Neuronal ceroid lipofuscinosis 7 | 1,748 | 1,748 | 0 | 0 |
| CLN8 | MONDO:0010830 | Neuronal ceroid lipofuscinosis 8 | 1,748 | 1,748 | 0 | 0 |
| CLN10 | MONDO:0012414 | Neuronal ceroid lipofuscinosis 10 | 1,748 | 1,748 | 0 | 0 |
| CLN11 | MONDO:0013866 | Neuronal ceroid lipofuscinosis 11 | 1,748 | 1,748 | 0 | 0 |
| CLN12 | MONDO:0017809 | Parkinsonism due to atp13a2 deficiency | 1,748 | 1,748 | 0 | 0 |
| CLN13 | MONDO:0014147 | Neuronal ceroid lipofuscinosis 13 | 1,748 | 1,748 | 0 | 0 |
| CLN14 | MONDO:0012721 | Progressive myoclonic epilepsy type 3 | 1,748 | 1,748 | 0 | 0 |
| NCL_group | MONDO:0016295 | Neuronal ceroid lipofuscinosis | 1,748 | 1,748 | 0 | 0 |
| NCL8_northern_epilepsy | MONDO:0012391 | Neuronal ceroid lipofuscinosis 8 northern epilepsy variant | 1,749 | 1,744 | 1 | 4 |
| type_2_diabetes | MONDO:0005148 | Type 2 diabetes mellitus | 1,808 | 1,698 | 89 | 21 |
| epilepsy | MONDO:0005027 | Epilepsy | 1,864 | 1,561 | 27 | 276 |
| Gaucher_type_1 | MONDO:0009265 | Gaucher disease type i | 1,749 | 1,745 | 4 | 0 |
| Fabry | MONDO:0010526 | Fabry disease | 1,749 | 1,747 | 2 | 0 |

The training examples of the NCL subtype term, and of Gaucher disease type 1 and Fabry disease for scale:

| Term | Disease ID | Drug ID | Drug | Label |
|---|---|---|---|---|
| Fabry | MONDO:0010526 | CHEBI:83353 | Eliglustat Tartrate | known positive |
| Fabry | MONDO:0010526 | CHEBI:135923 | Migalastat | known positive |
| Gaucher_type_1 | MONDO:0009265 | UNII:27T56C7KK0 | ALGLUCERASE | known positive |
| Gaucher_type_1 | MONDO:0009265 | CHEBI:40009 | Cycloserine | known positive |
| Gaucher_type_1 | MONDO:0009265 | UNII:0R4NLX88O4 | Taliglucerase alfa | known positive |
| Gaucher_type_1 | MONDO:0009265 | UNII:23HYE36B0I | Velaglucerase alfa | known positive |
| NCL8_northern_epilepsy | MONDO:0012391 | CHEBI:8412 | Primidone | known positive |
| NCL8_northern_epilepsy | MONDO:0012391 | CHEBI:3084 | Bethanechol | known negative |
| NCL8_northern_epilepsy | MONDO:0012391 | CHEBI:3766 | Clozapine | known negative |
| NCL8_northern_epilepsy | MONDO:0012391 | CHEBI:107736 | Metoclopramide | known negative |
| NCL8_northern_epilepsy | MONDO:0012391 | CHEBI:63609 | mefloquine | known negative |

Two rows of this small table look out of place. Cycloserine for Gaucher disease type 1 is taken up in [part 4](#part-4), section (b). Eliglustat tartrate (`CHEBI:83353`) is a known positive for Fabry disease, while Every Cure's own indications list has eliglustat for Gaucher disease only (one row, on-label, `MONDO:0018150`); this is proposal [B2](../PROPOSED-CHANGES.md#b2). The scores file has no column that says where a label came from, so the source of either label cannot be named from the public files.

<a id="part-2"></a>

## Part 2. Approved treatments that are not training examples

Most approved drug-disease pairs that are not training examples rank high, and cerliponase alfa for CLN2 is among the lowest. Half of the 1,132 such pairs rank in the top 230 of about 1,748, while cerliponase alfa ranks 1,335 (section c). All 40 values the study's pages state match.

### (a) Cerliponase alfa: rank 1,335 of 1,748 for CLN2

Cerliponase alfa is the one approved NCL treatment. Its drug list entry is `EC:00316`, and the scores call it `UNII:X8R2D92QP1`. It carries the on-label flag for CLN2 and is not a training example under either of its IDs.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Rank for CLN2 (MONDO:0008769) | 1,335 | 1,335 | match |
| Drugs ranked for CLN2 | 1,748 | 1,748 | match |
| Treat score for CLN2 (`untransformed_treat_score`) | 0.0000084 | 8.398255886277184e-06 | match |
| Not-treat score (`not treat score`) | not stated | 6.444990958698327e-07 | new |
| Unknown score (`unknown score`) | 0.99999 | 0.9999909400939941 | match |
| On-label flag | yes | yes | match |
| Known positive | no | no | match |
| Known negative | no | no | match |
| Training rows for this drug and CLN2, under either of its IDs | 0 | 0 | match |
| Other flags set (trial flags, off-label flags) | not stated | (none) | new |
| Rank for CLN3 (MONDO:0008767) | 812 | 812 | match |
| Indications-list rows for any of the 13 NCLs | 1 | 1 | match |
| Indications-list rows for CLN3 | 0 | 0 | match |

Its one row in the indications list: `EC:00316`, "Recombinant human cerliponase alfa", `MONDO:0008769`, "neuronal ceroid lipofuscinosis 2", on-label. Both full score rows (CLN2 and CLN3, all 25 columns) are in `results.json`.

### (b) Levacetylleucine, with arimoclomol and miglustat for contrast

Levacetylleucine, approved for Niemann-Pick disease type C, ranks 915 of 1,744 for that disease and 1,312 of 1,748 for type C1. The type C term has 1,744 ranked drugs, not 1,748, because four of its pairs are training examples and a training example carries no rank.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Levacetylleucine: rank for Niemann-Pick disease type C (MONDO:0018982) | 915 | 915 | match |
| Drugs ranked for type C | 1,744 | 1,744 | match |
| Levacetylleucine: rank for type C1 (MONDO:0009757) | 1,312 | 1,312 | match |
| Drugs ranked for type C1 | 1,748 | 1,748 | match |
| Levacetylleucine and type C: on-label flag | yes | yes | match |
| Levacetylleucine and type C: training rows | 0 | 0 | match |
| Arimoclomol: rank for type C1 | 1,512 | 1,512 | match |
| Arimoclomol: rank for type C | 811 | 811 | match |
| Miglustat: rank for type C1 | not stated | 424 | new |

| Drug | Drug list ID | ID in the scores | Disease term | Rank | Of | On-label flag | Indications list | Training example |
|---|---|---|---|---|---|---|---|---|
| Levacetylleucine | EC:00905 | UMLS:C4547971 | Niemann_Pick_C | 915 | 1,744 | yes | on-label | no |
| Levacetylleucine | EC:00905 | UMLS:C4547971 | Niemann_Pick_C1 | 1,312 | 1,748 | no | no row | no |
| Arimoclomol | EC:00107 | UNII:EUT3557RT5 | Niemann_Pick_C | 811 | 1,744 | yes | on-label | no |
| Arimoclomol | EC:00107 | UNII:EUT3557RT5 | Niemann_Pick_C1 | 1,512 | 1,748 | no | no row | no |
| Miglustat | EC:01055 | CHEBI:50381 | Niemann_Pick_C | (none) | 1,744 | (none) | off-label | known positive |
| Miglustat | EC:01055 | CHEBI:50381 | Niemann_Pick_C1 | 424 | 1,748 | no | no row | no |

The type C term has four training examples: miglustat as a known positive, and alemtuzumab, busulfan and cyclophosphamide as known negatives. The indications list marks miglustat off-label for type C, and marks arimoclomol and levacetylleucine on-label. So the off-label drug is a training example for this disease and the two on-label drugs are not. The type C1 term has no training example and no indications-list row.

### (c) Indications list compared with the scores file

Most of Every Cure's 2,034 on-label pairs are not training examples. Of them, 833 (41%) are known positives and 1,132 (56%) are ranked and are not training examples. Another 6 are labeled known negatives, and 63 are not in the scores file at all (56 because the drug has no row in the file, 7 because the pair is missing).

Counting the flags on the rows of the scores file alone gives a result that looks decisive and is not. There, 1,132 rows carry the on-label flag and none of them is a known positive or a known negative (0 and 0). That is true by construction, because the flags are only filled in on ranked rows and a ranked row is never a training example. The same holds for the 493 rows with the off-label flag.

The script therefore joins the indications list itself (2,780 pairs: 2,034 on-label, 746 off-label) to the scores file. A drug is matched to ranked rows by its Every Cure ID, and to training rows by the ID the scores use for it or the ID the list gives.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Pairs in the indications list | 2,780 (stated as about 2,780) | 2,780 | match |
| On-label pairs | 2,034 | 2,034 | match |
| On-label pairs that are known positives | 833 | 833 | match |
| On-label pairs that are known negatives | 6 | 6 | match |
| Off-label pairs that are known negatives | 3 | 3 | match |
| On-label pairs that are ranked and not training examples | 1,132 | 1,132 | match |
| Their middle rank | 230 | 230 | match |
| Of them, pairs in the top 100 | 392 | 392 | match |
| Pairs that rank as low as cerliponase alfa for CLN2 (1,335) or lower | 44 (4%) | 44 (3.9%) | match |
| Pairs that rank as low as levacetylleucine for Niemann-Pick disease type C (915) or lower | 153 (14%) | 153 (13.5%) | match |

| Marked in the list | What the scores file holds | Pairs |
|---|---|---|
| on-label | ranked, not a training example | 1,132 |
| on-label | known positive | 833 |
| on-label | absent: the drug has no row in the scores file | 56 |
| on-label | absent: the drug is scored, this pair is not in the file | 7 |
| on-label | known negative | 6 |
| off-label | ranked, not a training example | 493 |
| off-label | known positive | 219 |
| off-label | absent: the drug has no row in the scores file | 27 |
| off-label | absent: the drug is scored, this pair is not in the file | 4 |
| off-label | known negative | 3 |

The flag and the list agree. Every ranked pair that is on the list carries the right flag (0 on-label and 0 off-label pairs without it). No row carries a flag without a row in the list (0). No listed pair is both ranked and a training example.

**Dataset cards on the listed pairs.** The script prints these passages, quoted from the cards at the pinned revisions:

- matrix-scores card, under the heading "Ground Truth Labels": "These flags indicate whether a drug-disease pair appears in curated reference datasets used during model training and evaluation."
- matrix-scores card, `ec_indications_list_on_label`: "`true` if the pair appears as an on-label indication in the Every Cure indications list"
- indications-list card: "The Every Cure Indications List is a manually curated list of on-label and off-label indications used by the MATRIX project for drug repurposing predictions."

Whether these pairs are left out of training on purpose is one of the [questions for Every Cure](../REPORT.md#questions-for-every-cure) in the study report.

**Model ranks of the 1,132 pairs.** The model ranks most approved uses it was not given as training examples well, and cerliponase alfa for CLN2 is in the worst 4%. Rank is among about 1,748 drugs; 1 is best.

| | Rank |
|---|---|
| Best | 1 |
| First quartile | 45.75 |
| Median | 230 |
| Third quartile | 606 |
| Worst | 1,716 |
| Pairs in the top 100 | 392 |
| Pairs in the bottom half (rank above 874) | 165 |

In bins of 100 ranks (`rank_histogram` in `results.json`):

| From rank | To rank | Pairs |
|---|---|---|
| 1 | 100 | 392 |
| 101 | 200 | 143 |
| 201 | 300 | 113 |
| 301 | 400 | 83 |
| 401 | 500 | 67 |
| 501 | 600 | 46 |
| 601 | 700 | 56 |
| 701 | 800 | 40 |
| 801 | 900 | 34 |
| 901 | 1,000 | 42 |
| 1,001 | 1,100 | 30 |
| 1,101 | 1,200 | 19 |
| 1,201 | 1,300 | 16 |
| 1,301 | 1,400 | 12 |
| 1,401 | 1,500 | 23 |
| 1,501 | 1,600 | 5 |
| 1,601 | 1,700 | 7 |
| 1,701 | 1,748 | 4 |

Three approved lysosomal treatments compared with that spread. "At this rank or worse" counts the pairs, among the 1,132, whose rank is the same or a larger number; a pair that is itself one of the 1,132 is counted.

| Drug | Disease term | Disease ID | Rank | Is itself one of the pairs | Pairs at this rank or worse | Share |
|---|---|---|---|---|---|---|
| Cerliponase alfa | CLN2 | MONDO:0008769 | 1,335 | yes | 44 | 3.9% |
| Levacetylleucine | Niemann_Pick_C | MONDO:0018982 | 915 | yes | 153 | 13.5% |
| Levacetylleucine | Niemann_Pick_C1 | MONDO:0009757 | 1,312 | no | 48 | 4.2% |

**Listed pairs that the scores file labels a known negative.** These nine pairs are on Every Cure's indications list as real uses, and are training examples of a non-treatment (proposal [B1](../PROPOSED-CHANGES.md#b1)):

| Row in the list | Drug list ID | Drug | ID in the scores | Disease ID | Disease | Marked |
|---|---|---|---|---|---|---|
| 412 | EC:00172 | Bendamustine | CHEBI:135515 | MONDO:0100280 | Waldenstrom macroglobulinemia | on-label |
| 1343 | EC:00601 | Epinephrine | CHEBI:28918 | MONDO:0004979 | asthma | on-label |
| 2387 | EC:00933 | Liothyronine | CHEBI:18258 | MONDO:0004425 | hyperthyroidism | on-label |
| 2191 | EC:00959 | Lubiprostone | UNII:7662KG2R6K | MONDO:0005052 | irritable bowel syndrome | on-label |
| 2327 | EC:01027 | Methscopolamine | CHEBI:135361 | MONDO:0004247 | Peptic Ulcer Disease | on-label |
| 2463 | EC:01109 | Natalizumab | UNII:3JB47N2Q2P | MONDO:0005314 | relapsing-remitting multiple sclerosis | on-label |
| 75 | EC:00041 | Alemtuzumab | UNII:3A189DH42V | MONDO:0015909 | aplastic anemia | off-label |
| 1765 | EC:00785 | Hydrochlorothiazide | CHEBI:5778 | MONDO:0957318 | nephrolithiasis, calcium oxalate | off-label |
| 2146 | EC:00938 | Lithium | CHEBI:6504 | MONDO:0002009 | major depressive disorder | off-label |

**On-label pairs for lysosomal storage diseases.** Of the 25 on-label pairs for a lysosomal storage disease, 19 are not known positives, and their ranks spread from 58 to 1,447 (proposal [B3](../PROPOSED-CHANGES.md#b3)). Every Cure's disease list has no lysosomal category, so the script uses the term "lysosomal storage disease" (`MONDO:0002561`) and everything below it in the MONDO disease ontology: 185 terms, all in Every Cure's disease list.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Lysosomal disease terms (MONDO) | 185 | 185 | match |
| Lysosomal terms with ranked rows | not stated | 165 | new |
| Lysosomal terms with a known positive | not stated | 16 | new |
| On-label pairs for a lysosomal term | 25 | 25 | match |
| Of those, known positives | 6 | 6 | match |
| Of those, not known positives | 19 | 19 | match |

| Row in the list | Drug list ID | Drug name in the list | Disease ID | Disease | What the scores file holds | Rank |
|---|---|---|---|---|---|---|
| 70 | EC:00033 | Agalsidase beta | MONDO:0010526 | Fabry disease | ranked, not a training example | 358 |
| 1851 | EC:00818 | Imiglucerase | MONDO:0018150 | Gaucher disease | ranked, not a training example | 516 |
| 3533 | EC:01558 | Taliglucerase alfa | MONDO:0018150 | Gaucher disease | ranked, not a training example | 574 |
| 3992 | EC:01729 | Velaglucerase alfa | MONDO:0018150 | Gaucher disease | ranked, not a training example | 894 |
| 2379 | EC:01055 | Miglustat | MONDO:0009265 | Gaucher disease type I | ranked, not a training example | 58 |
| 2023 | EC:00884 | Laronidase | MONDO:0011758 | Hurler syndrome | ranked, not a training example | 947 |
| 2024 | EC:00884 | Laronidase | MONDO:0011759 | Hurler-Scheie syndrome | ranked, not a training example | 651 |
| 216 | EC:00107 | Arimoclomol | MONDO:0018982 | Niemann-Pick disease type C | ranked, not a training example | 811 |
| 2080 | EC:00905 | Levacetylleucine | MONDO:0018982 | Niemann-Pick disease type C | ranked, not a training example | 915 |
| 2025 | EC:00884 | Laronidase | MONDO:0011760 | Scheie syndrome | ranked, not a training example | 932 |
| 3995 | EC:01730 | Velmanase alfa | MONDO:0009561 | alpha-mannosidosis | ranked, not a training example | 934 |
| 812 | EC:00322 | Chenodeoxycholic acid | MONDO:0008948 | cerebrotendinous xanthomatosis | ranked, not a training example | 715 |
| 321 | EC:00136 | Avalglucosidase alfa | MONDO:0009290 | glycogen storage disease II | ranked, not a training example | 1,433 |
| 2381 | EC:01055 | Miglustat | MONDO:0009290 | glycogen storage disease II | ranked, not a training example | 264 |
| 875 | EC:00347 | Cipaglucosidase alfa | MONDO:0018485 | glycogen storage disease due to acid maltase deficiency, late-onset | ranked, not a training example | 959 |
| 3295 | EC:01465 | Sebelipase alfa | MONDO:0800449 | lysosomal acid lipase deficiency | ranked, not a training example | 472 |
| 4034 | EC:01738 | Vestronidase alfa | MONDO:0009662 | mucopolysaccharidosis type 7 | ranked, not a training example | 1,447 |
| 3090 | EC:00316 | Recombinant human cerliponase alfa | MONDO:0008769 | neuronal ceroid lipofuscinosis 2 | ranked, not a training example | 1,335 |
| 1034 | EC:00417 | Cysteamine | MONDO:0009064 | ocular cystinosis | ranked, not a training example | 372 |
| 1287 | EC:00572 | Eliglustat | MONDO:0018150 | Gaucher disease | known positive | (none) |
| 3535 | EC:01558 | Taliglucerase alfa | MONDO:0009265 | Gaucher disease type I | known positive | (none) |
| 1832 | EC:00811 | Idursulfase | MONDO:0010674 | Hunter Syndrome | known positive | (none) |
| 1289 | EC:00574 | Elosulfase alfa | MONDO:0009659 | mucopolysaccharidosis type 4A | known positive | (none) |
| 1634 | EC:00735 | Galsulfase | MONDO:0009661 | mucopolysaccharidosis type 6 | known positive | (none) |
| 1033 | EC:00417 | Cysteamine | MONDO:0100151 | nephropathic cystinosis | known positive | (none) |

This table misses three drugs that Every Cure's own graph or training labels tie to a lysosomal disease: olipudase alfa, pegunigalsidase alfa and migalastat. The indications list files them under a disease that is not lysosomal ([part 4](#part-4), section d).

<a id="part-3"></a>

## Part 3. Similarity of the NCL rankings

The 13 NCL rankings are strongly alike, and the Dravet syndrome ranking is about as close to them as they are to each other. The 78 pairs of NCLs correlate between 0.714 and 0.854 (median 0.786), and the NCLs correlate with Dravet syndrome at a median of 0.776. All 11 values the study's pages state match; the pages give correlations to two decimals.

The Spearman correlation is a rank correlation: 1 means two diseases rank the drugs in the same order, and 0 means the orders are unrelated. The script computes it between two diseases over the drugs ranked for both, with ranks re-ranked within those shared drugs. The "report rule" below is the plain correlation of the two `rank_drug` columns over the shared drugs, without re-ranking. The two agree exactly when both diseases rank the same drugs, which is the case for all 78 pairs of NCLs (largest gap 0). They differ in the third decimal for the generic epilepsy term, which ranks 1,561 drugs. No disease has tied ranks.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Pairs among the 13 NCLs | 78 | 78 | match |
| Lowest correlation | 0.71 | 0.714 | match |
| Median correlation | 0.79 | 0.7861 | match |
| Highest correlation | 0.85 | 0.8541 | match |
| Pair that agrees least | not stated | CLN2 and CLN13 | new |
| Pair that agrees most | not stated | CLN7 and CLN11 | new |
| 13 NCLs against Dravet syndrome, median (Spearman) | 0.78 | 0.7759 | match |
| Same, report rule | not stated | 0.7759 | new |
| Against Niemann-Pick disease type C1 (Spearman) | 0.73 | 0.7298 | match |
| Same, report rule | not stated | 0.7298 | new |
| Against Pompe disease (Spearman) | 0.56 | 0.5552 | match |
| Same, report rule | not stated | 0.5552 | new |
| Against Fabry disease (Spearman) | 0.50 | 0.5028 | match |
| Same, report rule | not stated | 0.5028 | new |
| Against asthma (Spearman) | 0.37 | 0.3699 | match |
| Same, report rule | not stated | 0.3699 | new |
| Against Gaucher disease type 1 (Spearman) | 0.22 | 0.216 | match |
| Same, report rule | not stated | 0.216 | new |
| Against the generic epilepsy term (Spearman) | 0.16 | 0.1583 | match |
| Same, report rule | not stated | 0.155 | new |
| Against the NCL parent term, report rule | not stated | 0.7528 | new |
| Against type 2 diabetes, report rule | not stated | 0.3628 | new |
| First 15 drugs of the CLN3 ranking | not stated | Valproic acid, Bromocriptine, Prednisone, Selegiline, Carbamazepine, Riluzole, Thalidomide, Lorazepam, Risperidone, Clonidine, Lamotrigine, Clozapine, Acetazolamide, Hydrocortisone, Dexamethasone | new |

Each of the 13 NCL rankings against another disease's ranking:

| Compared with | ID | Shared drugs | Median (Spearman) | Lowest of 13 | Highest of 13 | Median (report rule) |
|---|---|---|---|---|---|---|
| Dravet | MONDO:0100135 | 1,747 | 0.7759 | 0.7023 | 0.8339 | 0.7759 |
| Niemann_Pick_C1 | MONDO:0009757 | 1,748 | 0.7298 | 0.6898 | 0.7612 | 0.7298 |
| Pompe | MONDO:0009290 | 1,748 | 0.5552 | 0.4744 | 0.6605 | 0.5552 |
| Fabry | MONDO:0010526 | 1,747 | 0.5028 | 0.435 | 0.6398 | 0.5028 |
| asthma | MONDO:0004979 | 1,660 | 0.3699 | 0.2897 | 0.4239 | 0.3699 |
| Gaucher_type_1 | MONDO:0009265 | 1,745 | 0.216 | 0.1179 | 0.4007 | 0.216 |
| epilepsy | MONDO:0005027 | 1,561 | 0.1583 | 0.1155 | 0.2507 | 0.155 |
| NCL_group | MONDO:0016295 | 1,748 | 0.7528 | 0.7267 | 0.8068 | 0.7528 |
| Niemann_Pick_C | MONDO:0018982 | 1,744 | 0.6479 | 0.6127 | 0.7234 | 0.6479 |
| type_2_diabetes | MONDO:0005148 | 1,698 | 0.3628 | 0.2604 | 0.4688 | 0.3628 |

All 78 pair values are in `results.json` (`3.ncl_pairs`), and the script prints them as a 13 by 13 table.

<a id="part-4"></a>

## Part 4. Records that look like errors

Four kinds of record in Every Cure's files look wrong:

- a duplicate cerliponase alfa node links the drug to 19 NCL terms (section a);
- cycloserine is a known treatment for six Gaucher disease terms (section b);
- agalsidase alfa and beta share one drug-list entry (section c);
- some indications-list rows are filed under unrelated diseases (section d).

All 21 values the study's pages state match, and proposals [A1](../PROPOSED-CHANGES.md#a1) to [A4](../PROPOSED-CHANGES.md#a4) set out the corrections. Each record is given with its identifiers so that it can be found. Nothing in this part was checked against a source outside Every Cure's files.

### (a) Cerliponase alfa and CLN3 in the graph

The graph says cerliponase alfa treats CLN3 through one link recorded in both directions, and that link is part of a larger pattern on a duplicate drug node.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Links between a cerliponase alfa node and the CLN3 disease node (MONDO:0008767) | 2 | 2 | match |
| Source of those links | infores:primekg | infores:primekg | match |
| Relation of those links | biolink:treats | biolink:treats | match |
| Of those links, on the node the model scores | 0 | 0 | match |
| DrugCentral "applied to treat" links to CLN2 (MONDO:0008769) | 1 | 1 | match |
| Graph nodes named cerliponase alfa | 3 | 3 | match |
| Disease terms with a "treats" link to a cerliponase alfa node | 19 | 19 | match |
| Of the 13 NCLs, those with such a link | CLN1, CLN2, CLN3, CLN4, CLN5, CLN6, CLN7, CLN8, CLN10, CLN11, CLN13 | CLN1, CLN2, CLN3, CLN4, CLN5, CLN6, CLN7, CLN8, CLN10, CLN11, CLN13 | match |

The graph has three nodes named cerliponase alfa:

| Node | Name | Category | Came from | Equivalent IDs | The node the model scores | Listed as an equivalent ID by the scored node |
|---|---|---|---|---|---|---|
| UNII:X8R2D92QP1 | Cerliponase alfa | biolink:Drug | rtxkg2, robokop | 65 | yes | yes |
| ATC:A16AB17 | cerliponase alfa | biolink:Drug | rtxkg2 | 5 | no | no |
| UMLS:C4475875 | Cerliponase alfa | biolink:Protein | primekg | 0 | no | yes |

The node `UMLS:C4475875` comes from PrimeKG, has no equivalent identifiers of its own, and is typed as a protein. The scored node `UNII:X8R2D92QP1` lists `UMLS:C4475875` among its own equivalent identifiers, yet the two are not merged. All the PrimeKG "treats" links sit on that second node. The two links with CLN3:

| subject | predicate | object | primary_knowledge_source | upstream_data_source | knowledge_level | agent_type | publications |
|---|---|---|---|---|---|---|---|
| MONDO:0008767 | biolink:treats | UMLS:C4475875 | infores:primekg | primekg | knowledge_assertion | not_provided | (none) |
| UMLS:C4475875 | biolink:treats | MONDO:0008767 | infores:primekg | primekg | knowledge_assertion | not_provided | (none) |

For contrast, the four links with CLN2:

| subject | predicate | object | primary_knowledge_source | upstream_data_source | publications |
|---|---|---|---|---|---|
| MONDO:0008769 | biolink:treats | UMLS:C4475875 | infores:primekg | primekg | (none) |
| UMLS:C4475875 | biolink:treats | MONDO:0008769 | infores:primekg | primekg | (none) |
| UNII:X8R2D92QP1 | biolink:applied_to_treat | MONDO:0008769 | infores:drugcentral | rtxkg2 | (none) |
| UNII:X8R2D92QP1 | biolink:treats_or_applied_or_studied_to_treat | MONDO:0008769 | infores:semmeddb | rtxkg2, robokop | PMC:8504808, PMC:8120778, PMC:8503617, PMC:9283362, PMC:7602164, PMID:31884868, PMID:33202105, PMID:33956290, PMID:33990214 |

Every "treats" link of a cerliponase alfa node, by disease (a link recorded in both directions counts as 2):

| Drug node | Disease ID | Disease | One of the 13 | Links | Source |
|---|---|---|---|---|---|
| UMLS:C4475875 | MONDO:0008083 | Ceroid lipofuscinosis, neuronal, 4 (kufs type) | CLN4 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0008767 | Neuronal ceroid lipofuscinosis 3 | CLN3 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0008768 | Ceroid lipofuscinosis, neuronal, 6b (kufs type) |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0008769 | Neuronal ceroid lipofuscinosis 2 | CLN2 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0008956 | obsolete congenital neuronal ceroid lipofuscinosis |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0009744 | Neuronal ceroid lipofuscinosis 1 | CLN1 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0009745 | Neuronal ceroid lipofuscinosis 5 | CLN5 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0010830 | Neuronal ceroid lipofuscinosis 8 | CLN8 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0011144 | Ceroid lipofuscinosis, neuronal, 6a | CLN6 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0012188 | Neuronal ceroid lipofuscinosis 9 |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0012414 | Neuronal ceroid lipofuscinosis 10 | CLN10 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0012588 | Neuronal ceroid lipofuscinosis 7 | CLN7 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0013866 | Neuronal ceroid lipofuscinosis 11 | CLN11 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0014147 | Neuronal ceroid lipofuscinosis 13 | CLN13 | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0015674 | Late infantile neuronal ceroid lipofuscinosis |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0016295 | Neuronal ceroid lipofuscinosis | NCL_group | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0019260 | Adult neuronal ceroid lipofuscinosis |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0019261 | Infantile neuronal ceroid lipofuscinosis |  | 2 | infores:primekg |
| UMLS:C4475875 | MONDO:0019262 | Batten disease |  | 2 | infores:primekg |
| UNII:X8R2D92QP1 | MONDO:0015674 | Late infantile neuronal ceroid lipofuscinosis |  | 1 | infores:drugcentral |

So the record to look at is not one link but the node `UMLS:C4475875`. It says cerliponase alfa treats 19 NCL disease terms, while Every Cure's indications list has the drug for one (CLN2). The node also duplicates the scored drug node. A possible cause, as an inference: PrimeKG groups many NCLs on one disease node, and the grouped node was expanded to every member.

### (b) Cycloserine as a known positive for Gaucher disease

Cycloserine is a known positive for six of the eight Gaucher disease terms in Every Cure's disease list.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Gaucher terms for which cycloserine is a known positive | 6 | 6 | match |
| Gaucher disease type 1 among them | yes | yes | match |
| The six terms | MONDO:0009265, MONDO:0009266, MONDO:0009267, MONDO:0011945, MONDO:0012517, MONDO:0018150 | the same six | match |

Cycloserine is drug list entry `EC:00413`; the scores call it `CHEBI:40009`. All its known positives (17 rows; `y` = 1 in each):

| source | target | Disease name | A Gaucher term |
|---|---|---|---|
| CHEBI:40009 | MONDO:0009265 | Gaucher disease type i | yes |
| CHEBI:40009 | MONDO:0009266 | Gaucher disease type ii | yes |
| CHEBI:40009 | MONDO:0009267 | Gaucher disease type iii | yes |
| CHEBI:40009 | MONDO:0011945 | Gaucher disease perinatal lethal | yes |
| CHEBI:40009 | MONDO:0012517 | Gaucher disease due to saposin c deficiency | yes |
| CHEBI:40009 | MONDO:0018150 | Gaucher disease | yes |
| CHEBI:40009 | DOID:12739 | obsolete bronchial tuberculosis | no |
| CHEBI:40009 | DOID:2005 | obsolete tracheal tuberculosis | no |
| CHEBI:40009 | DOID:280 | obsolete ear tuberculosis | no |
| CHEBI:40009 | DOID:587 | obsolete tuberculous lung cavity | no |
| CHEBI:40009 | MONDO:0000369 | Abdominal tuberculosis | no |
| CHEBI:40009 | MONDO:0000813 | Cardiac tuberculosis | no |
| CHEBI:40009 | MONDO:0005861 | Multidrug-resistant tuberculosis | no |
| CHEBI:40009 | MONDO:0006052 | Pulmonary tuberculosis | no |
| CHEBI:40009 | MONDO:0018076 | Tuberculosis | no |
| CHEBI:40009 | UMLS:C0275962 | Chronic tuberculosis | no |
| CHEBI:40009 | UMLS:C0577708 | Urinary tract infection caused by Escherichia coli | no |

The other rows are tuberculosis terms and one urinary tract infection. The scores file has no column that says where a label came from, so the source row cannot be named from the public files.

### (c) Agalsidase alfa and agalsidase beta in the drug list

The drug list holds agalsidase alfa and agalsidase beta as one entry, marked not approved in the USA.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Drug-list entries named agalsidase beta | 0 | 0 | match |
| The entry that mentions both | EC:00033 | EC:00033 | match |
| Its name | Agalsidase alfa | Agalsidase alfa | match |
| Its synonyms | not stated | Recombinant human alpha-galactosidase a, Alpha galactosidase, Agalsidase beta | new |
| Its `aggregated_with` field | empty | (none) | match |
| Its `approved_usa` field | NOT_APPROVED | NOT_APPROVED | match |
| Drug name used for that entry in the indications list | Agalsidase beta | Agalsidase beta | match |

The whole entry: id `EC:00033`, name "Agalsidase alfa", translator_id `UNII:2HLC17MX9G`, drugbank_id `DB15874`, synonyms "Recombinant human alpha-galactosidase a", "Alpha galactosidase", "Agalsidase beta", aggregated_with empty, approved_usa `NOT_APPROVED`, deleted false. So the two drugs are one entry: agalsidase beta is recorded as a synonym of agalsidase alfa, not through the `aggregated_with` field that 28 other entries use for merged drugs. The indications list calls the same entry "Agalsidase beta" and marks it on-label for Fabry disease, while the drug list marks the entry as not approved in the USA. One `approved_usa` value cannot describe both drugs; proposal [A3](../PROPOSED-CHANGES.md#a3) takes this up.

### (d) Indications-list rows under achondroplasia and factor XIII deficiency: olipudase alfa, pegunigalsidase alfa, migalastat and inclisiran

Four indications-list rows file a drug under a disease it is not known to treat: olipudase alfa under achondroplasia, and pegunigalsidase alfa, migalastat and inclisiran under factor XIII deficiency.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Olipudase alfa: diseases listed | achondroplasia | achondroplasia | match |
| Pegunigalsidase alfa: diseases listed | factor XIII, A subunit, deficiency of | factor XIII, A subunit, deficiency of | match |
| Olipudase alfa: diseases the graph says it treats (DrugCentral links) | Niemann-Pick disease types A and B | Niemann-pick disease type a, Niemann-pick disease type b | match |
| Pegunigalsidase alfa: diseases the graph says it treats (DrugCentral links) | Fabry disease | Fabry disease | match |

Each of the first two drugs has one row in the indications list, and in each the disease is not one that Every Cure's own graph says the drug treats:

| Row | ec_id | translator_id | drugbank_id | drug_name | target | disease_name | on_label | The graph (DrugCentral) says it treats |
|---|---|---|---|---|---|---|---|---|
| 2614 | EC:01177 | UNII:6D5766Q4OP | DB12835 | Olipudase alfa | MONDO:0007037 | achondroplasia | yes | MONDO:0009756 Niemann-pick disease type a, MONDO:0011871 Niemann-pick disease type b |
| 2756 | EC:01247 | UNII:8M7V7Q6537 | DB14992 | Pegunigalsidase alfa | MONDO:0013187 | factor XIII, A subunit, deficiency of | yes | MONDO:0010526 Fabry disease |

The fault carries into the scores file, where the on-label flag sits on the wrong pair:

| Drug | Disease ID | Disease | Rank | On-label flag |
|---|---|---|---|---|
| Olipudase alfa | MONDO:0011871 | Niemann-pick disease type b | 1,050 | no |
| Olipudase alfa | MONDO:0009756 | Niemann-pick disease type a | 1,220 | no |
| Olipudase alfa | MONDO:0007037 | Achondroplasia | 1,422 | yes |
| Pegunigalsidase alfa | MONDO:0010526 | Fabry disease | 876 | no |
| Pegunigalsidase alfa | MONDO:0013187 | Factor xiii, a subunit, deficiency of | 1,180 | yes |

Every indications-list row with one of those two diseases, since other rows may share the fault:

| Row | ec_id | drug_name | target | disease_name | on_label | off_label |
|---|---|---|---|---|---|---|
| 2614 | EC:01177 | Olipudase alfa | MONDO:0007037 | achondroplasia | yes | no |
| 4141 | EC:01762 | Vosoritide | MONDO:0007037 | achondroplasia | yes | no |
| 1473 | EC:00384 | Factor XIII A-subunit | MONDO:0013187 | factor XIII, A subunit, deficiency of | yes | no |
| 1876 | EC:00824 | Inclisiran | MONDO:0013187 | factor XIII, A subunit, deficiency of | no | yes |
| 2377 | EC:01053 | Migalastat | MONDO:0013187 | factor XIII, A subunit, deficiency of | yes | no |
| 2756 | EC:01247 | Pegunigalsidase alfa | MONDO:0013187 | factor XIII, A subunit, deficiency of | yes | no |

Migalastat is a known positive for Fabry disease in the scores file ([part 1](#part-1)), and its only row in the indications list is this one, under factor XIII deficiency, like pegunigalsidase alfa. Inclisiran has two other rows in the list, for coronary atherosclerosis and familial hypercholesterolemia, so its row under this disease also looks out of place.

<a id="part-5"></a>

## Part 5. Levacetylleucine in the graph

Neither levacetylleucine node has a "treats" link to Niemann-Pick disease type C or type C1: the scored node has one text-mined "associated with" link to type C, and the other node has none. Both values the study's pages state match.

| What | What we reported | What the script found | Result |
|---|---|---|---|
| Links between the scored levacetylleucine node and Niemann-Pick disease type C1 (MONDO:0009757) | 0 | 0 | match |
| Graph nodes for levacetylleucine | not stated | 2 | new |
| Links of the scored node (UMLS:C4547971) | not stated | 18 | new |
| Links between the scored node and type C (MONDO:0018982) | 1 | 1 | match |
| Links of the second node (CHEBI:17786) | not stated | 19 | new |
| Links between the second node and type C | not stated | 0 | new |
| Links between the second node and type C1 | not stated | 0 | new |

The drug list entry is `EC:00905`, "Levacetylleucine", synonym "L-acetylleucine", DrugBank `DB16956`. The graph has two nodes for it:

| Node | Name | Category | Came from | Equivalent IDs | The node the model scores | Carries DrugBank DB16956 |
|---|---|---|---|---|---|---|
| UMLS:C4547971 | Levacetylleucine | biolink:Drug | rtxkg2 | 2 | yes | no |
| CHEBI:17786 | L-Acetylleucine | biolink:Drug | rtxkg2, robokop | 22 | no | yes |

The node the model scores has two equivalent identifiers and does not carry the DrugBank identifier that the drug list gives for this drug. The second node does. The two are joined only by a "close match" link.

| Drug | Node | Node name | All links | Links to type C | Relation (source) | Links to type C1 | Relation (source) |
|---|---|---|---|---|---|---|---|
| Levacetylleucine | UMLS:C4547971 | Levacetylleucine | 18 | 1 | associated_with (semmeddb) | 0 | (none) |
| Levacetylleucine | CHEBI:17786 | L-Acetylleucine | 19 | 0 | (none) | 0 | (none) |
| Arimoclomol | UNII:EUT3557RT5 | Arimoclomol | 108 | 1 | treats_or_applied_or_studied_to_treat (semmeddb) | 1 | treats_or_applied_or_studied_to_treat (text-mining-provider-targeted) |
| Miglustat | CHEBI:50381 | Miglustat | 755 | 6 | affects (semmeddb), applied_to_treat (drugcentral), drug_regulatory_status_world_wide (repodb), treats (drugcentral), treats (primekg), treats_or_applied_or_studied_to_treat (semmeddb) | 3 | treats (primekg), treats_or_applied_or_studied_to_treat (text-mining-provider-targeted) |

The one link between levacetylleucine and Niemann-Pick disease type C is "associated with", text-mined (SemMedDB), citing `PMID:34387740`. There is no "treats" or "applied to treat" link, and no link at all to type C1. Miglustat, by contrast, has DrugCentral and PrimeKG treatment links to both terms.

Every link of the scored node `UMLS:C4547971`:

| subject | Name | predicate | object | Name | primary_knowledge_source | publications |
|---|---|---|---|---|---|---|
| CHEBI:166830 | N-acetyl-leucine | biolink:close_match | UMLS:C4547971 | Levacetylleucine | infores:mesh | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:close_match | UMLS:C4547971 | Levacetylleucine | infores:drugbank | (none) |
| UMLS:C2267094 | L [Preparations] | biolink:subclass_of | UMLS:C4547971 | Levacetylleucine | infores:medrt-umls | (none) |
| UMLS:C4547971 | Levacetylleucine | biolink:affects | UMLS:C2348693 | Flux | infores:semmeddb | PMID:33927281 |
| UMLS:C4547971 | Levacetylleucine | biolink:associated_with | MONDO:0018982 | Niemann-pick disease type c | infores:semmeddb | PMID:34387740 |
| UMLS:C4547971 | Levacetylleucine | biolink:coexists_with | UMLS:C0162326 | DNA Sequence | infores:semmeddb | PMID:33482890 |
| UMLS:C4547971 | Levacetylleucine | biolink:interacts_with | UMLS:C0002520 | Amino Acids | infores:semmeddb | PMID:36456200 |
| UMLS:C4547971 | Levacetylleucine | biolink:subclass_of | CHEBI:166830 | N-acetyl-leucine | infores:mesh | (none) |
| UMLS:C4547971 | Levacetylleucine | biolink:subclass_of | UMLS:C2267094 | L [Preparations] | infores:medrt-umls | (none) |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | HP:0033429 | Neuroinflammation | infores:semmeddb | PMID:33927281 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | MONDO:0017720 | Gm2 gangliosidosis | infores:semmeddb | PMID:36456200 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | MONDO:0043512 | Traumatic encephalopathy | infores:semmeddb | PMID:33927281 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | NCIT:C3137 | Inflammation | infores:semmeddb | PMID:36482027 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | UBERON:0007023 | adult organism | infores:semmeddb | PMID:36456200 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | UMLS:C0008059 | Child | infores:semmeddb | PMID:36456200 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | UMLS:C0030705 | Patients | infores:semmeddb | PMID:36456200 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | UMLS:C0599766 | Recovery of Function | infores:semmeddb | PMID:33927281 |
| UMLS:C4547971 | Levacetylleucine | biolink:treats_or_applied_or_studied_to_treat | UMLS:C0920627 | Orphan Diseases | infores:semmeddb | PMID:33482890 |

Every link of the second node `CHEBI:17786`:

| subject | Name | predicate | object | Name | primary_knowledge_source | publications |
|---|---|---|---|---|---|---|
| CHEBI:146296 | N-acetyl-D-leucine | biolink:close_match | CHEBI:17786 | L-Acetylleucine | infores:chebi | (none) |
| CHEBI:166830 | N-acetyl-leucine | biolink:same_as | CHEBI:17786 | L-Acetylleucine | infores:drugcentral | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:close_match | CHEBI:146296 | N-acetyl-D-leucine | infores:chebi | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:close_match | UMLS:C4547971 | Levacetylleucine | infores:drugbank | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:correlated_with | MONDO:0005575 | Colorectal cancer | infores:hmdb | PMID:7482520, PMID:19006102, PMID:23940645, and 11 more |
| CHEBI:17786 | L-Acetylleucine | biolink:has_part | CHEBI:194223 | N-terminal N-acetyl-L-leucyl residue | infores:chebi | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:located_in | UBERON:0001836 | saliva | infores:hmdb | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:located_in | UBERON:0001988 | feces | infores:hmdb | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:related_to | CHEBI:58270 | N-acetyl-L-leucinate | infores:chebi | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:related_to | MI:2148 | investigational drug | infores:drugbank | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:related_to | MONDO:0005575 | Colorectal cancer | infores:hmdb | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | CHEBI:21545 | N-acetyl-L-amino acid | infores:chebi | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | CHEBI:24431 | chemical entity | infores:efo | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | CHEBI:25018 | L-leucine derivative | infores:go-plus | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | CHEBI:33709 | amino acid | infores:drugbank | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | MESH:D000602 | Amino Acids, Peptides, and Proteins | infores:drugbank | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | PUBCHEM.COMPOUND:9907842 | BranchAmin | infores:drugbank | (none) |
| CHEBI:17786 | L-Acetylleucine | biolink:subclass_of | UMLS:C0002525 | Amino Acids, Essential | infores:drugbank | (none) |
| CHEBI:58270 | N-acetyl-L-leucinate | biolink:related_to | CHEBI:17786 | L-Acetylleucine | infores:chebi | (none) |

<a id="part-6"></a>

## Part 6. The newest paper cited around each NCL node

The newest paper cited on any link around the 13 NCL nodes and the CLN3 gene node is PubMed ID 38895469, on the CLN3 gene node, and the CLN12 node cites no paper at all. The study's pages state one value from this part, the node that holds the newest paper (the CLN3 gene node), and it matches; the other values are computed by the script only.

For each node, the script reads the `publications` field of every link that touches it and takes the highest PubMed ID (entries written `PMID:<number>`). PubMed numbers papers in the order it adds them, so the highest number is the newest paper cited. No ID was looked up on the web.

| Node | ID | Links | Links citing a paper | Highest PMID | Highest PMC number | The link that cites it |
|---|---|---|---|---|---|---|
| CLN1 | MONDO:0009744 | 450 | 15 | 29950674 | 9253004 | NCBIGene:10564 gene_associated_with_condition MONDO:0009744 (diseases) |
| CLN2 | MONDO:0008769 | 524 | 119 | 37922835 | 9283362 | MONDO:0008769 has_phenotype HP:6000571 (omim) |
| CLN3 | MONDO:0008767 | 753 | 328 | 37433263 | 8961688 | NCBIGene:23262 gene_associated_with_condition MONDO:0008767 (diseases) |
| CLN4 | MONDO:0008083 | 431 | 31 | 31919451 | (none) | MONDO:0008083 occurs_in UMLS:C0015576 (semmeddb) |
| CLN5 | MONDO:0009745 | 428 | 17 | 38261932 | (none) | NCBIGene:219771 gene_associated_with_condition MONDO:0009745 (diseases) |
| CLN6 | MONDO:0011144 | 437 | 22 | 34469751 | 7104323 | NCBIGene:400746 gene_associated_with_condition MONDO:0011144 (diseases) |
| CLN7 | MONDO:0012588 | 432 | 26 | 36972931 | 9363479 | MONDO:0012588 occurs_in UMLS:C0030705 (semmeddb) |
| CLN8 | MONDO:0010830 | 416 | 11 | 33694307 | (none) | MONDO:0019165 coexists_with MONDO:0010830 (semmeddb) |
| CLN10 | MONDO:0012414 | 431 | 23 | 34077633 | (none) | NCBIGene:378807 gene_associated_with_condition MONDO:0012414 (diseases) |
| CLN11 | MONDO:0013866 | 384 | 11 | 23338682 | (none) | NCBIGene:2896 gene_associated_with_condition MONDO:0013866 (disgenet) |
| CLN12 | MONDO:0017809 | 105 | 0 | (none) | (none) | (none) |
| CLN13 | MONDO:0014147 | 413 | 22 | 36387050 | (none) | NCBIGene:64398 gene_associated_with_condition MONDO:0014147 (diseases) |
| CLN14 | MONDO:0012721 | 431 | 15 | 33767136 | (none) | NCBIGene:83733 gene_associated_with_condition MONDO:0012721 (diseases) |
| CLN3_gene | NCBIGene:1201 | 2,166 | 1,074 | 38895469 | 9098683 | NCBIGene:1201 gene_associated_with_condition DOID:7420 (diseases) |

The CLN12 node (`MONDO:0017809`) has 105 links and none cites a paper. The field also holds PubMed Central IDs (`PMC:<number>`); the highest per node is shown and is not compared with anything.

<a id="files-read"></a>

## Files read: revisions, sizes and checksums

Every file was downloaded whole from `https://huggingface.co/datasets/everycure/<dataset>/resolve/<revision>/<path>`, and its sha256 compared with the one the Hugging Face file listing gives for that revision. All 60 match, and all 60 equal the values recorded in `expected.json`.

| Dataset | Revision |
|---|---|
| indications-list | `ac939696773dfcf2d3dd9801981bff2ca3fc8fcd` |
| drug-list | `dc75f85084baf6f014bb8242cacf14e2b301715d` |
| disease-list | `c302a048c4018c94c855635a14849ca4a848e95f` |
| matrix-scores | `4a53314d0d354844464abd98409a406c42930691` |
| kg-nodes | `cc167d1c1e67aad2d78518c462cd1a72cad242e2` |
| kg-edges | `77c5d5e331a19cceee24ceda6c4edc467718dae5` |

| Dataset | File | Bytes | sha256 |
|---|---|---|---|
| indications-list | data/train-00000-of-00001.parquet | 105,673 | `0c2747a9b8badfeaf47526b1f40abd4a64f6803da21bfd0b611fd60e2668ade2` |
| drug-list | data/train-00000-of-00001.parquet | 245,953 | `2565c1226371c889c0eaa7dd14481d861e3bd34e093d90535a58de24f5283cc7` |
| disease-list | data/train-00000-of-00001.parquet | 6,201,198 | `55c20e9f411d0d78cd50800e6f38678d8baf3c63b087badf280a52908260a553` |
| matrix-scores | data/scores/train-00000-of-00010.parquet | 362,103,724 | `fb413e4c5ab0442af5781cce11ba587eb69d0bea7ade26e9ad39dcbd5a48c193` |
| matrix-scores | data/scores/train-00001-of-00010.parquet | 371,749,087 | `9a8433666ebe4033776081f937bc1c9d78013094caf043cbb459cb299f279575` |
| matrix-scores | data/scores/train-00002-of-00010.parquet | 376,267,326 | `cfc1bf5f90fa1032f89a79cbda8ae696c0b233463deac519f7f976acf9b62fab` |
| matrix-scores | data/scores/train-00003-of-00010.parquet | 374,828,034 | `fce360482436146244cd012e5f25915b5c648570997e2e20dab8fa81e64c0de8` |
| matrix-scores | data/scores/train-00004-of-00010.parquet | 369,104,540 | `e87b6fb19f007f71f0eb04895dd394b77c4d5af7d957be3230eef73c2ff8edcf` |
| matrix-scores | data/scores/train-00005-of-00010.parquet | 370,901,081 | `215c64546b3a5021c833731a55fd1d6ece2b8864e5a7db92412829e948e00a71` |
| matrix-scores | data/scores/train-00006-of-00010.parquet | 364,989,958 | `3b59889008c2203360d639783da40d194b2d55411afbcdfe75b155dc072655ef` |
| matrix-scores | data/scores/train-00007-of-00010.parquet | 365,158,425 | `f3390fe0d2f0329fd7c6c1d8e15cb4ec7420cf36ba380735d97b5e8e2abdc6ca` |
| matrix-scores | data/scores/train-00008-of-00010.parquet | 360,511,070 | `fadb70af98278575c669b2497abd7a8835048f396c1f91293c403b11fb4d0650` |
| matrix-scores | data/scores/train-00009-of-00010.parquet | 338,842,794 | `1afef8cda39e8c72422e45c4af77cb94ffa83bafebc6cf64d4bbfb9f5e406973` |
| kg-nodes | data/nodes/train-00000-of-00011.parquet | 73,860,393 | `f89ebf56e3dc68d12d43c38f284c85fd3d1e4efab8964cd4f642905bf05cebd2` |
| kg-nodes | data/nodes/train-00001-of-00011.parquet | 72,974,708 | `5ad768b423471c2174778c01b58bfce21fca0166c4446a3319a1e0180c0e56a3` |
| kg-nodes | data/nodes/train-00002-of-00011.parquet | 73,072,411 | `1e6bdb091ce4cb8ac6e7fcb56262ffe702753cddd70544c80629221ebbf885a6` |
| kg-nodes | data/nodes/train-00003-of-00011.parquet | 73,440,882 | `6a5106417785175d2f073eff8d42f608e37ed31891bd826e70938e7e650d04bb` |
| kg-nodes | data/nodes/train-00004-of-00011.parquet | 73,136,872 | `842dafae34fd8daf6fd8ca1a1fc0909e68f1bc4b068a15b1f79c4352c228290e` |
| kg-nodes | data/nodes/train-00005-of-00011.parquet | 72,991,814 | `dd5600a565d77172c4529ff0decd8887bef7b5ce870288591d85d4736cf92726` |
| kg-nodes | data/nodes/train-00006-of-00011.parquet | 73,002,652 | `5c304c1d5c059d7fc08b7c4b4620af45e49c03962164d4e857bd4720b56383dc` |
| kg-nodes | data/nodes/train-00007-of-00011.parquet | 72,848,846 | `3d54fe48dd4bbb7e0b72dd4a9b5f401bfc74645e2e9d48ea06385238ee70c936` |
| kg-nodes | data/nodes/train-00008-of-00011.parquet | 72,900,875 | `83cb969264d1c9688c758eb9626f7efab03afdeae19722c8c63066fcfb8809be` |
| kg-nodes | data/nodes/train-00009-of-00011.parquet | 72,833,770 | `1f4af95c44d68d81c99bb2da3794dffc7118a120e75d51f1b5f5cc97a0f13828` |
| kg-nodes | data/nodes/train-00010-of-00011.parquet | 75,514,786 | `511874856b70ee33b775482b09a4d443f114474103eaf261781e7a12066aec84` |
| kg-edges | data/edges/train-00000-of-00036.parquet | 55,745,802 | `5097070186f3d690642b185119b5d9c75ccea7af0769e05ac6b46c7d2f5f0d54` |
| kg-edges | data/edges/train-00001-of-00036.parquet | 56,838,485 | `04d3e560b791e2600e6171760c90d8868fdf5601678abcda575b049aea48e356` |
| kg-edges | data/edges/train-00002-of-00036.parquet | 54,930,406 | `66bd3de27b10fae9be9cd9d40b8619b9d847464e6e28cce4a2e87664b981932b` |
| kg-edges | data/edges/train-00003-of-00036.parquet | 54,986,740 | `02a3afc10b59531b2124810e9a61b68607eae5b75d3db97547b01e020803dfe7` |
| kg-edges | data/edges/train-00004-of-00036.parquet | 56,344,226 | `d0fe505e1f2e83813238eea731e31191dab888bdc04a4d1dc8553cd53c3db414` |
| kg-edges | data/edges/train-00005-of-00036.parquet | 55,239,926 | `2a74269bb1043cf073bbc7f423aa60684f858b510e67dd562b3cbc35e7b63be9` |
| kg-edges | data/edges/train-00006-of-00036.parquet | 56,871,807 | `0a810febab0fde34943a5a466a6d62b85bbc00b896daf9f9583e86618133bebe` |
| kg-edges | data/edges/train-00007-of-00036.parquet | 54,017,123 | `b53928691b05d29c60c68d61447cc9c7f88c076f7b8ac96865d5e7c0fc75f94b` |
| kg-edges | data/edges/train-00008-of-00036.parquet | 55,509,183 | `17976314e19574e7436686b45f5178bfc16e0cdd96811c35e276b5474a301f4f` |
| kg-edges | data/edges/train-00009-of-00036.parquet | 55,788,969 | `56517557c01c9de649f824f3ca81c16fa3e63adf5d5da295634e45e1e5a8b5b6` |
| kg-edges | data/edges/train-00010-of-00036.parquet | 56,757,386 | `5b12332f47679111da8ba6d6484fe07538aefa4c2bc224bb259d25dcb3d7f333` |
| kg-edges | data/edges/train-00011-of-00036.parquet | 55,075,218 | `bfcb805e40de7f11229334e2cac2e1b05409dbe32f355ecb23b155c149692c9d` |
| kg-edges | data/edges/train-00012-of-00036.parquet | 54,806,925 | `ffa734e734e75df80ce41824466dec7f73f8f7ae16cab172786b98d77d6ed730` |
| kg-edges | data/edges/train-00013-of-00036.parquet | 56,316,524 | `d41ca337a91f832b272640cfcf851859241f091666877d948cadbb59ffa25bed` |
| kg-edges | data/edges/train-00014-of-00036.parquet | 55,151,286 | `fbbe1c878721b3586ee56e15536e5b7c21144442763ac89ff2e48ef37cc93421` |
| kg-edges | data/edges/train-00015-of-00036.parquet | 57,035,692 | `037c30d23b10706f6dbcffcfc5b4696d63137a8cbc7e6e84a123e713aa603a28` |
| kg-edges | data/edges/train-00016-of-00036.parquet | 53,908,642 | `0c2bb1807acee86262c31f77d3b42d270afd173c879bb25f460e3923da8436a2` |
| kg-edges | data/edges/train-00017-of-00036.parquet | 55,612,807 | `1d16249147af255cc3e959dd2012428c462ff1c95686d0d5decde7534c21b430` |
| kg-edges | data/edges/train-00018-of-00036.parquet | 55,807,776 | `a38e5f5b5bf9bf28be4d581552361a88661372fb5d3e3219e1e0ad8dbece5bbd` |
| kg-edges | data/edges/train-00019-of-00036.parquet | 56,779,673 | `941120af1bbb17a1f9df7b0083b60df8d20d056829a25fb964ecb39aac348106` |
| kg-edges | data/edges/train-00020-of-00036.parquet | 54,963,681 | `d27c00a3c603dcf539f7960681a45f3beac08f96f442b42b0a5c2dc8830c84fc` |
| kg-edges | data/edges/train-00021-of-00036.parquet | 54,816,310 | `0f5b60bf891046a4b3e7588de8cb6b8d7fc52768f70dc02c12988edbd8c5dcb6` |
| kg-edges | data/edges/train-00022-of-00036.parquet | 56,297,704 | `141cf9396a358b32941a7abce72fd9a29f8502e4412ad6389b4bcd6324a2e519` |
| kg-edges | data/edges/train-00023-of-00036.parquet | 55,216,507 | `8f068b8c353b4943e92c5711c7734baaa7f6bd769cfba206494ee881bdb774f3` |
| kg-edges | data/edges/train-00024-of-00036.parquet | 56,768,269 | `9ed99541b42499d5ce43bce8a83e2cbf91e670181dabbe36244db999d33c53fb` |
| kg-edges | data/edges/train-00025-of-00036.parquet | 54,002,202 | `0c25926f719791f196c4e18c0fb71c5e53ec23234803eb82c936eaf30d6de1c5` |
| kg-edges | data/edges/train-00026-of-00036.parquet | 55,479,677 | `ba2e9fc1b6c2c9e911b861a310123446f20ea1403f7813fc9eb0cf12ee9d7016` |
| kg-edges | data/edges/train-00027-of-00036.parquet | 55,803,931 | `4eaff97537420346c10803bc7ae061de03b21a99e7764070511b04fa47b90f48` |
| kg-edges | data/edges/train-00028-of-00036.parquet | 56,830,626 | `43d28b52b8f1b0136d56bfb85e871ec61d71414caa196a35d8f914ce6567d6c8` |
| kg-edges | data/edges/train-00029-of-00036.parquet | 54,944,883 | `4258f2f7ee58a1482b76d9c929a8ca38c267e10b4250e6e9b5ce6f9995ab42f0` |
| kg-edges | data/edges/train-00030-of-00036.parquet | 54,800,310 | `ba99b193fdecd17337c450b5621deef386ef3fa8a9afb1acd38e052ae08e8b92` |
| kg-edges | data/edges/train-00031-of-00036.parquet | 56,218,917 | `71b93cd5c047aae2a951d1e9566a093fae828531d5f30366f14c831701d18b84` |
| kg-edges | data/edges/train-00032-of-00036.parquet | 55,272,308 | `4d84ed42411286f4d1985b60a6a6064fd5452d2bff9f3117c235ff5bab5baeb9` |
| kg-edges | data/edges/train-00033-of-00036.parquet | 56,813,331 | `b60972184e614cc663f27e10212f6a9a7311776d866930e29e21cde68fcba970` |
| kg-edges | data/edges/train-00034-of-00036.parquet | 53,915,059 | `b61145c58db2b2d2f2ab835546ffcfa6b900e68e095e9bc750d88f710191425f` |
| kg-edges | data/edges/train-00035-of-00036.parquet | 55,576,369 | `ffbffe2947d95a4af40a88cd82f0f6105db07ba1a1fe3144f4d054c10794b18f` |

Total: 6,468,831,552 bytes in 60 files.

The revisions of matrix-scores, kg-nodes and kg-edges are the release of 9 Nov 2026 ("Every Cure KG v0.15.0 + ARPA 5.5 proteomics edges"). For kg-nodes and kg-edges the pinned revisions are the commits that published the data; commits on Hugging Face of 3 Dec 2026 changed the README and license files only.
