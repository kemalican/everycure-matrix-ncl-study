# MATRIX and the Batten diseases: an independent assessment of Every Cure's model

**An analysis of the open data behind Every Cure's drug-repurposing model for the 13 Batten diseases (the neuronal ceroid lipofuscinoses), and the evidence we can contribute.**

| | |
|---|---|
| **Author** | Oral Cansizlar |
| **Version** | 0.1, 13 Dec 2026 |
| **Data studied** | Every Cure's published files: the scores of its MATRIX model (release of 9 Nov 2026, built on version 0.15.0 of its knowledge graph), the graph, the drug list (13 Oct 2026) and the indications list (30 Jun 2026). All were current on 13 Dec 2026 |
| **Status** | Independent work, not reviewed by a disease expert or by Every Cure. Research use only; nothing here is medical advice |

## Summary

**Plain-language summary.** Every Cure is a US nonprofit that looks for new uses of approved medicines. Its AI model, MATRIX, scores about 1,750 drugs, most of them approved, against each disease it covers and publishes the scores, so each disease gets a ranked list. Rank 1 is the model's best guess at a treatment. The Batten diseases are 13 inherited brain diseases, each caused by a different gene, and only one has an approved treatment.

We checked what the model and its data hold about these diseases. The model gives all 13 almost the same list, led by symptom medicines. None has a training example, a drug and disease pair that the model was told is a real treatment or a real non-treatment. The one approved Batten treatment ranks in the bottom quarter of its list. Drugs that act on the genes involved in these diseases rank no better than random drugs. The model's knowledge graph, a network of facts, holds about one in five of the Batten facts we checked. Some records in Every Cure's data look like mistakes, and we list them for Every Cure.

**Main findings.** The study has eight main findings. Each links to its entry in [FINDINGS.md](FINDINGS.md).

