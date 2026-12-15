# MATRIX and the Batten diseases: an independent assessment of Every Cure's drug-repurposing model for the 13 neuronal ceroid lipofuscinoses

**Every Cure's drug-repurposing model gives the 13 Batten diseases nearly the same symptom-led drug list, has no training example for any of them, and ranks their one approved treatment in the bottom quarter.** This repository checks Every Cure's open data for these diseases and offers the evidence built for the check as a contribution.

[Every Cure](https://everycure.org) is a US nonprofit that looks for new uses of medicines that already exist. Its AI model, MATRIX, scores every drug on its list against every disease, and Every Cure publishes the scores. For each disease, the scores give about 1,750 drugs, most of them approved, a **rank**. Rank 1 is the model's best guess at a treatment.

The Batten diseases (the neuronal ceroid lipofuscinoses, or NCLs) are 13 inherited brain diseases, each caused by a different broken gene. They are lysosomal diseases: material builds up in the lysosome, the cell's recycling center, and damages nerve cells. Most start in childhood, and only one of the 13 has an approved treatment. The study asks how much the model and its data know about these diseases, and what families and researchers could add.

## Overview

| | |
|---|---|
| **Author** | Oral Cansizlar |
| **Data studied** | Every Cure's public files on Hugging Face: MATRIX scores (release of 9 Nov 2026), knowledge graph v0.15.0, drug list (13 Oct 2026 release) and indications list (30 Jun 2026 release). All four were still the current versions on 13 Dec 2026 |
| **Status** | Version 0.1, 13 Dec 2026. Not reviewed by a disease expert or by anyone at Every Cure |
| **Use** | Research only. Nothing here is medical advice |

## Summary of findings

Each finding below links to its entry in the findings register, [`FINDINGS.md`](FINDINGS.md), which gives its evidence and its status.

### Findings checkable from Every Cure's files alone

One script, [`reproduce/check_everycure_files.py`](reproduce/check_everycure_files.py), downloads Every Cure's files at fixed versions and recomputes every number in this group. Its results are in [`reproduce/RESULTS.md`](reproduce/RESULTS.md).

**Training data: none of the 13 Batten diseases has a training example ([EC-02](FINDINGS.md#ec-02)).** The model was never shown a confirmed treatment, or a confirmed non-treatment, for any of the 13 Batten diseases. Every Batten ranking is therefore the model's own inference, with nothing from these diseases to check it against. A model like this learns from training examples: drug-disease pairs it is told are real treatments or real non-treatments. All 39.5 million rows of the scores file hold 63,454 training examples, and none is for any of the 13 Batten diseases. (One subtype term, the CLN8 northern epilepsy variant, has five. For comparison, type 2 diabetes has 110, the generic epilepsy term 303 and Gaucher disease type 1 has 4.)

**Approved CLN2 treatment: the model ranks cerliponase alfa in the bottom quarter, at 1,335 of 1,748 ([EC-03](FINDINGS.md#ec-03)).** The model places the only approved treatment for any Batten disease in the bottom quarter of its list, and the lack of a training example does not explain it. Cerliponase alfa is approved for CLN2 disease, and Every Cure's own records say so. They include its indications list (a hand-curated table of approved and off-label drug uses) and its knowledge graph (a network of links between drugs, genes and diseases). Yet the pair is not a training example. Most approved treatments in that position still rank high. Of 1,132 approved pairs that are not training examples, half are in the model's top 230, and only 44 (4%) rank as low as cerliponase alfa. Approved treatments for lysosomal diseases rank lower as a group (the 19 such pairs have a middle rank of 811; [EC-12](FINDINGS.md#ec-12)).

![Histogram of 1,132 approved pairs across all diseases, half in the top 230, above 19 lysosomal treatments with middle rank 811; cerliponase alfa at 1,335.](figures/approved-not-taught-ranks.png)

**Ranks of approved treatments the model was not trained on, across all diseases: cerliponase alfa ranks lower than 96% of them.** The bars show all 1,132 drug-disease pairs, for every disease Every Cure scores, that it lists as approved and that are not training examples; half rank in the top 230 of their disease's list. The dots show the 19 of them that treat a lysosomal disease, with a middle rank of 811. Cerliponase alfa for CLN2 ranks 1,335, and levacetylleucine for Niemann-Pick disease type C ranks 915.

**Similarity of rankings: the model ranks drugs by symptoms, not by cause ([EC-01](FINDINGS.md#ec-01)).** Its drug lists for the 13 Batten diseases are as close to that of Dravet syndrome, a genetic epilepsy with an unrelated cause, as to each other. The rank correlation, where 1 means the same order and 0 unrelated, is 0.78 against 0.79. They are far from that of Gaucher disease type 1, a lysosomal disease of the body (0.22), farther even than from asthma's (0.37). Shared lysosomal biology does not make rankings alike; shared seizures and brain decline do, and the top of every Batten list is seizure, psychiatric and movement medicines. Nor does the model separate the diseases where the answer is known: it ranks cerliponase alfa, approved only for CLN2, higher for CLN3 (812) than for CLN2 (1,335).

![Bar chart of rank correlations with the Batten rankings, from 0.79 for other Batten diseases and 0.78 for Dravet syndrome down to 0.16 for epilepsy.](figures/ranking-similarity.png)

**Similarity of the 13 Batten rankings to other diseases' rankings: they resemble Dravet syndrome's as much as each other's.** Each bar is the median rank correlation over the 13 Batten diseases. The Batten rankings correlate 0.79 with each other and 0.78 with Dravet syndrome's. They correlate far less with lysosomal diseases of the body, such as Gaucher disease type 1 (0.22), and with the generic epilepsy term (0.16).

**Data records: apparent errors in the graph, the drug list and the indications list ([EC-13](FINDINGS.md#ec-13)).** Some of Every Cure's records look wrong, and each can be checked in its own files. Links taken from another graph say cerliponase alfa treats CLN3 disease and nine other gene-defined Batten diseases it is not approved for. An antibiotic for tuberculosis is a training example of a treatment for Gaucher disease. Agalsidase beta, a Fabry disease treatment approved in the US, has no drug-list entry of its own. It appears only as another name for agalsidase alfa, whose entry is marked not approved in the US. Three medicines for Fabry and Niemann-Pick disease sit on the indications list beside a disease they do not treat. Nine pairs on the indications list are training examples of a non-treatment, so the two records disagree. Each record, with its identifiers and what we propose instead, is in [`PROPOSED-CHANGES.md`](PROPOSED-CHANGES.md).

### Findings that use the study's gene lists and tried-drug tables

These findings use the gene lists and tables of tried drugs that we built from the published literature ([`data/`](data/README.md)).

**Drugs aimed at the pathways around each Batten gene: they rank no higher than chance ([EC-04](FINDINGS.md#ec-04), [EC-05](FINDINGS.md#ec-05)).** Apart from cerliponase alfa, which replaces the missing CLN2 enzyme ([EC-03](FINDINGS.md#ec-03)), no approved drug acts on a Batten gene itself. The test therefore uses the other genes on each disease's list, the pathways around the broken gene, and the approved drugs made for other diseases that act on them. For CLN3 these are 25 drugs on 8 genes: mTOR inhibitors (the signaling that controls how lysosomes are built), TNF and interleukin blockers (inflammation) and c-Abl inhibitors (cell-death signaling). They land where random drugs would, at a middle rank of 927 of 1,748 (random drugs: about 874). Drugs that share a target are scattered across the whole list. The three mTOR inhibitors rank 99 (everolimus), 477 (sirolimus) and 1,203 (temsirolimus). The TNF blockers run from 321 (etanercept) to 1,395 (golimumab). The same holds in 10 of the 11 diseases that can be tested. The exception, CLN1, comes from dopamine-receptor drugs that rank high for every Batten disease. Because these drugs share few targets, the test detects only a large effect.

**Drugs tried in CLN3: they rank high, but no higher for CLN3 than for unrelated diseases ([EC-07](FINDINGS.md#ec-07)).** The 40 drugs already tried in CLN3 that the model scores rank well above random drugs for CLN3 (middle rank 347.5 of 1,748, against about 874). But the model ranks the same 40 drugs just as high for almost every disease. Across the 44 diseases with published rankings, their middle rank runs from 223 to 581.5, always far above random drugs. CLN3 comes 17th: the drugs rank higher for Alzheimer disease (223), Fabry disease (254) and multiple sclerosis (289), and about as high for type 2 diabetes (342.5) and hypertension (352). The model ranks these drugs high because they are well-studied, widely used medicines, not because they were tried in CLN3. Drugs with evidence in people fare no better: the nine such drug-disease pairs across the 13 Batten diseases rank anywhere from 53 to 1,335 ([EC-15](FINDINGS.md#ec-15)).

**Knowledge-graph coverage: most of the Batten facts checked are absent, and recent ones most often ([EC-16](FINDINGS.md#ec-16)).** Every Cure's knowledge graph, the published network of links that comes with the model, lacks most of what we checked about these diseases, and recent research most of all. (It holds 53 of 238 facts, 22%; of the 71 from papers published in 2022 or later, it holds 8.)

![Stacked bars of facts held by the graph: 15 of 35 up to 2009, 14 of 65 in 2010-2017, 15 of 55 in 2018-2021, 8 of 71 since 2022.](figures/graph-coverage-by-year.png)

**Batten disease facts held by Every Cure's knowledge graph, by year of the source paper: the graph holds fewest of the newest.** Each bar splits the facts from one period into those the graph holds and those it lacks; a fact counts as held if any link joins its two things. The graph holds 43% of the facts from papers up to 2009 and 11% of those from 2022 or later. Not shown: 12 facts with no dated source and 2 that cannot be checked.

The register holds 17 findings in all. Among those not summarized here, for most genes on our lists no drug on the model's list has a recorded direct action ([EC-10](FINDINGS.md#ec-10)). The full account of the study is in [`REPORT.md`](REPORT.md).

## Scope and limitations

- The study examines how the model ranks drugs, not whether any drug works. A rank is a fact about the model, never evidence that a drug helps or fails.
- It covers one release of each Every Cure dataset.
- The findings that use the gene lists and tried-drug tables stand only as far as those lists and tables do. Most of the graph facts in [EC-16](FINDINGS.md#ec-16) also come from the gene lists (223 of 240).
- The gene-list tests detect only large effects. On diseases where the right answer is known, the test reads the model well for body diseases but only partly for brain diseases ([EC-09](FINDINGS.md#ec-09)). So "no better than chance" is weaker evidence for the Batten diseases than for a body disease.
- Every Cure publishes ranks, not reasons. Every explanation of a rank here is an interpretation.
- Four claims that the study tested are not supported by its data. They are recorded as negative results in [`FINDINGS.md`](FINDINGS.md#ec-w1).

The report's limitations section gives each limit with its consequence ([`REPORT.md`](REPORT.md)).

## Contributions: curated datasets and proposed corrections

The datasets are in [`data/`](data/README.md). Each has a datasheet that says how it was made and what its limits are.

**Table 1. Datasets built for the study.**

| Dataset | What it holds | Size |
|---|---|---|
| [Tried-drug tables](data/tried-drugs/README.md) | Approved drugs already tested in each Batten disease's cells, animals or patients, one row per study, with the result and a link to the source. Studies that found no effect are included | 199 rows for 10 diseases; the tables for the other 3 are empty because no such study was found |
| [Gene lists](data/gene-lists/README.md) | The genes involved in what goes wrong in each disease, each with its source and an evidence label | 14 lists, 418 rows |
| [CLN3 link set](data/cln3-links/README.md) | Sourced facts about CLN3 in the format of Every Cure's knowledge graph, each with a quote from its source (5 are context links on related lysosomal enzymes). Drug links say "tested in", never "treats" | 108 links, 87 of them between things the graph does not connect |
| [Graph gaps](data/graph-gaps/README.md) | Which of 240 dated facts about the 13 diseases the graph holds | 240 rows |

The records in Every Cure's data that look wrong, and the additions proposed, are in [`PROPOSED-CHANGES.md`](PROPOSED-CHANGES.md), with the [plan for submitting them](PROPOSED-CHANGES.md#submission-plan).

## Open questions for Every Cure

The report sets out five questions for Every Cure, with the facts and sources behind each ([questions for Every Cure](REPORT.md#questions-for-every-cure)). The topics are the use of tested but unapproved evidence, the low ranks of approved lysosomal treatments, and the criteria for off-label rows. The other two are the license of the scores file and the effect of added evidence on the Batten rankings.

## Repository contents

**Table 2. Files and folders in this repository.**

| Path | What is there |
|---|---|
| [`REPORT.md`](REPORT.md) | The study in one document: introduction, methods, results, discussion, limitations, conclusions, recommendations, and data and code availability |
| [`FINDINGS.md`](FINDINGS.md) | The register of 17 findings and 4 negative results, each with its evidence and status |
| [`PROPOSED-CHANGES.md`](PROPOSED-CHANGES.md) | Records in Every Cure's data that look wrong, and additions we propose, each with its identifiers and how to check it |
| [`proposed-changes/`](proposed-changes/) | The tables behind the longer proposals, in CSV form |
| [`reproduce/`](reproduce/README.md) | One script that recomputes the checkable findings from Every Cure's files alone, with its results |
| [`data/`](data/README.md) | The four datasets built for the study, each with a datasheet |
| [`datasets/`](datasets/README.md) | Every Cure's rank tables for the diseases studied, and how to fetch the other third-party data |
| [`analysis/`](analysis/README.md) | The code, inputs and outputs of each analysis |
| [`figures/`](figures/) | The figures on this page and the script that draws them |
| [`tools/`](tools/) | Scripts that fetch Every Cure's scores and the other third-party data |
| [`LICENSE`](LICENSE), [`LICENSE-DATA.md`](LICENSE-DATA.md) | The licenses for code, and for text and data |
| [`CITATION.cff`](CITATION.cff) | How to cite this repository |
| [`PROVENANCE.csv`](PROVENANCE.csv) | One row per file, with the columns `file`, `status`, `sha256_16` and `note`: every other file in the package with the first 16 characters of its sha256 checksum, and each file held back with the reason |

## Methodology

The report's Methods section gives the full account ([`REPORT.md`](REPORT.md)).

- **Data.** Every Cure's files were read at fixed versions: MATRIX scores (release of 9 Nov 2026), knowledge graph v0.15.0, drug list (13 Oct 2026 release) and indications list (30 Jun 2026 release). The exact revisions are in [`reproduce/RESULTS.md`](reproduce/RESULTS.md).
- **Two kinds of finding.** EC-01, EC-02, EC-03 and EC-13 use Every Cure's files alone. One script recomputes them from the full files, and all 167 values the study states from those files match. EC-04, EC-05, EC-07, EC-15 and EC-16 also use the study's own gene lists and drug tables.
- **Gene lists.** There are 14 lists: one for each Batten disease and one for general lysosome repair. Each names the genes involved in what goes wrong, with a source link and an evidence label for every gene. The lists were written from the literature without access to the model's ranks, and each was fixed before any rank was joined to it.
- **Tried-drug tables.** One row per drug per study in cells, animals or patients, with the result, including studies that found no effect. Every row was checked against the full text of its source where one could be obtained.
- **Drug targets.** Drugs were matched to genes through the targets recorded in ChEMBL 37, a curated public database of how drugs act.
- **Tests.** A group of drugs is compared with 20,000 random groups of the same size from the same ranking. The same tests run on 17 other lysosomal diseases and 9 control diseases without a lysosomal cause. They also run on diseases where the answer is known, to see how well the test can read the model. The report says which tests were fixed before the results were seen.
- **Review.** An outside review of the analysis recomputed a sample of its numbers.
- **Use of AI.** This work was done with AI tools under the author's direction. Claude Code (Anthropic), running Claude Fable 5.2, Opus 5.5 and Sonnet 5.5, wrote the scripts, drafted the gene lists and tried-drug tables from the literature, read the papers, ran the statistics and drafted the text. Gemini 4 Neon (Google) reviewed the analysis. The author directed the work, reviewed the findings and takes full responsibility for the content. Which tool did what is in the report's section 2.8.
- **Reproducibility.** The scripts in [`analysis/`](analysis/README.md), run from this repository's layout, rebuild their stored outputs identically (57 files compared). Every random test is seeded.

To comment, correct or ask, please open an issue on this repository.

## License

Code: MIT ([`LICENSE`](LICENSE)). Our text and data: CC BY 4.0. Every Cure's rank tables and other third-party data keep their own terms ([`LICENSE-DATA.md`](LICENSE-DATA.md)).
