# Findings register: MATRIX and the Batten diseases

This register is the one home of each finding of our study of Every Cure's drug-repurposing model, MATRIX, and the 13 Batten diseases (the neuronal ceroid lipofuscinoses, or NCLs). It holds 17 findings, EC-01 to EC-17, and four negative results, EC-W1 to EC-W4: claims that the study tested and that its data do not support. Each entry states the finding, then its evidence and its status. The study as a whole is told in [`REPORT.md`](REPORT.md), and the corrections we propose to Every Cure's data are in [`PROPOSED-CHANGES.md`](PROPOSED-CHANGES.md).

## Terms used in the register

- **Rank:** a drug's position among the drugs the model scores for a disease (1,748 for each NCL). Rank 1 is the model's best guess at a treatment, and a random drug lands near 874.
- **Middle rank:** the median of a group's ranks. Half of the group ranks above it and half below.
- **Chance, and p:** each group of drugs is compared with 20,000 random groups of the same size from the same ranking. The value p is the share of random groups that rank at least as high as the real group. A p below 0.05 means luck is an unlikely explanation. "At chance" and "no better than random" mean the same thing.
- **Training example:** a drug-disease pair the model was told is a real treatment (a "known positive") or a real non-treatment (a "known negative"). Every Cure's scores file flags such rows, and they carry no rank.
- **Indications list:** Every Cure's hand-curated table of drug-disease pairs, each marked on-label (approved) or off-label (an established unapproved use).
- **Knowledge graph, link:** the network of facts the model learns from. Drugs, genes, diseases and other things are joined by links, each with its source. The graph's own word for a link is "edge".
- **Gene list:** our list of the genes involved in what goes wrong in a disease, each with a source and an evidence label ([`data/gene-lists/`](data/gene-lists/README.md)).
- **Drug target:** the protein a drug acts on, as recorded in ChEMBL 37, a curated public drug database. Drugs that share a target rank alike, so some tests count each target once.
- **Tried-drug table:** our table of approved drugs tested in a disease's cells, animals or patients, one row per study, with negative results included ([`data/tried-drugs/`](data/tried-drugs/README.md)).

## Data, review and the limit on gene-list tests