1. **Similarity of rankings: the model ranks drugs for the Batten diseases by symptoms, not by cause ([EC-01](FINDINGS.md#ec-01)).** The 13 rankings agree with each other at 0.71 to 0.85, on a scale where 1.0 means identical order. They agree just as closely with the ranking for Dravet syndrome, an epilepsy with an unrelated cause (0.78). Gaucher disease type 1, lysosomal but without brain symptoms, agrees at only 0.22. The model also ranks cerliponase alfa, approved only for CLN2, higher for CLN3 (812) than for CLN2 (1,335).

2. **Training data: none of the 13 gene-defined Batten diseases has a training example ([EC-02](FINDINGS.md#ec-02)).** A training example is a drug-disease pair that the model was told is a real treatment or a real non-treatment. Every Cure's scores file, its published table of the model's scores, flags each one. Type 2 diabetes has 110 flagged pairs. Each of the 13 Batten diseases has none.

3. **Approved CLN2 treatment: cerliponase alfa ranks in the bottom quarter ([EC-03](FINDINGS.md#ec-03), [EC-12](FINDINGS.md#ec-12)).** It ranks 1,335 of 1,748 for CLN2 disease. Every Cure's hand-curated indications list records it as approved for CLN2, yet the pair is not a training example. Such approved pairs are common (1,132) and mostly rank high: half are in the model's top 230, and only 44 (4%) rank as low as 1,335. Levacetylleucine, approved for Niemann-Pick disease type C, ranks 915 of 1,744, lower than 86% of those pairs.

4. **Drugs aimed at the pathways around each Batten gene: no preference ([EC-04](FINDINGS.md#ec-04), [EC-05](FINDINGS.md#ec-05), [EC-06](FINDINGS.md#ec-06), [EC-09](FINDINGS.md#ec-09)).** A gene list names the genes involved in a disease, and AI tools drafted ours. No approved drug acts on a Batten gene itself, apart from cerliponase alfa for CLN2. The test therefore uses drugs that act on the pathways around it, such as mTOR inhibitors and TNF blockers for CLN3. For 10 of the 11 diseases that could be tested, these drugs rank where random drugs would. CLN1 is the exception, and its signal comes from two dopamine receptors that lift drugs for every Batten disease. The test reads the model for body diseases but only partly for brain diseases.

5. **Tried drugs: CLN3's tried drugs rank high, but no higher for CLN3 than for unrelated diseases ([EC-07](FINDINGS.md#ec-07), [EC-14](FINDINGS.md#ec-14), [EC-15](FINDINGS.md#ec-15)).** The 40 drugs already tried in CLN3 that the model scores have a middle rank of 347.5 of 1,748, where random drugs sit near 874. The model ranks the same drugs just as high for almost every disease: CLN3 comes 17th of 44, behind Alzheimer disease (223) and Fabry disease (254). The result does not show that the model knows CLN3.

6. **Knowledge graph: about one in five of the Batten facts checked ([EC-16](FINDINGS.md#ec-16), [EC-17](FINDINGS.md#ec-17)).** The graph holds 53 of the 238 facts we checked (22%), each tied to the paper behind it. It misses recent research most: it lacks 89% of the facts from papers published since 2022. We compiled 108 sourced CLN3 links, and 87 join things the graph does not connect.

7. **Drug coverage: most genes on our lists have no approved drug with a recorded direct action ([EC-10](FINDINGS.md#ec-10)).** This holds for 26 of the 49 genes on our CLN3 list and 139 of the 186 on the other twelve lists. It is a limit of matching drugs to genes, not a sign that no drug could help.

8. **Data records: some of Every Cure's records look like mistakes ([EC-13](FINDINGS.md#ec-13)).** Links say cerliponase alfa treats CLN3 and other Batten diseases it is not approved for. A tuberculosis antibiotic is a training example of a treatment for Gaucher disease. Three medicines sit on the indications list beside a disease they do not treat. Each record is listed with its identifiers in [PROPOSED-CHANGES.md](PROPOSED-CHANGES.md).

**Strength of evidence.** [EC-01](FINDINGS.md#ec-01), [EC-02](FINDINGS.md#ec-02), [EC-03](FINDINGS.md#ec-03), [EC-12](FINDINGS.md#ec-12) and [EC-13](FINDINGS.md#ec-13) can be checked from Every Cure's own files with one script ([reproduce/](reproduce/README.md)). The findings on drugs acting on Batten biology, tried drugs, drug coverage and the graph ([EC-04](FINDINGS.md#ec-04) to [EC-07](FINDINGS.md#ec-07), [EC-09](FINDINGS.md#ec-09), [EC-10](FINDINGS.md#ec-10), [EC-14](FINDINGS.md#ec-14) to [EC-17](FINDINGS.md#ec-17)) depend on the gene lists and tried-drug tables we built. Everything rests on one data release. Four tests are negative results ([Appendix A](#appendix-a-claims-tested-and-not-supported)).

## 1. Introduction

### 1.1 Every Cure and its published data

Every Cure is a US nonprofit that looks for new uses for approved medicines. It describes itself as "a nonprofit biotech organization dedicated to saving and improving lives by repurposing drugs" ([Every Cure, 26 Feb 2026](https://everycure.org/phase2/)). Its [November 2026 newsletter](https://everycure.org/november-2026/) counts 19 active programs. We found none for Batten disease, CLN3 or any other neuronal ceroid lipofuscinosis (NCL) on its site or its [portfolio](https://everycure.org/portfolio/) page.

Every Cure publishes the model's output and inputs on the data-sharing site Hugging Face and its code on [GitHub](https://github.com/everycure-org/matrix). Section 2.1 lists the datasets we used. The scores file's page says the scores are for "Research use only" and "do not constitute medical advice".

### 1.2 Training examples and how to identify them

A model like MATRIX learns from **training examples**: drug-disease pairs it is told are real treatments or real non-treatments. Every Cure's documentation ([ground-truth page](https://github.com/everycure-org/matrix/blob/main/docs/src/pipeline/data/ground_truth_lists.md)) names two sets of them.

- **A published set.** It is KGML-xDTD ([Ma 2023](https://academic.oup.com/gigascience/article/doi/10.1093/gigascience/giad057/7246583)), pooled from four sources. One source, SemMedDB, holds statements such as "drug X treats disease Y" that software extracts from paper abstracts. More than a third of its treatment pairs are text-mined: the set has 21,437 treatment and 33,189 non-treatment pairs, and 8,255 of the treatment pairs come from that text-mined source alone.
- **Every Cure's own set.** It is "directly extracted from regulatory authorities", meaning approved indications.

So the model is taught mostly from approved or established uses. We infer two things. A disease with no approved drug likely has no training example, and laboratory evidence is more likely to reach the model through the knowledge graph than through training examples. This is our reading of the documentation and the 2023 paper. It is not confirmed with Every Cure, and its current set may differ from the paper's.

The scores file marks training examples. Its 25 columns include `is_known_positive` and `is_known_negative`: a flagged row is a training example and carries no rank. Other columns flag clinical-trial outcomes, off-label use and presence on the indications list.

### 1.3 The Batten diseases

The neuronal ceroid lipofuscinoses (NCLs), together called Batten disease, are inherited diseases of the lysosome. The lysosome is the cell's recycling center, and in these diseases material builds up there and damages nerve cells. Thirteen forms have a known gene (CLN1 to CLN14, with no CLN9). Most begin in childhood, CLN4 and CLN13 in adulthood.

An expert consensus ([Mink 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13088526/)) describes when CLN3 disease, the juvenile form, begins. It says: "In over 80% of cases, symptoms caused by CLN3 disease usually arise between four and eight years of age, initially presenting as visual impairment".

Only one NCL has an approved treatment aimed at the disease itself. It is cerliponase alfa, a manufactured copy of the missing enzyme, for CLN2 disease (trial: [Schulz 2018](https://pubmed.ncbi.nlm.nih.gov/29688815/)). A model that proposes new uses for existing drugs therefore has few known treatments to learn from here.

### 1.4 Gap and study questions

Every Cure publishes its model's ranks but not its reasons. How the model treats a group of rare diseases with one approved treatment can therefore be tested only from outside, by comparing its ranks with independent evidence.

The CLN3 ranking shows why the test matters. Of its top 30 drugs, about 20 treat seizures, psychiatric or behavior symptoms, movement problems, memory or sleep, and four are corticosteroids ([rank table](datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_CLN3_MONDO-0008767.csv)). A list led by symptom medicine raises the question of whether the ranking reflects what goes wrong in the disease or only its symptoms.

We asked five questions:

1. Does the ranking reflect each disease's biology?
2. Does it reflect existing evidence, negative results included?
3. Does it tell the 13 NCLs apart from each other and from epilepsy?
4. What does the knowledge graph hold about the NCLs, and how current is it?
5. Is Every Cure's data consistent with itself?

## 2. Methods

In this report, "the NCLs" and "the Batten diseases" are the same 13 diseases. A **rank** is a drug's position among the drugs the model scores for a disease, and 1 is its best guess. The study has three parts: the CLN3 check, the other-NCLs check and the lysosomal-mechanisms check (section 2.2). It adds a knowledge-graph audit and some follow-up analyses. We used public data and published literature only.

### 2.1 Data studied

**Table 1. The Every Cure datasets used in the study.**

| Dataset | What it holds | Version | License |
|---|---|---|---|
| **Scores file** ([matrix-scores](https://huggingface.co/datasets/everycure/matrix-scores)) | The model's score for about 39.5 million drug-disease pairs. Each disease ranks the drugs it scores: 1,748 for each NCL, 1,557 of them flagged approved in the USA | 9 Nov 2026 | None stated as of 13 Dec 2026 |
| **Knowledge graph** ([kg-edges](https://huggingface.co/datasets/everycure/kg-edges), [kg-nodes](https://huggingface.co/datasets/everycure/kg-nodes)) | The network of facts the model learns from, drawn from [about 100 sources](https://github.com/everycure-org/matrix/blob/main/docs/src/releases/primary_knowledge_sources.md): things ("nodes") joined by links ("edges") | 9 Nov 2026 (v0.15.0); the dataset page records a revision dated 3 Dec 2026 that touched only the README and license file | CC BY 4.0; each source keeps its own ([license file](https://huggingface.co/datasets/everycure/kg-edges/blob/main/LICENSE.md)) |
| **Drug list** ([drug-list](https://huggingface.co/datasets/everycure/drug-list)) | 1,935 drugs | 13 Oct 2026 | CC BY 4.0 |
| **Indications list** ([indications-list](https://huggingface.co/datasets/everycure/indications-list)) | About 2,780 hand-curated drug-disease pairs, each approved ("on-label") or an established unapproved use ("off-label") | 30 Jun 2026 | CC BY 4.0 |

A disease with training examples ranks fewer drugs, because those rows carry no rank (1,561 for epilepsy). The graph's 36 link files and 11 node files have the same checksums on 13 Dec 2026 as in the release of 9 Nov 2026. Every graph number here therefore describes the current graph. The reproduction script also reads Every Cure's disease list. Every file is read at a fixed revision, and the revisions and checksums are in [reproduce/RESULTS.md](reproduce/RESULTS.md).

Four more data sources supplied parts of the analysis:

- **ChEMBL 37** (CC BY-SA 3.0), a public database in which curators record how each drug works, gave the drug targets (section 2.5).
- **The MONDO disease ontology** (release of 3 Nov 2026) gave the 185 disease terms under "lysosomal storage disease".
- **Open Targets** (release 26.09, CC0) and **KEGG** pathway files gave the comparison gene sets of the brain-matched controls (section 2.6).
- **PubMed** gave the numbers and dates of papers.

### 2.2 Datasets built for the study

We built four datasets from the published literature, with AI tools (section 2.8), and compared the model's ranks with them. Each is in [data/](data/README.md) with a datasheet. The **CLN3 check** tests the CLN3 gene list and tried-drug table. The **other-NCLs check** repeats the test for the 12 other NCLs. The **lysosomal-mechanisms check** uses one shared list of general lysosome-repair genes, with comparison diseases. The **knowledge-graph audit** uses the link set and the graph-gap facts.

**Table 2. The datasets built for the study.**

| Dataset | What it holds | Size |
|---|---|---|
| [Gene lists](data/gene-lists/README.md) | The genes involved in what goes wrong in each disease, each with a source link and an evidence label | 14 lists, 418 rows, 251 distinct genes |
| [Tried-drug tables](data/tried-drugs/README.md) | Approved drugs already tested in each NCL's cells, animals or patients, one row per study | 199 rows for 10 diseases; 3 diseases have none |
| [CLN3 link set](data/cln3-links/README.md) | Sourced facts about CLN3 in the format of Every Cure's graph, each with a word-for-word quote | 108 links joining 92 nodes |
| [Graph-gap facts](data/graph-gaps/README.md) | Dated facts about the NCLs, each marked held or lacking in the graph | 240 facts |

**Gene lists.** A gene list names the genes involved in what goes wrong in a disease, sorted into groups by what they do. There is one list for each NCL and one shared list for general lysosome repair, in nine mechanism groups. Each row has a source link and an evidence label: evidence in the disease itself, evidence in another NCL or lysosomal disease, or hypothesis. Each row also carries a tag for how the link was shown (the gene's own protein, a substrate, an interaction, a perturbation, a drug or an inference). The shared list adds the direction in which a drug would have to act on the protein to help (59 inhibit, 22 activate, 4 either).

The CLN3 list has 49 genes in six groups: 25 with CLN3 evidence, 8 borrowed from other diseases and 16 hypotheses. The other 12 NCL lists hold 186 distinct genes. The shared list has 84 genes in 85 rows (ABL1 sits in two groups): 28 rows with NCL evidence, 54 with evidence from another lysosomal disease and 3 hypotheses. No gene was listed only because an approved drug acts on it. A gene listed because a drug acting on it was tried in the disease is **drug-informed**: 16 of the 49 CLN3 rows, and 33 rows of the shared list.

**Tried-drug tables.** A tried-drug table lists approved drugs (US or EU, any use, now or in the past) that were tested for an effect on the disease itself, in that disease's cells, animals or patients. One row is one drug in one study. Treatment of symptoms, such as seizure medicines given for seizures, is left out. Studies that found no effect stay in, and we call them negative samples. Agents searched PubMed and ClinicalTrials.gov, one search per disease.

The 13 tables hold 199 rows: 121 improved, 36 mixed, 39 no effect and 3 worse. "Improved" means that what the study measured moved in the healthy direction, not that the drug slows the disease in people. Most rows come from cell and animal studies (99 cell, 68 animal and 32 patient rows). The CLN3 table has 67 rows for 47 drugs or combinations. CLN10, CLN13 and CLN14 have no rows, because the search found no such study.

**CLN3 link set.** The link set writes 108 findings about CLN3 as links in the graph's own format, with its identifiers and relation names. Each link has the CLN3 gene or disease at one end, except five context links on the enzymes that make and break down the lipid BMP. Each rests on a paper's own data, not on a review, except that clinical features may cite an expert consensus. A script had to find each quote word for word in its source or the build failed. Of the 108 links, 63 are drugs tested in CLN3 (46 drugs). Drug links use only relations that say a drug was tested, never that it treats the disease, and each carries the direction of the result. The links come from 47 sources: 46 papers and one trial-registry record. Quotes were taken from full texts where they were available, and six links rest on an abstract. It is not recorded whether the agent that wrote the set had seen a rank, and no link uses one.

**Graph-gap facts.** To say what the graph lacks, we needed a list of what it should hold. We assembled the 240 dated facts from the NCL literature. They are 13 disease-gene facts (one per NCL: this disease is caused by this gene), 223 pathway-gene facts and 4 key findings about the CLN3 gene and two related genes. A pathway-gene fact is a gene on one of our lists, tied to its disease by evidence from that disease. Hypothesis rows are left out. Each fact rests on a paper of known year, except for 12 whose year is unknown. A script asked of each fact whether any link in the graph joins its two things, in either direction and with any relation type. No AI model takes part in that count.

### 2.3 Blinding and fixing of the gene lists

Anyone who knows which drugs the model ranks high can, without meaning to, pick genes that make the model look good or bad. The protection is to finish each list before it meets a rank.

The AI tools that wrote each gene list and tried-drug table were barred from every file of ranks and every results page. Two exposures are known. The writer of the CLN3 gene list disclosed two incidental ones, one of them a file header stating that a corticosteroid ranks third for CLN3. And we had seen the CLN3 ranking before the CLN3 list was written. We wrote and edited no gene list.

Each gene list was fixed before any rank was joined to it. For the CLN3 list the time of fixing was not written down.

### 2.4 Checking against full texts

Every row of the gene lists and tried-drug tables was checked against the full text of its source where one could be obtained. Full texts came from open sources, OpenAlex (a free paper index) and its stored copies, publishers and libraries. 62 sources were available only as abstracts.

Claude Code agents that saw no rank read the full texts. Each gave every claim that rested on a paper a verdict with a short quote. The agents opened no rank or results file, although each could know the headline results from its instructions. The tried-drug tables are not frozen: their inclusion rule was fixed in advance, and their rows follow their sources.

Where a full text could not be obtained, the row rests on the abstract (section 5, limitation 7).

### 2.5 Matching drugs to genes

A drug's **target** is the protein it acts on. We took targets from ChEMBL 37 and matched 1,892 of Every Cure's 1,935 drugs to it by name. Names were matched to ChEMBL preferred names and synonyms. A salt resolves to its parent, and the remaining names went through ChEMBL search, accepted only on an exact name or synonym match. We then tagged each drug with the human genes its curated mechanisms act on. A drug whose gene is on a disease's list is a **matched drug**.

Four rules shaped the match. A ChEMBL "protein complex group" is too loose to name a gene and never counts as a target. A "protein family" target counts gene by gene. Everolimus, sirolimus and temsirolimus count for MTOR, because Every Cure's class for them is "mTOR inhibitor" (ChEMBL files them under FKBP1A). Name aliases join the tables to Every Cure's list: N-acetylcysteine to acetylcysteine, lithium to lithium carbonate, clomiphene to clomifene, and retigabine (also named ezogabine).

About a third of the drugs cannot be matched: of the 1,748 drugs scored for CLN3, 1,172 have a human gene. The rest are "unmapped", never "irrelevant". The map cannot see indirect actions or chemical properties. It cannot see enzyme replacements either, such as cerliponase alfa, which have no gene target.

### 2.6 Statistical methods and comparison diseases

The **middle rank** of a group of drugs is its median: half rank above it and half below. A random group's middle rank is near 874, halfway down the list. To ask whether a group ranks higher than luck would explain, we drew 20,000 random groups of the same size from the same ranking. The value **p** is the share of those random groups that ranked at least as high as the real group. A p below 0.05 means luck is an unlikely explanation. The value measures surprise, not whether a drug works. Every random draw is seeded (20261126; 20261127 for the lysosomal-mechanisms check).

The lysosomal-mechanisms check uses a two-sided p: the share of random groups at least as far from the middle as the real group, in either direction, with the standard +1 correction. With 20,000 draws its smallest possible p is 0.0001. Only that check reports q-values, which adjust p for the number of tests.

**Worked example.** The 40 tried CLN3 drugs the model scores have a middle rank of 347.5, and only 1 of 20,000 random groups of 40 did as well (p 0.00005). The 25 drugs that act on CLN3 genes in the biology-only view (below) have a middle rank of 927, and about 62 of 100 random groups of 25 did as well or better (p 0.62). We call a result like this "no better than random". Our tests detect only large effects, so that phrase means that no large effect was seen.

**Three views of a gene list.** The full-list view takes all genes on a list. The biology-only view leaves out drug-informed genes, because a high rank for a drug that was tried in the disease would otherwise look like knowledge of biology. The own-disease view takes only genes with evidence in that disease.

**Counting each target once.** Drugs that share a target rank alike. In the shared list, for example, 31 asthma and heart drugs act on one receptor. Genes hit by exactly the same drugs therefore form one target cluster, counted once, and a cluster's position for a disease is the middle rank of its drugs. The 181 drugs matched to the shared list make 29 clusters, so only a large shift, about 300 places, is detectable. There are 441 clusters among all drugs with a known target.

**Comparison diseases.** As yardsticks we ran the same tests on 17 other lysosomal diseases, split by where the main damage falls into 6 brain-led, 7 body-led and 4 mixed. We also ran them on 9 controls with no lysosomal cause (4 brain, 5 body).

**Method controls.** A method control runs the test where the model should have knowledge. For a disease with known treatments (training examples), it asks whether other drugs sharing a target with those treatments rank well for that disease. We ran it for four body diseases (hypertension, type 2 diabetes, rheumatoid arthritis, asthma) and five brain diseases (Alzheimer, Huntington and Parkinson disease, multiple sclerosis, epilepsy).

**Brain-matched controls.** A fairer control for brain diseases uses gene sets from Open Targets genetic evidence and from KEGG pathways, which are independent of our lists. Its pass rule was fixed before it was run.

**Similarity of rankings.** We measured how alike two diseases' rankings are as the Spearman rank correlation over the drugs both score. A value of 1.0 means the same order and 0 means no relation.

### 2.7 Analyses fixed in advance and exploratory analyses

Five things were fixed before any rank was joined: the 14 gene lists with their three views, the inclusion rule of the tried-drug tables and the rule that counts a graph fact as held. The other two are the test plan of the lysosomal-mechanisms check, which named its main results before its gene list existed, and the pass rule of the genetic-evidence brain control.

Everything else is exploratory. The CLN3 statistical test was chosen when the CLN3 list met the ranks, and the other-NCLs check reused it unchanged. Counting each target once, the split of lysosomal diseases into brain-led, body-led and mixed, and the method controls follow rules written after the main results of the plan were seen. The comparisons between diseases, the comparison with all approved pairs, the dating of the graph's literature and the analysis of fat-soluble weak bases were designed after the ranks were seen.

### 2.8 AI tools and division of work

We used these AI tools:

- **Claude Code 2.1.346.** It ran on Claude Fable 5.2, with Opus 5.5 as fallback. It wrote the scripts, ran the statistics, drew the figures and built this repository.
- **Claude Code agents on Sonnet 5.5 and Opus 5.5, for the lists and tables.** Sonnet 5.5 drafted the CLN3 gene list. Opus 5.5 and Sonnet 5.5 drafted the other 12 disease lists and the other 12 tried-drug tables. Opus 5.5 drafted the shared list, and Sonnet 5.5 checked every row against its sources and wrote 5 of the 85 rows. The model that drafted the CLN3 tried-drug table was not recorded.
- **Claude Code agents on Opus 5.5 and Sonnet 5.5, for the link set.** Opus 5.5 wrote the CLN3 link set, and Sonnet 5.5 took 11 of its quotes from full texts.
- **Claude Code agents on Fable 5.2, Opus 5.5 and Sonnet 5.5, for reading papers.** They read the papers (section 2.4).
- **Gemini 4 Neon, run through Google's Antigravity.** This tool comes from a different model family. It reviewed an anonymized copy of the analysis, challenged its claims and recomputed some of its numbers, not all.
- **A Claude Code agent on Sonnet 5.5, for this report.** It wrote this report from the stored outputs.

The author directed the work, reviewed the findings and takes full responsibility for the content. No AI tool is listed as an author, following the ICMJE recommendations (https://www.icmje.org/recommendations/browse/artificial-intelligence/) and the COPE position on authorship and AI tools (https://publicationethics.org/guidance/cope-position/authorship-and-ai-tools).

The scripts that run the analyses and check the findings use Python 3.14.4, DuckDB 2.0.1 and, for chemical structures, RDKit.

### 2.9 Assumptions

A gene list is a test instrument, not an agreed description of the biology. A rank is a fact about the model, not evidence about a drug: none of the results shows that the model's top drugs are wrong or that any drug helps or fails. A fact counts as held in the graph if any link joins its two things, which is generous to the graph.

## 3. Results

Findings follow the order of the Summary. Our interpretation of them is in section 4. Four terms recur:

- A **rank** is a drug's position among the 1,748 the model scores for a disease.
- A group's **middle rank** is its median, near 874 for random drugs.
- **p** is the share of 20,000 random groups that did at least as well as the real group. A value below 0.05 means luck is unlikely.
- A **training example** is a pair the model was told is a real treatment or non-treatment.

### 3.1 Similarity of rankings: the model ranks drugs by symptoms, not by cause

The rankings follow symptoms, not cause. Diseases that share downstream biology could be expected to get similar drug lists, so the test is which other diseases the NCL rankings resemble. They are as alike to the ranking for Dravet syndrome, a genetic epilepsy with no lysosomal cause, as to each other. Among lysosomal diseases, closeness follows the brain: Niemann-Pick disease type C1 (brain) is close, and Gaucher disease type 1 (body) is farther away than asthma (Table 3). The model also ranks cerliponase alfa, approved only for CLN2, higher for CLN3 (812) than for CLN2 (1,335; section 3.3). Any two of them correlate (Spearman rank correlation, where 1.0 means the same order and 0 no relation) at 0.71 to 0.85, with a median of 0.79 over all 78 pairs. At 0.8, a drug near the top of one NCL's list is usually near the top of the others. In Table 3, the rows other than the first are medians over the 13 NCLs.

**Table 3. Correlation of the NCL rankings with other rankings.**

| Compared with | Correlation |
|---|---|
| Another NCL | 0.79 (range 0.71 to 0.85) |
| Dravet syndrome, a genetic epilepsy with no lysosomal cause | 0.78 |
| Niemann-Pick disease type C1 | 0.73 |
| Pompe disease | 0.56 |
| Fabry disease | 0.50 |
| Asthma | 0.37 |
| Gaucher disease type 1 | 0.22 |
| The model's generic "epilepsy" entry | 0.16 |

![Bar chart of how alike the 13 Batten disease rankings are to each other and to other diseases' rankings](figures/ranking-similarity.png)

**Figure 1. Correlation of the 13 Batten disease rankings with other rankings.** The Batten rankings resemble one another (0.79) about as much as they resemble Dravet syndrome's (0.78), and far more than asthma's (0.37) or the generic epilepsy entry's (0.16).

The closeness is to Dravet syndrome, not to epilepsy in general. The top of every NCL list is seizure, psychiatric, Parkinson-type and dementia medicine. Each NCL ranking also follows the model's typical brain-disease ranking. That ranking orders the drugs by their middle rank across eight brain diseases with no lysosomal cause: Alzheimer, Huntington and Parkinson disease, Dravet and Rett syndrome, epilepsy, multiple sclerosis and spinal muscular atrophy type 2. The NCL rankings follow it as closely as the rankings of Rett syndrome and Parkinson disease do (correlation 0.74 to 0.85, against 0.84 for Rett syndrome and 0.83 for Parkinson disease). Huntington disease and Parkinson disease have training examples (7 and 33) and follow it as closely (0.88 and 0.83).

The graph links the NCL diseases in much the same way. In the graph, 11 of the 13 NCL diseases link directly to all 13 NCL genes, and 42% to 66% of each disease's links go to symptoms.

**Register and data.** [EC-01](FINDINGS.md#ec-01), [EC-08](FINDINGS.md#ec-08) and [EC-11](FINDINGS.md#ec-11). The correlations, including the generic-epilepsy value (0.158, shown as 0.16), are recomputed from Every Cure's file in part 3 of [reproduce/results.json](reproduce/results.json). The agreement with the typical brain-disease ranking is in [analysis/lysosomal-mechanisms-check/out/generic_ranking.csv](analysis/lysosomal-mechanisms-check/out/generic_ranking.csv), and the graph link counts for CLN3 are in [analysis/cln3-check/out/kg_links.json](analysis/cln3-check/out/kg_links.json). Each other NCL has a file of its own, for example [analysis/other-ncls-check/diseases/cln1/out/kg_links.json](analysis/other-ncls-check/diseases/cln1/out/kg_links.json).

**Strength of evidence.** The correlations can be checked from Every Cure's own file. The comparison with the typical brain-disease ranking and the graph link counts rest on our extracts of Every Cure's files. The comparison is exploratory: we chose the comparison diseases after the CLN3 results.

### 3.2 Training data: none of the 13 gene-defined Batten diseases has a training example

The model was never shown a confirmed treatment, or a confirmed non-treatment, for any of the 13 gene-defined NCLs. Every NCL ranking is therefore the model's own inference. We counted flagged rows (`is_known_positive` or `is_known_negative`) across the whole release, not a sample: 63,454 of 39,508,102 rows. A flagged row carries no rank.

Forty disease terms exist for NCLs, counting subtypes. Of these, 22 have score rows, and 21 of those 22 have no flagged row, including all 13 gene-defined NCLs. For CLN3 disease, all 1,748 rows have every flag false. For scale, a common disease has many training examples, and even a rare lysosomal disease has some. In the label rows we pulled, type 2 diabetes has 110 (50 of them for drugs on the 1,748-drug list) and epilepsy has 303 (187 on the list). Gaucher disease type 1 has 4 and Fabry disease has 2.

**One subtype term has training examples.** The term "NCL8 northern epilepsy variant" (`MONDO:0012391`, a subtype of CLN8) has 1 known positive, primidone, and 4 known negatives: bethanechol, clozapine, metoclopramide and mefloquine. MONDO is the disease classification whose identifiers Every Cure uses. We could not trace the source of these labels. The term lies outside the 13 disease IDs in our tests.

**Register and data.** [EC-02](FINDINGS.md#ec-02). Counts and the training rows are in part 1 of [reproduce/results.json](reproduce/results.json).

**Strength of evidence.** This finding is a count over Every Cure's scores file, and Every Cure's files confirm it.

### 3.3 Approved CLN2 treatment: cerliponase alfa ranks in the bottom quarter

The model ranks the one approved Batten treatment in the bottom quarter of its list for its own disease, although Every Cure's records name the drug as an approved use. Cerliponase alfa, the approved CLN2 enzyme treatment, ranks 1,335 of 1,748 for CLN2. The model gives it almost no weight as a treatment, less than it gives a typical mid-list drug. Its "treats" score is 0.0000084, with nearly all the weight on "unknown" (0.99999). For scale, the top drug for CLN2, carbamazepine, scores 0.56, and the drugs in the middle of the CLN2 list score about 0.000053. The model ranks cerliponase alfa higher, 812, for CLN3, for which it is not approved.

Every Cure's own files record that it treats CLN2. The indications list has one row for it, marked on-label and the only row for any NCL. The scores file's CLN2 row carries the on-label flag. The graph holds an "applied to treat" link from DrugCentral, a public drug database. Yet the pair is not a training example.

Levacetylleucine, approved for Niemann-Pick disease type C in September 2024 ([FDA](https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treat-niemann-pick-disease-type-c)), is in the same position. It is on-label in the indications list and is not a training example. It ranks mid-list for the type C term (915 of 1,744; `MONDO:0018982`) and lower for type C1 (1,312 of 1,748). The graph ties the drug to the type C term by one text-mined "associated with" link (extracted by software from paper text) and has no link from it to type C1.

**Comparison with other approved pairs.** We joined the whole indications list to the whole scores file. The indications list has 2,034 on-label pairs. Of these, 833 are training examples of a treatment and 6 are training examples of a non-treatment. A further 1,132 are scored without being training examples, and 63 are not in the scores file. Being approved without being a training example is therefore common. Whether Every Cure leaves those pairs out of training on purpose is question 2 in [section 7.2](#questions-for-every-cure).

What is unusual is the rank. Most such pairs rank high, and few rank as low as these two. Across the 1,132 pairs the middle rank is 230 of 1,748, and 392 of them are in the top 100. Only 44 (4%) rank as low as cerliponase alfa's 1,335, and 153 (14%) as low as levacetylleucine's 915.

![Histogram of 1,132 approved pairs, half in the top 230, above a strip of 19 lysosomal treatments, middle rank 811; cerliponase alfa marked at 1,335.](figures/approved-not-taught-ranks.png)

**Figure 2. Cerliponase alfa ranks lower than 96% of the approved treatments the model was not trained on.** The bars show all 1,132 approved drug-disease pairs that are not training examples; half rank in the top 230 of 1,748. The dots show the 19 that treat lysosomal diseases, with a middle rank of 811; cerliponase alfa for CLN2 disease ranks 1,335 and levacetylleucine for Niemann-Pick disease type C ranks 915.

Approved lysosomal treatments rank lower as a group than approved pairs in general. The 19 such pairs among the 1,132 have a middle rank of 811. The lowest are vestronidase alfa for mucopolysaccharidosis type 7 (1,447), avalglucosidase alfa for Pompe disease (1,433) and cerliponase alfa for CLN2 (1,335). Most are enzyme replacement therapies: manufactured copies of the missing enzyme, given by infusion. "Lysosomal storage disease" here means the 185 disease terms under that heading in the MONDO classification.

Other approved lysosomal drugs that are not training examples rank unevenly for their own disease, from near the top of the list to its bottom sixth. Ranks are among 1,744 to 1,748 drugs, depending on the disease, and a random drug sits near 874. The Gaucher type 1 drugs rank high: miglustat 58, imiglucerase 269, eliglustat 271. The three Pompe enzyme replacements run from mid-list to the bottom fifth (764 to 1,433). Pegunigalsidase alfa is mid-list for Fabry disease (876).

The two Niemann-Pick type C drugs rank low for type C1 (levacetylleucine 1,312, arimoclomol 1,512). They rank mid-list for the type C term, the one the indications list uses (915 and 811). The FDA approved both in September 2024 ([arimoclomol](https://www.fda.gov/news-events/press-announcements/fda-approves-first-treatment-niemann-pick-disease-type-c), [levacetylleucine](https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treat-niemann-pick-disease-type-c)). The indications list has no CLN3 row for any drug.

**Register and data.** [EC-03](FINDINGS.md#ec-03) and [EC-12](FINDINGS.md#ec-12). Every number is recomputed from Every Cure's files in parts 2 and 5 of [reproduce/results.json](reproduce/results.json). The 25 on-label lysosomal pairs with their status and rank are in [proposed-changes/approved_lysosomal_pairs.csv](proposed-changes/approved_lysosomal_pairs.csv) and proposal [B3](PROPOSED-CHANGES.md#b3).

**Strength of evidence.** The ranks, flags, rows and counts can be checked in Every Cure's own files. The comparison with all approved pairs is exploratory.

### 3.4 Drugs aimed at the pathways around each Batten gene: no higher than chance

In 10 of the 11 diseases that could be tested, drugs aimed at the pathways around each Batten gene rank no better than random drugs. Apart from cerliponase alfa, which replaces the missing CLN2 enzyme and has no gene target in ChEMBL (section 3.3), no approved drug acts on a Batten gene itself. The test therefore uses the other genes on each disease's list, the pathways around the broken gene, and the approved drugs, made for other diseases, that act on them. For CLN3 these are 25 drugs on 8 genes: mTOR inhibitors (the signaling that controls how lysosomes are built), TNF and interleukin blockers (inflammation) and c-Abl inhibitors (cell-death signaling). Drugs that share a target are scattered across the whole list. The three mTOR inhibitors rank 99 (everolimus), 477 (sirolimus) and 1,203 (temsirolimus). The TNF blockers run from 321 (etanercept) to 1,395 (golimumab). The test takes, for each disease, the matched drugs: drugs that act on a gene on the disease's list. It asks whether the model ranks them higher than random drugs. The biology-only view leaves out genes that are listed only because a drug acting on them had been tried in the disease (section 2.6).

**CLN3.** The broadest version looks like a small lift: 111 matched drugs have a middle rank of 747, against 874 for random drugs (p 0.054, borderline). The lift comes from drug-informed genes, which are listed because a drug acting on them was tried in the disease. Of the 111 drugs, 86 enter only through those genes, and 8 of the 11 matched drugs in the top 100 are corticosteroids. Without those genes the lift disappears. In the biology-only view, the 25 remaining drugs rank no better than random (middle rank 927, p 0.62). So do the 30 drugs on genes with CLN3 evidence, the own-disease view (middle rank 923, p 0.62). Counting each target once gives the same answer. A target's position is the middle rank of its drugs, and a typical target sits at 936 for CLN3. The three versions sit at positions 815, 1,002 and 1,022 (p 0.54, 0.75, 0.68).

**The other twelve NCLs.** In the biology-only view, CLN4 and CLN6 have one matched drug each, too few for a test. Of the other ten, nine rank no better than random. With CLN3, that makes 10 of the 11 diseases that could be tested. CLN1 is the exception, and its signal is not specific to CLN1. Its 48 biology-only drugs rank far higher than random (middle rank 116, p below 0.0001). Its list includes two dopamine receptors, DRD2 and DRD4, and the antipsychotic and Parkinson medicines that act on them rank near the top for every NCL. We tested whether those drugs rank better for CLN1 than for the other NCLs, as they would if the model knew CLN1's biology. They gain only 3.5 places (p 0.40). No NCL shows a disease-specific signal.

In the full-list view two more diseases beat chance, both through drug-informed genes. CLN4's 3 drugs have a middle rank of 148 (p 0.02), and CLN12's 75 drugs a middle rank of 124 (p below 0.0001). For CLN12, the serotonin transporter and two dopamine receptors, listed because paroxetine and amisulpride were tried, bring in 62 of the 75 drugs. Most are antipsychotics and antidepressants. Counted once per target, CLN12's full list is no better than random (8 targets, p 0.15), and CLN4 has too few targets to test.

**The shared lysosome-repair list.** The NCLs as a group show the same answer: the list's targets rank no better than a typical target (middle position 893, against 986; p 0.50). Of the list's 84 genes, 48 have no approved drug with a curated mechanism and can never be tested.

**Body against brain.** The same targets rank better than chance for diseases that mainly damage the body, lysosomal or not. They rank no better than chance for diseases that mainly damage the brain (Table 4). Table 4 counts each target once. "Listed targets" is the middle position of the 29 clusters on the shared list, across the diseases of a group. "Typical target" is the same value for all 441 clusters among drugs with a known target. It runs from 914 to 1,057, below the list's midpoint of 874, so each group is compared with its own typical target rather than with 874.

**Table 4. Where the listed targets rank, by disease group.**

| Disease group | Listed targets, middle position | Typical target | p | Reading |
|---|---|---|---|---|
| 13 NCLs | 893 | 986 | 0.50 | No better than chance |
| Brain-led lysosomal (6) | 761 | 933 | 0.12 | No better than chance |
| Brain controls (4) | 867 | 1,057 | 0.35 | No better than chance |
| Body-led lysosomal (7) | 635 | 926 | 0.008 | Better than chance |
| Mixed lysosomal (4) | 715 | 971 | 0.016 | Better than chance |
| Body controls (5) | 579 | 914 | 0.003 | Better than chance |

The NCLs sit with the brain rows. They rank 26 to 104 places lower than any other group, but no such gap can be told from chance (p 0.10 to 0.60). After correcting for the 39 diseases tested, only Gaucher type 1 clearly beats chance (435 against 841, q 0.008, which is p adjusted for the number of tests). Gaucher type 1 has 4 training examples, against 1 for its sibling, type 3.

**The method control.** For body diseases (hypertension, type 2 diabetes, rheumatoid arthritis, asthma), drugs that share a target with a disease's known treatments rank far above chance (positions 139 to 291, p 0.0001 to 0.0007). For brain diseases the result is partial: the test barely separates one brain disease from another. Huntington and Parkinson disease pass against other brain diseases, but their targets also rank far above chance for the NCLs (264 and 295, against a typical 986). Alzheimer disease, multiple sclerosis and epilepsy show no specific signal.

**Brain-matched controls.** A control built from genetic evidence mostly gives the same partial result. Under a rule fixed in advance it passed for 1 of 4 diseases (multiple sclerosis, p 0.002). Of 6 testable gene sets, 2 pass when gene sets from KEGG, a public pathway database, are counted as well (multiple sclerosis from genetic evidence, and Parkinson disease from its KEGG pathway, p 0.003).

**Register and data.** [EC-04](FINDINGS.md#ec-04), [EC-05](FINDINGS.md#ec-05), [EC-06](FINDINGS.md#ec-06) and [EC-09](FINDINGS.md#ec-09). CLN3 views: [analysis/cln3-check/out/rank_tests.json](analysis/cln3-check/out/rank_tests.json) and [summary.json](analysis/cln3-check/out/summary.json). All 13 NCLs: [analysis/other-ncls-check/out/cross_disease_table.csv](analysis/other-ncls-check/out/cross_disease_table.csv), with the CLN1 comparison with its sibling NCLs in [cross_ncl.json](analysis/other-ncls-check/out/cross_ncl.json). Target clusters and groups: [analysis/lysosomal-mechanisms-check/out/cluster_tests.csv](analysis/lysosomal-mechanisms-check/out/cluster_tests.csv) and [cluster_contrasts.csv](analysis/lysosomal-mechanisms-check/out/cluster_contrasts.csv); CLN3 and the other NCLs counted once per target: [ncl_views_per_target.csv](analysis/lysosomal-mechanisms-check/out/ncl_views_per_target.csv). Controls: [method_controls.csv](analysis/lysosomal-mechanisms-check/out/method_controls.csv) and [brain_controls.csv](analysis/lysosomal-mechanisms-check/out/brain_controls.csv).

**Strength of evidence.** This is our softest finding. It depends on our gene lists, on our brain-led, body-led and mixed split, and on tests that detect only large shifts. The lists and their three views were fixed in advance, and the other comparisons are exploratory (section 2.7). Section 4.2 discusses what the method control means for the NCL result, and section 4.3 (hypothesis 4) a chemical property that a gene list cannot represent.

### 3.5 Drugs tried in CLN3: high ranks, but no higher for CLN3 than for unrelated diseases

The model ranks the drugs already tried in CLN3 far above random drugs, but it ranks them just as high for almost every other disease, so the high rank is not about CLN3. These are well-studied, widely used medicines; the best placed for CLN3 are brain, seizure and steroid medicines, the classes that dominate the CLN3 ranking as a whole (section 1.4).

**CLN3.** Forty of the drug names in the CLN3 tried-drug table (approved drugs tested in the disease itself) are on the model's list. Their middle rank is 347.5 of 1,748, and only 1 of 20,000 random groups did as well (p 0.00005). Of the 40, 11 are in the top 100. Counting each drug class once (28 classes), the result holds (334.5, p 0.0001). The best placed are lamotrigine 11, memantine 16, aripiprazole 23, triamcinolone 29, donepezil 41 and prednisolone 53. Drugs that researchers tried for a lysosomal or immune mechanism sit mid-list (miglustat 614, gemfibrozil 676).

**The same drugs for other diseases.** But the model ranks the same 40 drugs just as high for almost every disease. Across the 44 diseases with published rankings, their middle rank runs from 223 to 581.5, always far above random drugs. CLN3 comes 17th: the drugs rank higher for Alzheimer disease (223), Fabry disease (254) and multiple sclerosis (289), and about as high for type 2 diabetes (342.5) and hypertension (352). The table of all 44 is [`analysis/cln3-check/out/tried_drugs_across_diseases.csv`](analysis/cln3-check/out/tried_drugs_across_diseases.csv).

**Links to tried drugs in the graph.** In Every Cure's graph, all 41 drug and chemical entries linked directly to CLN3 disease are linked only by text mining, that is, by statements software extracted from paper text. The cerliponase alfa links from PrimeKG, a public knowledge graph (section 3.8), sit on a node typed as a protein, so they are not among the 41.

**The other NCLs.** For the other NCLs, tried drugs rank no better than random. CLN4 is the one exception (7 scored drugs, middle rank 332, p 0.03). It is one of nine tests with no correction for running nine.

**Pairs with human evidence.** The model gives the drugs with evidence in people no consistent placement. Nine pairs with trial or case-series evidence have a rank, spread from 53 to 1,335 of 1,748 (middle rank 530, against 874 for random drugs). We ran no test on them, and with nine pairs only a large effect could show.

<a id="table-5"></a>

**Table 5. The nine drug-disease pairs with human evidence that have a rank.**

| Drug | Disease | Rank | Evidence | Direction recorded |
|---|---|---|---|---|
| Prednisolone, a corticosteroid | CLN3 | 53 | [case series](https://pubmed.ncbi.nlm.nih.gov/18378887/) | mixed |
| Miglustat, approved for Gaucher disease type 1 | CLN6 | 294 | [case series](https://pubmed.ncbi.nlm.nih.gov/43067314/) | mixed |
| Amiodarone, a heart-rhythm drug | CLN11 | 295 | [trial](https://doi.org/10.1007/s10072-014-1683-y) | no effect |
| Nimodipine, a calcium-channel blocker | CLN11 | 458 | [trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5671622/) | no effect |
| Mycophenolate mofetil, an immune suppressant | CLN3 | 530 | [trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC6323012/) | no effect |
| Miglustat | CLN3 | 614 | [trials](https://pmc.ncbi.nlm.nih.gov/articles/PMC12424071/) and [registry record](https://clinicaltrials.gov/study/NCT05174039) | improved, mixed |
| Fingolimod, a multiple sclerosis drug | CLN1 | 896 | [case series](https://pmc.ncbi.nlm.nih.gov/articles/PMC12854295/) | mixed |
| Cysteamine, approved for cystinosis | CLN1 | 1,159 | [case series](https://pmc.ncbi.nlm.nih.gov/articles/PMC3755542/); [trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC4139936/) with N-acetylcysteine | mixed |
| Cerliponase alfa, the approved CLN2 enzyme treatment | CLN2 | 1,335 | [trials](https://pubmed.ncbi.nlm.nih.gov/29688815/) and case series | improved in 10 of 12 rows |

Three pairs are negative samples: studies that reported no significant change in what they measured, kept in the tables on purpose. Mycophenolate mofetil in CLN3 was a placebo-controlled trial, designed to test tolerability and not efficacy. It showed no definite effect in two 8-week periods ([Augustine 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6323012/)). Amiodarone in CLN11 was a five-patient open pilot. Nimodipine in CLN11 was an eight-week open-label safety study that used progranulin levels as its measure. None was large enough to show a clinical effect.

The model does not set the three apart: their ranks (295, 458, 530) sit inside the range of the other six. Flupirtine in CLN3 (a case series with no effect, [Cialone 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3174318/)) and a vitamin E and selenium combination are not on the model's drug list.

**Sensitivity to subsets of the table.** The CLN3 result holds in subsets of the current table. The 32 drugs with an improved result have a middle rank of 434 (p 0.0009), and the 8 scored hits of one cell screen ([Soldati 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8495452/)) have 290 (p 0.008). The prednisolone row rests on two reviews rather than on its primary paper ([Aberg 2008](https://pubmed.ncbi.nlm.nih.gov/18378887/)).

**Chemical property of one screen's hits.** The approved-drug hits of the CLN3 cell screen in [Soldati 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8495452/) share a chemical property that a gene list cannot represent. Five of the 8 scored hits (63%) are fat-soluble basic amines, against 19% of other drugs (p 0.008). Such molecules collect inside lysosomes, and this is the property the authors propose as the mechanism. The rule is molecular weight up to 900, calculated fat-solubility (logP) of 3.0 or more and at least one basic aliphatic amine. The hits of an older screen, [Petcherski 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6953052/), do not show it (2 of 6, p 0.31). Clomiphene has no structure in ChEMBL under its mapped record; entered by hand, it makes 3 of 7 (p 0.13).

The model shows no CLN3-specific view of the property. It ranks the 265 such drugs slightly better than chance for CLN3 (middle rank 727, against 776 for all other drugs; p 0.001). It ranks them equally well for eight other brain diseases, so the CLN3 difference is one percentile point (p 0.24).

**Register and data.** [EC-07](FINDINGS.md#ec-07), [EC-14](FINDINGS.md#ec-14) and [EC-15](FINDINGS.md#ec-15). The CLN3 tests are in [analysis/cln3-check/out/rank_tests.json](analysis/cln3-check/out/rank_tests.json) and the drug-class count in [analysis/lysosomal-mechanisms-check/out/tried_drug_classes.json](analysis/lysosomal-mechanisms-check/out/tried_drug_classes.json). Table 5 is built from [analysis/strongest-evidence-ranks/out/strongest_evidence_ranks.csv](analysis/strongest-evidence-ranks/out/strongest_evidence_ranks.csv). The tables are in [data/tried-drugs/tried_drugs_all_ncls.csv](data/tried-drugs/tried_drugs_all_ncls.csv). The graph link counts are in [analysis/cln3-check/out/kg_links.json](analysis/cln3-check/out/kg_links.json), the sensitivity of the CLN3 test to subsets of the table in [analysis/cln3-check/out/full_text_sensitivity.json](analysis/cln3-check/out/full_text_sensitivity.json), and the chemical-property analysis in [analysis/cln3-check/out/lipophilic_amines.json](analysis/cln3-check/out/lipophilic_amines.json).

**Strength of evidence.** These findings depend on our tried-drug tables. The tables' inclusion rule was fixed in advance, and the test was chosen when the table met the ranks. Counting by drug class, the table of nine pairs, the subset analyses and the chemical-property analysis, with its comparison with other brain diseases, are exploratory. The chemical-property rule uses structure only, without pKa (how strongly an amine acts as a base), and its comparison group is the drug list, not the screens' own libraries.

### 3.6 Knowledge-graph coverage: about one in five of the Batten facts checked

Every Cure's graph lacks most of the Batten facts we checked, and recent facts most often. We checked 240 dated facts (section 2.2), of which 238 can be checked. A fact counts as held when any link joins its two things, in either direction and with any relation type, so the rule is generous.

The graph holds about one in five of the checkable facts (53 of the 238, 22%). It holds every disease-gene fact (all 13) but few pathway-gene facts (40 of the 223). More than half of what it lacks is recent: of the 185 missing facts, 103 come from papers of 2018 or later (Table 6). For CLN3 the gap is about the same as overall: the graph lacks 20 of 26 facts.

**Table 6. Dated facts held and missing in the graph, by year of the source paper.**

| Year of the source paper | Facts | Missing from the graph | Share missing |
|---|---|---|---|
| To 2009 | 35 | 20 | 57% |
| 2010 to 2017 | 65 | 51 | 78% |
| 2018 to 2021 | 55 | 40 | 73% |
| 2022 or later | 71 | 63 | 89% |
| Year unknown | 12 | 11 | not computed |

![Stacked bars of dated facts held and missing in the graph, by year of the source paper](figures/graph-coverage-by-year.png)

**Figure 3. Dated Batten facts held and missing in Every Cure's graph, by year of the source paper.** The graph misses 63 of the 71 facts from papers of 2022 or later (89%), the largest share of any dated period.

**The graph's cited literature stops in mid-2024.** PubMed numbers papers in the order they are entered, so the highest number cited on a link roughly dates the newest literature the graph has taken in. We pulled 32 link files: the 13 NCLs, the CLN3 gene, 17 other lysosomal diseases and a parent Gaucher disease entry. Across them, the newest cited paper appeared in June 2024 and is unrelated: a skin-cancer imaging paper on a text-mined link in the Tay-Sachs file ([DOI](https://doi.org/10.3389/fonc.2024.1320220)). Three recent CLN3 papers are cited on no link: [Nyame 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10999246/), [Nyame 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12158761/) and [Wang 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC12994750/). This is an inference from PubMed numbers, not a statement by the graph. The reproduction script recomputes the highest PubMed number cited around the 13 NCLs and the CLN3 gene. The newest is on the CLN3 gene node: a CLN3 preprint of 13 Jun 2024 ([Han 2024 preprint](https://doi.org/10.1101/2024.06.09.597388)).

**The CLN3 link set.** To show what could fill the gap, we compiled 108 links from 47 sources in the format of Every Cure's graph. Most would be new to the graph: 87 of the 108 join pairs the graph does not link, and 21 are already there. Of the 108 links, 63 are drugs tested in CLN3 (46 drugs; 45 improved, 10 mixed, 8 no effect). Of the other 45, 42 are new to the graph. Drug links say "tested", never "treats". They carry a flag against use as a "treats" label, because a model that learned "treats" from one cell screen would be misled.

**Register and data.** [EC-16](FINDINGS.md#ec-16) and [EC-17](FINDINGS.md#ec-17). The facts are in [data/graph-gaps/gap_facts.csv](data/graph-gaps/gap_facts.csv) and the per-disease counts in [gap_by_disease.csv](data/graph-gaps/gap_by_disease.csv). The links are in [data/cln3-links/cln3_links.csv](data/cln3-links/cln3_links.csv). The highest cited PubMed number is in part 6 of [reproduce/results.json](reproduce/results.json), and the link audit of the 30 lysosomal diseases is in [analysis/lysosomal-mechanisms-check/out/kg_audit.csv](analysis/lysosomal-mechanisms-check/out/kg_audit.csv).

**Strength of evidence.** The highest PubMed numbers can be checked in Every Cure's own files, though dating a number needs a PubMed lookup. The dates of those numbers and the Tay-Sachs value rest on our extracts of the graph. The rule for counting a fact as held was fixed before the link set was built, and the dating is exploratory. The 22% and 89% depend on lists we built: 223 of the 240 facts come from our gene lists, and only the 13 disease-gene facts and 4 key findings are independent of them. The script proves that a quote is in its source, not that the quote supports the link.

### 3.7 Drug coverage of the gene lists: most genes have no approved drug with a recorded direct action

About half the genes on our CLN3 list, and most genes on the other lists, have no approved drug acting on them directly. For 26 of the 49 genes on our CLN3 list, no approved drug on Every Cure's list has a curated mechanism acting on the gene. Among them are PLA2G15, CLN5, CLN6, CLN8, TFEB and MCOLN1. The same holds for 139 of the 186 distinct genes on the other 12 NCL lists (75%) and for 48 of the 84 lysosome-repair genes. A test that matches drugs to genes has nothing to match for these.

Lysosomal treatments show the same blind spot. ChEMBL lists 25 drugs as approved for a lysosomal storage disease. Only 2 of the 25 (miglustat and eliglustat) match a gene on our shared list. One more, migalastat, targets a gene that is not on the list. The other 22 have no gene target at all: 18 enzyme replacements (cerliponase alfa among them), one gene therapy, and cysteamine, arimoclomol and levacetylleucine.

**Register and data.** [EC-10](FINDINGS.md#ec-10). The CLN3 genes without a drug are listed in [analysis/cln3-check/out/summary.json](analysis/cln3-check/out/summary.json), the counts for the other NCLs in [analysis/other-ncls-check/out/cross_disease_table.csv](analysis/other-ncls-check/out/cross_disease_table.csv), and the 25 approved drugs in [analysis/follow-up-analyses/out/untargeted_lsd_drugs.csv](analysis/follow-up-analyses/out/untargeted_lsd_drugs.csv).

**Strength of evidence.** This rests on ChEMBL's curated mechanisms and on our gene lists.

### 3.8 Data records: apparent errors in Every Cure's data

Several records in Every Cure's data look wrong, and each stays an apparent error until Every Cure confirms it. The graph says cerliponase alfa, approved only for CLN2 disease, treats 17 other Batten disease terms ([A1](PROPOSED-CHANGES.md#a1)). A tuberculosis antibiotic is one of only four training examples for Gaucher disease type 1 ([A2](PROPOSED-CHANGES.md#a2)). A Fabry disease treatment approved in the US is marked not approved there ([A3](PROPOSED-CHANGES.md#a3)). Three medicines sit on the indications list beside a disease they do not treat ([A4](PROPOSED-CHANGES.md#a4)). Nine listed uses are taught to the model as non-treatments ([B1](PROPOSED-CHANGES.md#b1)). [PROPOSED-CHANGES.md](PROPOSED-CHANGES.md) gives each record with its identifiers, our proposal and the evidence, together with two related patterns ([B2](PROPOSED-CHANGES.md#b2), [B3](PROPOSED-CHANGES.md#b3)) and the contributions we offer ([C1](PROPOSED-CHANGES.md#c1), [C2](PROPOSED-CHANGES.md#c2), [C3](PROPOSED-CHANGES.md#c3)).

**Register and data.** [EC-13](FINDINGS.md#ec-13). Every record is read from Every Cure's files in parts 2 and 4 of [reproduce/results.json](reproduce/results.json). The longer lists are in [proposed-changes/cerliponase_alfa_treats_links.csv](proposed-changes/cerliponase_alfa_treats_links.csv), [cycloserine_known_positives.csv](proposed-changes/cycloserine_known_positives.csv) and [listed_pairs_labeled_known_negative.csv](proposed-changes/listed_pairs_labeled_known_negative.csv).

**Strength of evidence.** Every record can be checked in Every Cure's own files. The approved uses were read from the FDA labels linked in [PROPOSED-CHANGES.md](PROPOSED-CHANGES.md). We have not traced the origin of any record.

## 4. Discussion

Everything in this section is our interpretation of the results in section 3. Each hypothesis is labeled as one.

### 4.1 Synthesis of the findings

Read together, [EC-01](FINDINGS.md#ec-01), [EC-02](FINDINGS.md#ec-02) and [EC-03](FINDINGS.md#ec-03) describe what the model was given. None of the 13 Batten diseases has a training example (section 3.2). Each NCL ranking is therefore the model's own inference, with no known Batten treatment or non-treatment to anchor it. The model ranks the 13 diseases almost identically (section 3.1). It ranks the one approved Batten treatment in the bottom quarter, although Every Cure's own files record that the drug treats CLN2 (section 3.3).

The findings on gene lists and tried drugs ([EC-04](FINDINGS.md#ec-04) to [EC-07](FINDINGS.md#ec-07)) ask whether the model uses Batten biology and existing evidence anyway. For 10 of the 11 diseases that could be tested, drugs acting on genes listed for a biological reason rank no better than random (section 3.4). Drugs already tried in CLN3 rank high, led by brain, seizure and steroid medicines (section 3.5).

The graph and drug-coverage findings ([EC-16](FINDINGS.md#ec-16) and [EC-10](FINDINGS.md#ec-10)) describe what the model's inputs and our matching method can see. The knowledge graph holds about one in five of the facts we checked (section 3.6). Most genes on our lists have no approved drug with a recorded direct action (section 3.7).

### 4.2 Interpretation of individual results

**Similar rankings (section 3.1).** The reading that the NCLs share one symptom-led ranking fits the facts but cannot be tested directly, and the generic epilepsy entry at 0.16 limits it. Missing training examples could be another reason for the similarity. We do not claim it, because Parkinson and Huntington disease have training examples and still follow the typical ranking.

**Approved lysosomal treatments (section 3.3).** The model may have little to connect such a drug to its disease beyond the approval itself, which cannot be tested from outside. The FDA approved levacetylleucine and arimoclomol in September 2024, so the graph may predate them.

**Drugs aimed at the pathways around each Batten gene (section 3.4).** Gaucher type 1's 4 training examples, against 1 for its sibling type 3, are the likelier reason it clearly beats chance. The method control means that the test sees a disease's broad body system, not gene-level biology. Two explanations fit the NCL result, and we cannot choose between them. The model may hold little mechanism knowledge that reaches brain diseases, or the test may be unable to see it there. Either way, "no better than random" counts for less for the NCLs than for a body disease.

**Tried drugs in CLN3 (section 3.5).** The tried drugs rank as high for Alzheimer disease, Fabry disease or hypertension as for CLN3, so the high ranks do not show that the model knows CLN3. The ranking may instead follow what a drug is used for and what is written near CLN3, not why researchers tried it (hypothesis 3 below).

**Drug coverage of the gene lists (section 3.7).** The gap is a limit of matching drugs to genes, not a sign that repurposing cannot reach these diseases, because a drug can act indirectly.

**Data records (section 3.8).** The agalsidase beta record may be a deliberate merge.

### 4.3 Hypotheses

Each item is a hypothesis that no source states directly.

1. **The Batten diseases look alike to the model because it has no training examples for them and its graph links them in nearly the same way.** The 13 rankings are near copies, none has a training example, and 11 of 13 link to all 13 Batten genes ([EC-01](FINDINGS.md#ec-01), [EC-02](FINDINGS.md#ec-02), [EC-11](FINDINGS.md#ec-11)). Against this, Parkinson and Huntington disease have training examples yet follow the typical brain-disease ranking. Two changes would test it. One is adding labeled pairs for one Batten disease. The other is removing them for a lysosomal disease that has them (Gaucher disease type 1, with 4).
2. **Adding recent, sourced CLN3 biology to the graph would change where drugs acting on it rank.** The graph lacks 63 of 71 dated facts from 2022 on. Re-scoring with and without our 45 non-drug CLN3 links (42 new to the graph) would test it.
3. **The ranking follows how widely a drug is used and studied, not why researchers tried it in CLN3.** Tried drugs rank above chance for CLN3 and just as high for unrelated diseases, led for CLN3 by seizure and brain medicines. Five tried for lysosomal or immune mechanisms sit at 530 to 735 ([EC-07](FINDINGS.md#ec-07)). Against this, the 22 tried drugs that also act on a gene on our list rank better than chance (middle rank 498, p 0.013), though less well than the whole group. Checking whether text-mined links explain the ranks of equally studied drugs would test it.
4. **Part of what a CLN3 cell screen detects is a chemical property: fat-soluble weak bases, which collect inside lysosomes.** Such drugs are over-represented among the hits of one screen of approved drugs in CLN3 cells (section 3.5, [EC-14](FINDINGS.md#ec-14)). The model does not treat the property as special to CLN3, because it ranks such drugs just as well for eight other brain diseases. We designed the test after seeing ranks, with small numbers and no pKa. Repeating the enrichment with a calculated pKa on the hits of further CLN3 drug screens would test it.
5. **Tests that link drugs to a disease through the genes the drugs act on under-represent lysosomal treatments.** Of 25 drugs approved for a lysosomal storage disease, 22 have no gene target in the table. Approved lysosomal drugs rank unevenly for their own disease ([EC-12](FINDINGS.md#ec-12)). A benchmark could treat those 22 as their own group.
6. **The lipid BMP, a fat found in lysosomes, moves in opposite directions across the Batten diseases.** BMP is reported low or absent with loss of CLN5, CLN6 or CLN8 ([Singh 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC12055030/)) and about 20-fold higher in storage material from CLN1 mice ([Tieze 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13733482/)). The baseline in CLN5 cells is disputed. One BMP panel across the Batten types, under the same serum conditions, would test it.
7. **A blood measure of lysosphingolipids could differ by degree across the Batten diseases and progranulin deficiency.** Lysosphingolipids are sphingolipid fats that have lost a fatty-acid chain. Glucosylsphingosine, one of them, is raised in people with CLN11 ([Khrouf 2023](https://pubmed.ncbi.nlm.nih.gov/37003407/)) and in CLN3 mouse models ([Wald 2025](https://pubmed.ncbi.nlm.nih.gov/40639691/)). Changing the activity of the enzyme acid ceramidase has had effects in both directions, in narrow settings. Krabbe disease is another lysosomal disease. Blocking the enzyme with carmofur lengthened life only in Krabbe-model mice that also carried one mutant acid ceramidase allele ([Li 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6778236/)). Carmofur also lowered glucosylsphingosine in GBA1-knockout cells and in neurons from people with Parkinson disease who carry one GBA1 variant ([Kim 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6251682/)). Adding the enzyme helped photoreceptors in a CLN3 retina-cell model and in CLN3 miniswine eyes, after one injection ([Han 2025 preprint](https://www.biorxiv.org/content/10.1101/2025.07.10.664233v1.full)). Measuring lysosphingolipids with acid ceramidase and ceramide, in cells and plasma, across the Batten types would test it.

## 5. Limitations

1. **The gene lists and tried-drug tables are AI drafts from the literature.** Each gene has a source, and 16 of the 49 CLN3 rows are hypotheses. The findings that use them ([EC-04](FINDINGS.md#ec-04) to [EC-07](FINDINGS.md#ec-07), [EC-09](FINDINGS.md#ec-09), [EC-10](FINDINGS.md#ec-10) and [EC-14](FINDINGS.md#ec-14) to [EC-17](FINDINGS.md#ec-17)) stand only as far as the lists and tables do. The approval status of drugs in the CLN3 table was taken from general knowledge, not checked against a regulator's database.
2. **Low statistical power.** The tests have few independent units, so they can detect only large effects. The shared list's 181 drugs sit on 29 targets. In the biology-only test, 10 of the 13 NCL lists have fewer than five distinct drug targets. The 13 rankings are near copies. An outside review counted the "no better than random" results as closer to one or two independent results than to eleven.
3. **A drug-to-gene match sees only drugs with a curated direct target.** Of the 1,748 drugs, 1,172 have one. Chemical properties, indirect actions and enzyme replacements are invisible to the match.
4. **The test reads the model for body diseases and only partly for brain diseases.** Brain-matched controls passed for 2 of 6 testable gene sets, through broad drug classes.
5. **One release and one graph version.** Other releases may differ. We ran many tests, some designed after seeing results, so one small p among many deserves little weight. The CLN3 and other-NCLs checks apply no correction for the number of tests.
6. **Only ranks are published, not reasons.** Every "why" here is inference. Graph link counts describe the model's raw material, not its reasoning.
7. **Sources without full text.** The lists and tables rest on 265 papers that the drafting agents could open only as an abstract or search excerpt. 62 of them are available to us only as abstracts. The split is 0 of 24 for the CLN3 tables, 51 of 189 for the other-NCL tables and 12 of 63 for the shared list. One paper can sit on several lists, so the parts do not add up to the totals. Some rows rest on abstracts. They include CLN8 rows for four drugs (old mouse studies), cysteamine in CLN1 cells, a CLN2 retina row that reports no effect and six CLN3 links. A keyword count finds 33 of the 199 tried-drug rows naming no full text. One source of a CLN12 row has been retracted. Supplementary files and figures were read for few papers.
8. **The scores file states no license.** We do not know whether others may republish its ranks. The repository's [datasets/everycure/](datasets/everycure/README.md) folder holds the per-disease rank tables taken from it, with attribution, so the study can be checked. We will remove them if Every Cure asks. Question 4 in section 7.2 asks which license applies.
9. **Published negative results are sparse.** The tried-drug tables lean toward positive reports: 42 of the 199 rows are negative, and only 3 of the 9 pairs with human evidence.
10. **Reviews were by AI tools.** One AI tool from another model family reviewed the analysis and recomputed some numbers, not all. Several analyses were not part of that review: the typical brain ranking and the test's reach ([EC-08](FINDINGS.md#ec-08), [EC-09](FINDINGS.md#ec-09)), the graph findings ([EC-11](FINDINGS.md#ec-11), [EC-16](FINDINGS.md#ec-16), [EC-17](FINDINGS.md#ec-17)) and the data records ([EC-13](FINDINGS.md#ec-13)). The sensitivity analysis, the chemical-property analysis, the table of human evidence and the brain-matched controls were not reviewed either. Claude agents checked the text against the stored results, so those checks share the writers' model family.
11. **Blinding rests on instruction and file access.** The exposures are listed in section 2.3.

## 6. Conclusions

The model ranks the 13 Batten diseases almost identically, none has a training example, and the one approved Batten treatment ranks in the bottom quarter of its list. These findings, and the apparent errors in Every Cure's data, can be checked from Every Cure's own files.

Four further findings depend on the lists we built. Drugs that act on Batten biology get no preference, except in CLN1, where the signal is not specific to CLN1. Tried CLN3 drugs rank high, led by brain and seizure medicines, so the ranks do not show that the model knows CLN3. The graph holds about one in five of the facts we checked. Most genes on our lists have no approved drug with a recorded direct action.

## 7. Recommendations

### 7.1 Contributions offered

All of it is in this repository.

- **Tried-drug tables** ([data/tried-drugs/](data/tried-drugs/README.md)): 199 rows for 10 diseases (13 tables, 3 of them empty). Of the rows, 42 are negative, and each has the direction of the result and a source link. Rows whose papers we could obtain were checked against the full text, and the others rest on abstracts. Proposal [C2](PROPOSED-CHANGES.md#c2) offers them to Every Cure.
- **Gene lists** ([data/gene-lists/](data/gene-lists/README.md)): 14 lists, each gene with a source and an evidence label.
- **The CLN3 link set** ([data/cln3-links/](data/cln3-links/README.md)): 108 sourced links in the form of Every Cure's graph, with its identifiers, relation names and a word-for-word quote for each. Proposal [C1](PROPOSED-CHANGES.md#c1) offers the 87 that are new to the graph.
- **The gap counts** ([data/graph-gaps/](data/graph-gaps/README.md)): for each disease, which dated facts the graph holds and lacks.
- **Rank tables** ([datasets/everycure/](datasets/everycure/README.md)): the per-disease rank tables we took from the scores file.
- **Findings and proposed changes.** [FINDINGS.md](FINDINGS.md) holds the findings with their status and the negative results. [PROPOSED-CHANGES.md](PROPOSED-CHANGES.md) holds the changes we propose to Every Cure's data and documentation.

Two next steps follow: an expert revision of the gene lists, followed by a repeat of the tests (section 3.4), and re-scoring on Every Cure's side after additions like ours (question 5 of section 7.2).

<a id="questions-for-every-cure"></a>

### 7.2 Questions for Every Cure

Every Cure's documentation asks for dataset feedback as issues on its GitHub repository ([public data releases](https://docs.dev.everycure.org/releases/public_data_releases)). The questions below are written for that channel.

1. **Use of tested but unapproved evidence.** How would evidence that a drug was tested but not approved enter MATRIX? The documentation describes training on validated treatment pairs and on indications taken from regulators, with the graph as input (section 1.2). Evidence from cells, animals or a few patients fits neither a "treats" label nor, obviously, a regulator's indication. For a rare disease, almost all the evidence is of this kind. Our tried-drug tables hold 182 such rows for the Batten diseases, besides 17 on cerliponase alfa for CLN2, its approved use. Whether it belongs in the graph, in the labels with a weaker type, or nowhere is Every Cure's to say.
2. **Low ranks of approved lysosomal treatments.** Why do approved lysosomal treatments rank so low when they are not training examples? Every Cure's dataset pages do not say whether the 1,132 approved pairs that are not training examples are left out of training on purpose, for example to test the model. Would Every Cure want pairs like these among the training examples, or kept as a test set? Most approved pairs the model was not taught rank high (middle rank 230). Cerliponase alfa for CLN2 (1,335), levacetylleucine for Niemann-Pick disease type C (915) and the other approved lysosomal pairs (middle rank 811) do not (section 3.3). If those 1,132 pairs are held out on purpose, the lysosomal ones are a ready test of whether a future release has learned what an enzyme replacement therapy is.
3. **Criteria for off-label rows.** What qualifies a drug-disease pair as an off-label row, and where does tested-but-unproven evidence go? Miglustat for CLN3 disease is the worked example. Its approvals, its rows in the indications list, Norway's individual off-label approvals and the declined national assessment, with their sources, are in [proposal C3](PROPOSED-CHANGES.md#c3). Whether such a use belongs in the list is Every Cure's to decide.
4. **License of the scores file.** Which license covers it? The Hugging Face dataset states none, and a public question about it on Every Cure's repository ([issue 2327](https://github.com/everycure-org/matrix/issues/2327)) had no answer as of 13 Dec 2026. The drug list and indications list state CC BY 4.0. The graph files carry CC BY 4.0 for Every Cure's compilation, each source keeping its own license.
5. **Re-scoring with added evidence.** Would a new scoring run on Every Cure's side, after additions like ours, change the Batten rankings? That would test hypothesis 2 directly (section 4.3).

## 8. Data and code availability

[EC-01](FINDINGS.md#ec-01), [EC-02](FINDINGS.md#ec-02), [EC-03](FINDINGS.md#ec-03), [EC-12](FINDINGS.md#ec-12) and [EC-13](FINDINGS.md#ec-13) can be checked from Every Cure's own files. So can the highest PubMed number cited around the 13 NCLs and the CLN3 gene, though dating that number needs a PubMed lookup. The folder [reproduce/](reproduce/README.md) holds one script, [check_everycure_files.py](reproduce/check_everycure_files.py). It downloads Every Cure's published files at fixed versions (60 files, 6.5 GB) and recomputes the checkable findings from them. [reproduce/RESULTS.md](reproduce/RESULTS.md) records its run: all 167 values the study states from those files matched.

The datasets we built are in [data/](data/README.md), with a datasheet for each. Every Cure's per-disease rank tables are in [datasets/everycure/](datasets/everycure/README.md). The folder [analysis/](analysis/README.md) holds the code, inputs and outputs of the study, in six folders:

- `cln3-check/`, `other-ncls-check/` and `lysosomal-mechanisms-check/`, for the three parts;
- `knowledge-graph-audit/`, for the graph audit and the link set;
- `follow-up-analyses/`, for the count of approved lysosomal drugs that a drug-to-gene match cannot see;
- `strongest-evidence-ranks/`, for the table of pairs with human evidence.

Running the scripts in [analysis/](analysis/README.md) again rebuilt 47 stored output files identically. Every random test is seeded. The gene lists, tried-drug tables and full-text readings are readings by AI agents, not computations, so no command reproduces them: the lists and tables are in the data folders, and each row links its source. A script that fetches live data, such as the ChEMBL download, returns the current version, which may be newer than ours (ChEMBL 37). [tools/](tools/) holds the download scripts, and [figures/](figures/) the script that draws the figures from the stored data. Code is under the MIT license ([LICENSE](LICENSE)), our text and data under CC BY 4.0, and Every Cure's data under its own terms ([LICENSE-DATA.md](LICENSE-DATA.md)). [PROVENANCE.csv](PROVENANCE.csv) lists every other file with its checksum.

## Appendix A. Claims tested and not supported

Four tests are negative results. Each states what the data supports and names the claim it rules out. Four broader wordings of findings fail as well. Each stays on record in [FINDINGS.md](FINDINGS.md), so that nobody repeats the claim.

**Negative results.**

- **[EC-W1](FINDINGS.md#ec-w1): lysosome-repair drugs rank no lower for the NCLs than for other diseases once each target is counted once.** Drug by drug, they rank 99 places lower for the NCLs than for other lysosomal diseases and 137 places lower than for unrelated diseases. Counted once per target, the gaps (43 and 75 places) cannot be told from chance.
- **[EC-W2](FINDINGS.md#ec-w2): CLN3 shows no disease-specific lift for drugs acting on its gene list once each target is counted once.** Drug by drug, the 25 biology-only drugs rank a median 119 places better for CLN3 than for the other NCLs (p 0.016), but they act on only 7 targets. Counted once per target, the gap disappears (p 0.67).
- **[EC-W3](FINDINGS.md#ec-w3): the model does not set the NCLs apart from other brain-led lysosomal diseases.** Brain-led lysosomal diseases look the same as the NCLs. The pattern follows brain against body, and the gap that would set the NCLs apart is the one that disappears in [EC-W1](FINDINGS.md#ec-w1).
- **[EC-W4](FINDINGS.md#ec-w4): matching drugs to genes does not show that repurposing cannot reach CLN3 biology.** Gene matching sees only a drug's direct targets, so indirect actions are invisible to it. What the method does show is [EC-10](FINDINGS.md#ec-10): no approved drug has a curated mechanism on most of these genes.

**Broader wordings that fail.**

- **[EC-02](FINDINGS.md#ec-02): no NCL has a training example.** The subtype term "NCL8 northern epilepsy variant" has five. The supported statement is that none of the 13 NCL disease IDs tested has one.
- **[EC-08](FINDINGS.md#ec-08): missing training examples explain the typical brain ranking.** Parkinson and Huntington disease have examples and still follow it. The finding is a description.
- **[EC-09](FINDINGS.md#ec-09): the method is shown to work for brain diseases.** It is shown for body diseases and partly for brain diseases.
- **[EC-12](FINDINGS.md#ec-12): the model does not generalize to approved lysosomal drugs.** Approved lysosomal drugs rank unevenly, from near the top of the list to its bottom sixth.