**Data.** The findings rest on Every Cure's [scores file](https://huggingface.co/datasets/everycure/matrix-scores) (release of 9 Nov 2026). It ranks 1,748 drugs for each NCL, 1,557 of them flagged approved in the US. Diseases with training examples rank fewer drugs, down to 1,561 for the generic epilepsy term. The findings also use Every Cure's [knowledge graph](https://huggingface.co/datasets/everycure/kg-edges) (v0.15.0, released with the scores), its drug list (13 Oct 2026 release), its [indications list](https://huggingface.co/datasets/everycure/indications-list) (30 Jun 2026 release) and the drug targets recorded in ChEMBL 37. All four Every Cure datasets were still current on 13 Dec 2026, the version date of this register. The graph's data files are those of the 9 Nov 2026 release; the commits since that release changed only its README and license file. Every number in the entries matches the stored outputs of the analysis.

**Two grades of evidence.** EC-01, EC-02, EC-03 and EC-13, and the dating of the graph's literature in EC-16, rest on Every Cure's files alone. One script, [`reproduce/check_everycure_files.py`](reproduce/check_everycure_files.py), recomputes them ([`reproduce/RESULTS.md`](reproduce/RESULTS.md)). The other findings also use the gene lists and tried-drug tables that we built from the published literature.

**Review.** An AI tool from another model family (Gemini 4 Neon, run through Antigravity) reviewed an anonymized copy of the analysis. The review covered all three parts, including the per-target tests. It could run code, and it recomputed a sample of the numbers. "Yes" in the index's review column means the finding was within that review's scope and was not faulted; "Partly" means that part of the entry lay outside that scope. No disease expert and nobody at Every Cure has reviewed the work, including the gene lists and tried-drug tables. The report's Methods section names every AI tool used.

**Limit on gene-list tests.** Few distinct drug targets carry the drugs matched to a gene list (29 for the shared lysosomal list), so these tests detect only large effects. "At chance" means that no large effect was seen.

## Findings index

| ID | Finding | Rests on | Outside review | Status |
|---|---|---|---|---|
| [EC-01](#ec-01) | The model ranks drugs for the NCLs by symptoms, not by cause | Every Cure's files | Yes | Stands |
| [EC-02](#ec-02) | None of the 13 gene-defined NCLs has a training example | Every Cure's files | Yes | Stands |
| [EC-03](#ec-03) | The one approved NCL treatment ranks in the bottom quarter for its own disease (1,335 of 1,748) | Every Cure's files | Partly | Stands |
| [EC-04](#ec-04) | Drugs aimed at the pathways around each NCL gene rank at chance in 10 of the 11 NCLs that can be tested | Our gene lists | Yes | Stands |
| [EC-05](#ec-05) | Drugs acting on general lysosome-repair genes rank at chance for the NCLs | Our gene lists | Yes | Stands |
| [EC-06](#ec-06) | The same lysosome-repair targets rank better than chance for body-led diseases, not brain-led ones | Our gene lists | Yes | Stands |
| [EC-07](#ec-07) | Drugs tried in CLN3 rank high, but no higher for CLN3 than for unrelated diseases | Our tried-drug tables | Partly | Stands |
| [EC-08](#ec-08) | Each NCL ranking follows the model's typical brain-disease ranking | Every Cure's files | No | Stands |
| [EC-09](#ec-09) | The test reads the model for body diseases and only partly for brain diseases | Every Cure's files, ChEMBL | No | Stands |
| [EC-10](#ec-10) | Most genes on the NCL lists have no approved drug with a curated mechanism | Our gene lists | Yes | Stands |
| [EC-11](#ec-11) | The graph links the NCLs to each other's genes and to symptoms | Every Cure's files, our gene lists | No | Stands |
| [EC-12](#ec-12) | Approved lysosomal drugs that are not training examples rank unevenly for their own disease | Every Cure's files | Partly | Stands |
| [EC-13](#ec-13) | Several records in Every Cure's data look like errors | Every Cure's files | No | Open |
| [EC-14](#ec-14) | The hits of one CLN3 cell screen share a chemical property that a gene list cannot represent | ChEMBL structures, published screens | No | Open |
| [EC-15](#ec-15) | Drugs with human evidence in an NCL get no consistent placement: nine pairs rank from 53 to 1,335 | Our tried-drug tables | No | Open |
| [EC-16](#ec-16) | The graph holds about one in five of the checkable, dated NCL facts (53 of 238), and fewest recent ones | Our gene lists, Every Cure's files | No | Stands |
| [EC-17](#ec-17) | A curated set of 108 CLN3 links, 87 of them new to the graph | Published literature | No | Open |
| [EC-W1](#ec-w1) | Lysosome-repair drugs rank no lower for the NCLs than for other diseases once each target is counted once | Our gene lists | Yes | Negative result |
| [EC-W2](#ec-w2) | CLN3 shows no disease-specific lift for drugs acting on its gene list once each target is counted once | Our gene lists | Yes | Negative result |
| [EC-W3](#ec-w3) | The model does not set the NCLs apart from other brain-led lysosomal diseases | Our gene lists | Yes | Negative result |
| [EC-W4](#ec-w4) | Matching drugs to genes does not show that repurposing cannot reach CLN3 biology | Our gene lists | Yes | Negative result |

## Findings

<a id="ec-01"></a>

### EC-01. Ranking similarity: the model ranks drugs for the NCLs by symptoms, not by cause

The model's drug rankings for the 13 NCLs follow their shared symptoms, seizures and brain decline, rather than their causes. Similar rankings alone would be expected of diseases that share downstream biology; what shows the model is reading symptoms is which other diseases the NCL rankings resemble. They are as close to the ranking for Dravet syndrome, a genetic epilepsy with no lysosomal cause, as to each other. The median rank correlation is 0.78 with Dravet syndrome and 0.79 between NCLs (range 0.71 to 0.85 over the 78 pairs; Spearman, where 1 means the same order and 0 unrelated). Among lysosomal diseases, closeness follows the brain. Niemann-Pick disease type C1, which affects the brain, scores 0.73. Pompe disease (0.56), Fabry disease (0.50) and Gaucher disease type 1 (0.22), which affect the body, score lower, and Gaucher type 1 scores below asthma (0.37). The top of every NCL list is seizure, psychiatric, Parkinson-type and dementia medicines.

The model also fails to separate the NCLs where the right answer is known. Cerliponase alfa replaces the enzyme missing in CLN2 and is approved only for CLN2, yet the model ranks it higher for CLN3 (812) than for CLN2 (1,335; [EC-03](#ec-03)).

- **Evidence:** part 3 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md); all pairwise values in [`analysis/other-ncls-check/out/cross_ncl.json`](analysis/other-ncls-check/out/cross_ncl.json); the rank tables in [`datasets/everycure/`](datasets/everycure/README.md).
- **Status:** Stands.

<a id="ec-02"></a>

### EC-02. Training data: none of the 13 gene-defined NCLs has a training example

The model was never given a confirmed treatment or a confirmed non-treatment for any of the 13 gene-defined NCLs. The count covers every row of the scores file, not a sample: 63,454 of its 39,508,102 rows are training examples, and none belongs to these 13 disease identifiers. Of the 22 NCL-related disease terms that have scores, 21 have no training example.

The exception is the subtype term "NCL8 northern epilepsy variant" (`MONDO:0012391`; MONDO is the disease classification whose identifiers Every Cure uses). It has 1 known positive (primidone) and 4 known negatives (bethanechol, clozapine, mefloquine, metoclopramide). For comparison, type 2 diabetes has 110 training examples (89 positive, 21 negative; 50 of them for drugs on the 1,748-drug list). The generic epilepsy term has 303 (27 positive, 276 negative; 187 on the list), Gaucher disease type 1 has 4 and Fabry disease 2.

- **Evidence:** part 1 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md). The flags are the columns `is_known_positive` and `is_known_negative` of Every Cure's scores file.
- **Status:** Stands.

<a id="ec-03"></a>

### EC-03. Approved CLN2 treatment: cerliponase alfa ranks in the bottom quarter for its own disease (1,335 of 1,748)

The model places the only approved treatment for any NCL near the bottom of its list for that disease, and approval without a training example does not explain it. Cerliponase alfa, the enzyme replacement approved for CLN2 disease, ranks 1,335 of 1,748 for CLN2. The scores file flags the pair as on-label in Every Cure's indications list, and it is not a training example.

Approval without a training example is common: 1,132 pairs that the indications list marks on-label are scored without being training examples (whether on purpose is [question 2 for Every Cure](REPORT.md#questions-for-every-cure)). What sets cerliponase alfa apart is its rank. Most of the 1,132 pairs rank high (middle rank 230 of 1,748; 392 in the top 100), and only 44 (4%) rank as low as 1,335.

Levacetylleucine, approved for Niemann-Pick disease type C in September 2024 ([FDA announcement](https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treat-niemann-pick-disease-type-c)), is in the same position. It is on-label in the indications list and is not a training example. It ranks 915 of 1,744 for the type C term (`MONDO:0018982`), lower than 86% of the 1,132 pairs (153 rank as low), and 1,312 of 1,748 for type C1. The graph links the drug to the type C term once, by a text-mined "associated with" link, and has no link from it to type C1. As a group, the 19 approved pairs among the 1,132 that treat a lysosomal storage disease rank lower than the rest (middle rank 811).

- **Evidence:** parts 2 and 5 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md); the 25 on-label lysosomal pairs in [`proposed-changes/approved_lysosomal_pairs.csv`](proposed-changes/approved_lysosomal_pairs.csv); the CLN2 and Niemann-Pick C1 rank tables in [`datasets/everycure/`](datasets/everycure/README.md). That folder's README explains why the `labels` column of the stored CLN2 table does not show the on-label flag. No table is stored for the parent type C term.
- **Status:** Stands.

<a id="ec-04"></a>

### EC-04. NCL biology: drugs aimed at the pathways around each NCL gene rank at chance in 10 of the 11 NCLs that can be tested

Drugs aimed at the pathways around each NCL gene rank where random drugs would. Apart from cerliponase alfa, which replaces the missing CLN2 enzyme and has no gene target in ChEMBL ([EC-03](#ec-03)), no approved drug acts on an NCL gene itself. The test therefore uses the other genes on each disease's list and the approved drugs, made for other diseases, that act on them. For CLN3 these are 25 drugs on 8 genes: mTOR inhibitors (the signaling that controls how lysosomes are built), TNF and interleukin blockers (inflammation) and c-Abl inhibitors (cell-death signaling). Drugs that share a target are scattered across the whole list. The three mTOR inhibitors rank 99 (everolimus), 477 (sirolimus) and 1,203 (temsirolimus). The TNF blockers run from 321 (etanercept) to 1,395 (golimumab). This holds in the biology-only view, which leaves out "drug-informed" genes, those listed only because a drug acting on them was tried in the disease. For CLN3, the 25 biology-only drugs have a middle rank of 927 of 1,748 (p 0.62). Counted once per target, all three CLN3 views are at chance (p 0.54, 0.75 and 0.68). CLN4 and CLN6 have one biology-only drug each, too few to test.

CLN1 is the one exception, and its signal is not specific to CLN1. Its 48 biology-only drugs rank far higher than random (middle rank 116, p below 0.0001), carried by two dopamine receptors (DRD2 and DRD4) whose drugs top every NCL list. Against its sibling NCLs, these drugs gain only 3.5 places for CLN1 (p 0.40). In the full-list view, CLN4 (3 drugs, middle rank 148, p 0.02) and CLN12 (75 drugs, middle rank 124, p below 0.0001) also beat chance, both through drug-informed genes. Counted once per target, CLN12's full list is at chance (8 targets, p 0.15).

- **Evidence:** [`analysis/cln3-check/out/rank_tests.json`](analysis/cln3-check/out/rank_tests.json); the per-target CLN3 views in [`analysis/lysosomal-mechanisms-check/out/ncl_views_per_target.csv`](analysis/lysosomal-mechanisms-check/out/ncl_views_per_target.csv); [`analysis/other-ncls-check/out/cross_ncl.json`](analysis/other-ncls-check/out/cross_ncl.json) (the CLN1 comparison is `specificity_view_b`) and the per-disease results in [`analysis/other-ncls-check/diseases/`](analysis/other-ncls-check/diseases/); the lists in [`data/gene-lists/`](data/gene-lists/README.md).
- **Status:** Stands, within the limit on gene-list tests.

<a id="ec-05"></a>

### EC-05. Lysosome repair: drugs acting on general lysosome-repair genes rank at chance for the NCLs

Drugs that act on general lysosome-repair mechanisms get no preference for the NCLs, in every version of the test. The test uses one shared list of 84 genes. It matches 181 drugs, which sit on only 29 distinct targets. Counted once per target, the listed targets rank no better for the NCLs than a typical target does (middle position 893, against 986; p 0.50).

- **Evidence:** [`analysis/lysosomal-mechanisms-check/out/cluster_tests.csv`](analysis/lysosomal-mechanisms-check/out/cluster_tests.csv) and [`lysosomal_tests.json`](analysis/lysosomal-mechanisms-check/out/lysosomal_tests.json) in the same folder; the list in [`data/gene-lists/`](data/gene-lists/README.md).
- **Status:** Stands, within the limit on gene-list tests.

<a id="ec-06"></a>

### EC-06. Body against brain: the same lysosome-repair targets rank better than chance for body-led diseases, not brain-led ones

The model's preference for lysosome-repair targets follows whether a disease mainly damages the body or the brain, not whether it is lysosomal. A body-led disease is one whose main damage is outside the brain. Counted once per target, the targets rank better than chance for body-led lysosomal diseases such as Gaucher disease type 1 and Fabry disease (7 diseases, middle position 635 against a typical 926, p 0.008). They rank as well for body diseases with no lysosomal cause, such as asthma, type 2 diabetes and rheumatoid arthritis (5 diseases, 579 against 914, p 0.003). They rank no better than chance for brain-led lysosomal diseases (6 diseases, 761 against 933, p 0.12) or brain controls (4 diseases, 867 against 1,057, p 0.35).

- **Evidence:** [`analysis/lysosomal-mechanisms-check/out/cluster_tests.csv`](analysis/lysosomal-mechanisms-check/out/cluster_tests.csv) and [`cluster_contrasts.csv`](analysis/lysosomal-mechanisms-check/out/cluster_contrasts.csv) in the same folder.
- **Status:** Stands.

<a id="ec-07"></a>

### EC-07. Drugs tried in CLN3: they rank high, but no higher for CLN3 than for unrelated diseases

The model ranks the drugs already tried in CLN3 models or patients far above random drugs for CLN3, but not because of CLN3. The 40 tried drugs it scores have a middle rank of 347.5 of 1,748, against about 874 for random drugs (p 0.00005 in 20,000 draws). The result holds with each drug class counted once (28 classes, middle rank 334.5, p 0.0001). But the model ranks the same 40 drugs just as high for almost every disease. Across the 44 diseases with published rankings, their middle rank runs from 223 to 581.5, always far above random drugs. CLN3 comes 17th: the drugs rank higher for Alzheimer disease (223), Fabry disease (254) and multiple sclerosis (289), and about as high for type 2 diabetes (342.5) and hypertension (352). These are well-studied, widely used medicines (seizure, brain and steroid medicines lead the CLN3 list), and the model ranks such drugs high for any disease. The CLN3 tried-drug table holds 47 drugs or combinations in 67 study rows, 8 of them reporting no effect.

- **Evidence:** [`analysis/cln3-check/out/rank_tests.json`](analysis/cln3-check/out/rank_tests.json) (`cln3_tested_drugs`); the 44-disease comparison in [`analysis/cln3-check/out/tried_drugs_across_diseases.csv`](analysis/cln3-check/out/tried_drugs_across_diseases.csv); the class count in [`analysis/lysosomal-mechanisms-check/out/tried_drug_classes.json`](analysis/lysosomal-mechanisms-check/out/tried_drug_classes.json); the table in [`data/tried-drugs/`](data/tried-drugs/README.md).
- **Status:** Stands.

<a id="ec-08"></a>

### EC-08. Typical brain ranking: each NCL ranking follows the model's typical brain-disease ranking

Each NCL's ranking closely follows the model's typical ranking for brain diseases with no lysosomal cause. That typical ranking orders the drugs by their middle rank across eight brain diseases: Alzheimer, Huntington and Parkinson disease, Dravet and Rett syndrome, epilepsy, multiple sclerosis and spinal muscular atrophy type 2. The NCL rankings follow it as closely as the rankings of Rett syndrome and Parkinson disease do (rank correlation 0.74 to 0.85 for the NCLs, against 0.84 for Rett syndrome and 0.83 for Parkinson disease).

The cause is open. Missing training examples do not explain it on their own, because Parkinson and Huntington disease have training examples and still follow the typical ranking. Missing training examples and thin lysosomal links in the graph cannot be separated from public outputs.

- **Evidence:** [`analysis/lysosomal-mechanisms-check/out/generic_ranking.csv`](analysis/lysosomal-mechanisms-check/out/generic_ranking.csv).
- **Status:** Stands as a description. Open: its cause.

<a id="ec-09"></a>

### EC-09. Method control: the test reads the model for body diseases and only partly for brain diseases

The test reads the model well for common body diseases and poorly for brain diseases, so "at chance" is weaker evidence for a brain disease. Drugs that share a target with a disease's training-example treatments rank near the top for hypertension, type 2 diabetes, rheumatoid arthritis and asthma (positions 139 to 291 of 1,748, p 0.0001 to 0.0007). For brain diseases the test barely separates one disease from another. Huntington and Parkinson disease pass against other brain diseases, but their targets also rank far above chance for the NCLs (264 and 295, against a typical 986). Alzheimer disease, multiple sclerosis and epilepsy show no specific signal.

- **Evidence:** [`analysis/lysosomal-mechanisms-check/out/method_controls.csv`](analysis/lysosomal-mechanisms-check/out/method_controls.csv).
- **Status:** Stands.

<a id="ec-10"></a>

### EC-10. Drug coverage: most genes on the NCL lists have no approved drug with a curated mechanism

Most NCL biology has no approved drug acting on it directly, so a test that matches drugs to genes has nothing to match there. No drug on Every Cure's drug list has a curated mechanism on 26 of the 49 genes on the CLN3 list. The same holds for 139 of the 186 distinct genes on the 12 other NCL lists (75%), and for 48 of the 84 lysosome-repair genes. Lysosomal treatments show the same gap: of 25 drugs that ChEMBL lists as approved for a lysosomal storage disease, 22 have no gene target. This is a limit of matching drugs to genes, since a drug can act indirectly (see [EC-W4](#ec-w4)).

- **Evidence:** the `matched_drugs.csv` files in [`analysis/cln3-check/out/`](analysis/cln3-check/out/) and [`analysis/lysosomal-mechanisms-check/out/`](analysis/lysosomal-mechanisms-check/out/), and the per-disease folders of [`analysis/other-ncls-check/diseases/`](analysis/other-ncls-check/diseases/); the 25 lysosomal drugs in [`analysis/follow-up-analyses/out/untargeted_lsd_drugs.csv`](analysis/follow-up-analyses/out/untargeted_lsd_drugs.csv); the lists in [`data/gene-lists/`](data/gene-lists/README.md).
- **Status:** Stands.

<a id="ec-11"></a>

### EC-11. Graph structure: the graph links the NCLs to each other's genes and to symptoms

The graph describes the 13 NCLs in much the same way, which fits their near-identical rankings (EC-01). In the knowledge graph, 11 of the 13 NCL diseases are linked directly to all 13 NCL genes rather than mainly to their own. Many of each disease's direct links go to symptoms and clinical features (42% to 66%). The graph links CLN3 disease to 9 of the 49 genes on our CLN3 list.

- **Evidence:** [`analysis/cln3-check/out/kg_links.json`](analysis/cln3-check/out/kg_links.json) and [`analysis/lysosomal-mechanisms-check/out/kg_audit.csv`](analysis/lysosomal-mechanisms-check/out/kg_audit.csv).
- **Status:** Stands as a description of the graph release v0.15.0.

<a id="ec-12"></a>

### EC-12. Approved lysosomal drugs: those that are not training examples rank unevenly for their own disease

Approved lysosomal drugs that are not training examples rank anywhere from near the top of their disease's list to its bottom sixth. Ranks are among 1,744 to 1,748 drugs, depending on the disease, and a random drug sits near 874. The Gaucher disease type 1 drugs rank high: miglustat 58, imiglucerase 269, eliglustat 271. The Pompe enzyme replacements run from mid-list to the bottom fifth (764 to 1,433). Pegunigalsidase alfa is mid-list for Fabry disease (876). The two Niemann-Pick type C drugs rank low for type C1 (arimoclomol 1,512, levacetylleucine 1,312) and mid-list for the type C term that the indications list uses (811 and 915). The FDA approved both in September 2024 ([arimoclomol](https://www.fda.gov/news-events/press-announcements/fda-approves-first-treatment-niemann-pick-disease-type-c), [levacetylleucine](https://www.fda.gov/news-events/press-announcements/fda-approves-new-drug-treat-niemann-pick-disease-type-c)).

- **Evidence:** part 2 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md); [`proposed-changes/approved_lysosomal_pairs.csv`](proposed-changes/approved_lysosomal_pairs.csv); the Gaucher type 1, Pompe, Fabry and Niemann-Pick C1 rank tables in [`datasets/everycure/`](datasets/everycure/README.md).
- **Status:** Stands.

<a id="ec-13"></a>

### EC-13. Data records: several records in Every Cure's data look like errors

Several of Every Cure's records look wrong: false treatment links ([A1](PROPOSED-CHANGES.md#a1)), wrong training examples ([A2](PROPOSED-CHANGES.md#a2)), misstated approvals ([A3](PROPOSED-CHANGES.md#a3), [A4](PROPOSED-CHANGES.md#a4)) and listed uses taught as non-treatments ([B1](PROPOSED-CHANGES.md#b1)). Each can be checked in Every Cure's own files, and [`PROPOSED-CHANGES.md`](PROPOSED-CHANGES.md) gives its identifiers and the change proposed.

- **Evidence:** parts 2 and 4 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md).
- **Status:** Open: Every Cure's confirmation.

<a id="ec-14"></a>

### EC-14. Chemical property: the hits of one CLN3 cell screen share a property that a gene list cannot represent

Part of what a CLN3 cell screen detects is a chemical property, not a gene target. The approved-drug hits of the screen in [Soldati 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8495452/) are enriched for fat-soluble basic amines, drugs that collect inside lysosomes (5 of 8 scored hits, 63%, against 19% of other drugs; p 0.008). This is the property its authors propose as the mechanism. The hits of an older screen, [Petcherski 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6953052/), do not show it (2 of 6, p 0.31). Clomiphene has no structure in ChEMBL under its mapped record; entered by hand, it makes 3 of 7 (p 0.13).

The model does not treat the property as special to CLN3. It ranks the 265 drugs with this property slightly better than other drugs for CLN3 (middle rank 727, against 776; p 0.001). It ranks them just as well for eight other brain diseases, so the CLN3 difference is one percentile point (p 0.24).

- **Evidence:** [`analysis/cln3-check/out/lipophilic_amines.csv`](analysis/cln3-check/out/lipophilic_amines.csv) and [`lipophilic_amines.json`](analysis/cln3-check/out/lipophilic_amines.json) in the same folder.
- **Status:** Open. The analysis is exploratory and was designed after ranks were seen. The numbers are small, the rule uses structure only, without pKa (a measure of how basic a molecule is), and the comparison group is the drug list, not the screens' own libraries.

<a id="ec-15"></a>

### EC-15. Human evidence: drugs with human evidence in an NCL get no consistent placement, nine pairs ranking from 53 to 1,335

The model gives the nine scored drug-disease pairs with human trial or case-series evidence in an NCL no consistent placement. Their ranks run from 53 to 1,335 of 1,748 (median 530; a random drug sits near 874), and the three negative samples among them sit inside that range ([Table 5 in the report](REPORT.md#table-5)).

- **Evidence:** [`analysis/strongest-evidence-ranks/out/strongest_evidence_ranks.csv`](analysis/strongest-evidence-ranks/out/strongest_evidence_ranks.csv): 26 evidence rows with their sources, and the script beside it.
- **Status:** Open. No test was run on the nine pairs.

<a id="ec-16"></a>

### EC-16. Graph coverage: the graph holds about one in five of the checkable, dated NCL facts (53 of 238), and fewest recent ones

Every Cure's knowledge graph lacks most of the NCL facts we checked, and recent research most of all. The 240 dated facts were assembled from the NCL literature, and 238 can be checked. The graph holds 53 of them (22%). It lacks 63 of the 71 facts from papers of 2022 or later (89%). For CLN3 it lacks 20 of 26. It holds all 13 disease-gene facts but only 40 of 223 pathway-gene facts. A fact counts as held when any link joins its two things, in either direction and with any relation, so this measures presence, not correctness.

The count depends on our lists: 223 of the 240 facts come from our gene lists.

The graph's cited literature appears to stop in mid-2024. The links of 31 lysosomal disease entries and the CLN3 gene were read: the 13 NCLs, 17 other lysosomal diseases and a parent Gaucher entry. The newest paper cited on any of them appeared in June 2024 and is unrelated to these diseases ([DOI](https://doi.org/10.3389/fonc.2024.1320220)). This is an inference from the highest PubMed numbers cited on the links, not a statement by the graph.

- **Evidence:** fact by fact in [`data/graph-gaps/`](data/graph-gaps/README.md); the totals in [`analysis/knowledge-graph-audit/out/gap_summary.json`](analysis/knowledge-graph-audit/out/gap_summary.json); the highest PubMed number per node in part 6 of [`reproduce/RESULTS.md`](reproduce/RESULTS.md).
- **Status:** Stands as a description of the graph release v0.15.0.

<a id="ec-17"></a>

### EC-17. CLN3 link set: a curated set of 108 CLN3 links, 87 of them new to the graph

We offer 108 sourced links about CLN3 in the format of Every Cure's graph, and 87 of them join pairs of things the graph does not connect. They come from 47 sources (46 papers and one trial-registry record). A script finds each link's quote word for word in its source. Of the 108, 63 are drug links (46 drugs), labeled "tested" and never "treats"; 5 are context links on related lysosomal enzymes. Six links rest on an abstract only and one on a dissertation.

- **Evidence:** the links, with every column explained, in [`data/cln3-links/`](data/cln3-links/README.md); the build script and its outputs in [`analysis/knowledge-graph-audit/`](analysis/knowledge-graph-audit/).
- **Status:** Open: Every Cure's view on taking the links in.

## Negative results

The study tested four claims that its data do not support. Each heading below states the negative result that the data do support, so that nobody draws the unsupported claim from the same data.

<a id="ec-w1"></a>

### EC-W1. Lysosome-repair drugs rank no lower for the NCLs than for other diseases once each target is counted once

Counted drug by drug, lysosome-repair drugs rank 99 places lower for the NCLs than for other lysosomal diseases, and 137 places lower than for unrelated diseases. But drugs that share a target rank alike (31 asthma and heart drugs act on one receptor). With each target counted once, the gaps shrink to 43 and 75 places and cannot be told from chance. The NCLs rank 26 to 104 places lower than any other disease group (p 0.10 to 0.60).

- **Evidence:** [`analysis/lysosomal-mechanisms-check/out/cluster_contrasts.csv`](analysis/lysosomal-mechanisms-check/out/cluster_contrasts.csv) and [`drug_level_medians.csv`](analysis/lysosomal-mechanisms-check/out/drug_level_medians.csv) in the same folder.
- **Status:** Negative result.

<a id="ec-w2"></a>

### EC-W2. CLN3 shows no disease-specific lift for drugs acting on its gene list once each target is counted once

Counted drug by drug, the 25 biology-only CLN3 drugs rank a median 119 places better for CLN3 than for the other NCLs (p 0.016). They act on only 7 distinct targets, and with each target counted once the gap disappears (p 0.67).

- **Evidence:** the drug-by-drug comparison in [`analysis/other-ncls-check/out/cross_ncl.json`](analysis/other-ncls-check/out/cross_ncl.json) (`specificity_view_b`); the per-target comparison in [`analysis/lysosomal-mechanisms-check/out/ncl_views_per_target.csv`](analysis/lysosomal-mechanisms-check/out/ncl_views_per_target.csv) (column `p_specific`).
- **Status:** Negative result.

<a id="ec-w3"></a>

### EC-W3. The model does not set the NCLs apart from other brain-led lysosomal diseases

The claim that the NCLs do not look lysosomal to the model is not supported. Brain-led lysosomal diseases look the same as the NCLs ([EC-05](#ec-05), [EC-06](#ec-06)), and the gap that would set the NCLs apart is the one that disappears in [EC-W1](#ec-w1).

- **Evidence:** as for EC-05 and EC-06.
- **Status:** Negative result.

<a id="ec-w4"></a>

### EC-W4. Matching drugs to genes does not show that repurposing cannot reach CLN3 biology

A claim that repurposing cannot reach the core of CLN3 biology is too strong for this method. Matching drugs to genes sees only direct targets, so a drug that acts indirectly is invisible to it, and some mechanism classes are outside the gene lists. [EC-10](#ec-10) states what the method does show: no approved drug has a curated mechanism on most of these genes.

- **Evidence:** as for EC-10.
- **Status:** Negative result.

## Further analyses: brain-matched controls and Gaucher graph links

**Brain-matched pathway controls.** Under a rule fixed before they were run, pathway controls matched to brain diseases came out partial. Multiple sclerosis passes on its genetic gene set and Parkinson disease on its pathway set; Alzheimer disease and epilepsy do not ([`analysis/lysosomal-mechanisms-check/out/brain_controls.csv`](analysis/lysosomal-mechanisms-check/out/brain_controls.csv)).

**Graph links of Gaucher disease types 1 and 3.** Gaucher disease type 1 has about as many graph links as type 3: 539 links to 28 genes, against 529 links to 41 genes ([`analysis/lysosomal-mechanisms-check/out/kg_audit.csv`](analysis/lysosomal-mechanisms-check/out/kg_audit.csv)).
