# Analysis code, inputs and outputs

This folder holds the code, the inputs and the outputs of our study of Every Cure's drug-repurposing model, MATRIX, on the 13 Batten diseases (the neuronal ceroid lipofuscinoses, or NCLs). Every number in [`../REPORT.md`](../REPORT.md) and [`../FINDINGS.md`](../FINDINGS.md) comes from a file here or in [`../reproduce/`](../reproduce/README.md). This page says what each folder answers, what each script writes, and the order to run them in. Terms the outputs use are defined in the [glossary](#glossary) at the end.

## Study design

MATRIX gives each of about 1,750 drugs, most of them approved, a **rank** for every disease, and rank 1 is its best guess at a treatment. The study asks one question many times: do the drugs that act on a disease's biology, or the drugs already tried in it, rank higher than random drugs? For each disease it uses a **gene list** (the genes involved in what goes wrong) and a **tried-drug table** (approved drugs already tested in that disease). It joins them to the drugs' targets in ChEMBL, a public database of drug mechanisms, and compares the joined drugs' ranks with random groups of drugs.

| Folder | Question it answers |
|---|---|
| [`cln3-check/`](#cln3-check) | Does the model rank drugs that act on CLN3 biology, or drugs already tried in CLN3, higher than chance? |
| [`other-ncls-check/`](#other-ncls-check) | Does the same hold for the 12 other NCLs, and are the 13 NCL rankings different from each other? |
| [`lysosomal-mechanisms-check/`](#lysosomal-mechanisms-check) | Do drugs acting on general lysosome-repair mechanisms rank higher for the NCLs than for other diseases? |
| [`knowledge-graph-audit/`](#knowledge-graph-audit) | How many dated NCL facts does Every Cure's knowledge graph hold, and which sourced CLN3 links could it add? |
| [`follow-up-analyses/`](#follow-up-analyses) | How many approved lysosomal-disease drugs can a drug-to-gene join see at all? |
| [`strongest-evidence-ranks/`](#strongest-evidence-ranks) | Where does the model rank the drugs with human trial or case-series evidence in an NCL? |

The four datasets built for the study are combined, with datasheets, in [`../data/`](../data/README.md). Every Cure's rank tables and the third-party downloads are described in [`../datasets/`](../datasets/README.md).

<a id="cln3-check"></a>

## CLN3 check: `cln3-check/`

**Question.** Does the model rank approved drugs that act on CLN3 biology, or approved drugs already tried in CLN3 cells, animals or patients, higher than random drugs? This folder sets the method that the next two folders reuse. Findings [EC-04](../FINDINGS.md#ec-04), [EC-07](../FINDINGS.md#ec-07), [EC-10](../FINDINGS.md#ec-10) and [EC-14](../FINDINGS.md#ec-14) rest on it.

**Inputs in `data/`.** `pathway_gene_sets.csv` (the CLN3 gene list, 49 genes), `drug_evidence.csv` (the CLN3 tried-drug table) and `drug_gene_map.csv` (each Every Cure drug with the human genes its ChEMBL mechanisms act on). The CLN3 rank table is read from `datasets/everycure/`.

| Script | What it does | Writes |
|---|---|---|
| `fetch_chembl.py` | Downloads ChEMBL's curated drug mechanisms, approved molecules and target genes (about 5 minutes; network) | `data/chembl/*.json` (not stored in this repository) |
| `map_drugs_to_genes.py` | Matches every drug in Every Cure's drug list to ChEMBL by name and lists the human genes it acts on | `data/drug_gene_map.csv` |
| `build_matched_drugs.py` | Joins the gene list, the drug-to-gene map, the tried-drug table and the CLN3 ranks | `out/matched_drugs.csv`, `out/summary.json` |
| `rank_tests.py` | Random-group test of each group's median rank (20,000 draws, seed 20261126) | `out/rank_tests.json` |
| `tried_drugs_across_diseases.py` | The middle rank of the drugs tried in CLN3 in every published disease ranking (44 diseases), to see whether they rank high for CLN3 in particular | `out/tried_drugs_across_diseases.csv`, `out/tried_drugs_across_diseases.json` |
| `full_text_sensitivity.py` | Sensitivity tests: the tried-drug result on subsets of the table (for example only drugs with an improved result, or the hits of one published drug screen), and view B with the gene ABL1 counted as drug-informed | `out/full_text_sensitivity.json` |
| `lipophilic_amines.py` | Exploratory: whether the drugs that worked in two CLN3 drug screens share one chemical property (fat-soluble with a basic amine), and how the model ranks drugs with it. Needs RDKit | `out/lipophilic_amines.csv`, `out/lipophilic_amines.json` |

**Key outputs.** [`out/matched_drugs.csv`](cln3-check/out/matched_drugs.csv) has one row per drug that hits a listed gene or has CLN3 evidence, with its rank and the views it belongs to. [`out/summary.json`](cln3-check/out/summary.json) holds the counts and median ranks of views A, B and C. [`out/rank_tests.json`](cln3-check/out/rank_tests.json) holds the random-group tests. `out/kg_links.json` lists CLN3's direct links in Every Cure's knowledge graph; `kg_links.py` in `other-ncls-check/scripts/` writes it.

**Order.** `fetch_chembl.py` and `map_drugs_to_genes.py` are needed only to rebuild the stored drug-to-gene map. From the stored inputs, run `build_matched_drugs.py`, then `rank_tests.py`, `tried_drugs_across_diseases.py` and `full_text_sensitivity.py`. `lipophilic_amines.py` stands alone.

<a id="other-ncls-check"></a>

## Other-NCLs check: `other-ncls-check/`

**Question.** Does the CLN3 method give the same answer for the 12 other NCLs with a known gene (CLN1, CLN2, CLN4 to CLN8, CLN10 to CLN14)? How alike are the 13 NCL rankings, and does a disease's own biology rank better for it than for its sibling NCLs? Findings [EC-01](../FINDINGS.md#ec-01), [EC-04](../FINDINGS.md#ec-04) and [EC-11](../FINDINGS.md#ec-11) rest on it.

**Inputs.** One folder per disease, `diseases/<cln>/data/`, with that disease's `pathway_gene_sets.csv` and `drug_evidence.csv`. The drug-to-gene map is the one in `cln3-check/data/`, read only. The rank tables are read from `datasets/everycure/`.

| Script | What it does | Writes |
|---|---|---|
| `build_disease.py <cln> <rank table>` | The CLN3 method for one disease: joins its gene list, tried-drug table and ranks, and runs the random-group tests | `diseases/<cln>/out/matched_drugs.csv`, `summary.json`, `rank_tests.json` |
| `cross_ncl.py` | Similarity of every pair of rankings (Spearman correlation and top-50 overlap), the specificity test, and the rank of each drug the rank tables flag as a known use | `out/cross_ncl.json` |
| `summarize.py` | One table across all 13 diseases, with CLN3 read from `cln3-check/` for comparison | `out/cross_disease_table.csv` |
| `kg_links.py <label> <MONDO:id> <gene list> <out.json>` | Pulls every direct link of one disease in Every Cure's knowledge graph and says which listed genes are linked (network) | `diseases/<cln>/out/kg_links.json` and the raw pull in `datasets/everycure/` |

**Key outputs.** [`out/cross_disease_table.csv`](other-ncls-check/out/cross_disease_table.csv) has one row per disease: list size, genes without a drug, and the median rank and test result of each view. [`out/cross_ncl.json`](other-ncls-check/out/cross_ncl.json) holds the similarity matrix and the specificity tests. Each `diseases/<cln>/out/` folder holds the same files as `cln3-check/out/`.

**Order.** Run `build_disease.py` once for each of the 12 diseases, for example `python3 build_disease.py cln2 ../../../datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_CLN2_MONDO-0008769.csv`. Then run `cross_ncl.py`, then `summarize.py`. `kg_links.py` is independent of the others and needs network access.

<a id="lysosomal-mechanisms-check"></a>

## Lysosomal-mechanisms check: `lysosomal-mechanisms-check/`

**Question.** Do drugs acting on general lysosome-repair mechanisms rank better for the NCLs than chance, and better than for comparison diseases? The test uses one shared list of 84 genes in 9 mechanism groups. It compares the NCLs with 17 other lysosomal diseases (split into brain-led, body-led and mixed) and with brain and body diseases that have no lysosomal cause. Each drug target is counted once, and the direction of a drug's action is checked. Findings [EC-05](../FINDINGS.md#ec-05), [EC-06](../FINDINGS.md#ec-06), [EC-08](../FINDINGS.md#ec-08) and [EC-09](../FINDINGS.md#ec-09) rest on it.

**Inputs in `data/`.**

- `pathway_gene_sets.csv`: the shared list.
- `drug_gene_actions.csv`: each drug and gene, with ChEMBL's action type and a direction.
- `disputed_genes.csv`: the genes the list itself marks as disputed.
- `reviewer_suggested_genes.csv`: genes an outside reviewer suggested, tested as a separate view.

`kegg_gene_sets.csv` is rebuilt from KEGG files by `kegg_sets.py` and is not stored, because KEGG's terms forbid redistribution.

| Script | What it does | Writes |
|---|---|---|
| `training_labels.py` | Fetches Every Cure's training examples for every disease studied (network) | `datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_training-labels.csv` |
| `drug_gene_actions.py` | Adds ChEMBL's action type (inhibitor, agonist and so on) and a direction to the drug-to-gene map | `data/drug_gene_actions.csv` |
| `kegg_sets.py` | Parses the KEGG pathway files into gene sets: three lysosome pathways and four disease pathways used as method controls | `data/kegg_gene_sets.csv` |
| `lysosomal_tests.py` | The main tests, by target cluster: each view against chance, each pair of disease groups against each other, the method controls, and how closely each disease's ranking follows the typical ranking elsewhere | `out/cluster_tests.csv`, `out/cluster_contrasts.csv`, `out/method_controls.csv`, `out/drug_level_medians.csv`, `out/matched_drugs.csv`, `out/ncl_views_per_target.csv`, `out/generic_ranking.csv`, `out/lysosomal_tests.json` |
| `tried_drug_classes.py` | The CLN3 tried-drug test with each of Every Cure's drug classes counted once. Reads the CLN3 check's `out/matched_drugs.csv` | `out/tried_drug_classes.json` |
| `brain_controls.py` | Brain-disease controls whose biology comes from genetic evidence (Open Targets) and KEGG, not from drugs: does a brain disease's own biology rank better for it than for the other brain diseases? | `out/brain_controls.csv`, `out/brain_controls.json` |
| `kg_pull_lsd.py` | Pulls the direct knowledge-graph links of the 17 other lysosomal diseases (network) | raw pulls in `datasets/everycure/` |
| `kg_audit.py` | Counts each disease's direct links in the graph, by kind and source, and how many linked genes are on the shared list | `out/kg_audit.csv`, `out/kg_audit.json` |

**Key outputs.** [`out/cluster_tests.csv`](lysosomal-mechanisms-check/out/cluster_tests.csv) has one row per view and disease or disease group: target clusters, drugs, median percentile, two-sided p value and q value. [`out/cluster_contrasts.csv`](lysosomal-mechanisms-check/out/cluster_contrasts.csv) compares disease groups. [`out/generic_ranking.csv`](lysosomal-mechanisms-check/out/generic_ranking.csv) gives, per disease, how closely its ranking agrees with the typical brain-disease and body-disease rankings. [`out/brain_controls.csv`](lysosomal-mechanisms-check/out/brain_controls.csv) and [`out/method_controls.csv`](lysosomal-mechanisms-check/out/method_controls.csv) show whether the method detects a signal where one is expected.

**Order.** Run `tools/fetch_datasets.py` from the repository root first, for the KEGG and Open Targets files, and run the CLN3 check before this folder. Then run `kegg_sets.py`, `tried_drug_classes.py`, `brain_controls.py` and `lysosomal_tests.py`, in that order. `lysosomal_tests.py` reads `data/kegg_gene_sets.csv`, which `kegg_sets.py` writes. Neither `tried_drug_classes.py` nor `brain_controls.py` reads the outputs of `lysosomal_tests.py`. `kg_audit.py` runs last: it reads `out/cluster_tests.csv` from `lysosomal_tests.py` and the graph pulls of `kg_pull_lsd.py` and the other-NCLs check's `kg_links.py`, which are not stored. `training_labels.py`, `drug_gene_actions.py` and `kg_pull_lsd.py` are needed only to rebuild stored inputs.

<a id="knowledge-graph-audit"></a>

## Knowledge-graph audit: `knowledge-graph-audit/`

**Question.** How many dated facts about the NCLs does Every Cure's knowledge graph hold, and which sourced findings about CLN3 could be added to it as links? Findings [EC-16](../FINDINGS.md#ec-16) and [EC-17](../FINDINGS.md#ec-17) rest on it. The finished files, with datasheets, are in [`../data/graph-gaps/`](../data/graph-gaps/README.md) and [`../data/cln3-links/`](../data/cln3-links/README.md).

**Inputs in `data/`.** `cln3_edges_curated.jsonl` (the CLN3 links as curated, each with its quote), `nodes.csv` (the nodes they use) and `registry/` (trial-registry records quoted by some links). The PubMed abstracts the quote check searches are not stored here; the build script fetches them again.

| Script | What it does | Writes |
|---|---|---|
| `build_edges.py` | Builds the CLN3 link set: checks each node against the graph, looks up each source in PubMed, checks each quote word for word in its source text, and marks links the graph already holds | `out/cln3_edges.csv`, `out/cln3_edges.jsonl`, `out/cln3_nodes.jsonl`, `out/id_check.json` |
| `verify_quotes.py <text file> "<quote>"` | The word-for-word quote check, usable on its own; prints FOUND or NOT FOUND | nothing |
| `gap_by_disease.py` | For each NCL and the CLN3 gene, which dated facts the graph holds, with the source years of the lacking facts | `out/gap_facts.csv`, `out/gap_by_disease.csv`, `out/gap_summary.json` |
| `compare_primekgplus_batten.py` | Compares the Batten disease curation in the public graph PrimeKG-Plus with the CLN3 link set and the dated facts, by PubMed number | `out/primekgplus_batten_overlap.csv` |

**Key outputs.** [`out/cln3_edges.csv`](knowledge-graph-audit/out/cln3_edges.csv) is the link set (108 links), and [`out/gap_by_disease.csv`](knowledge-graph-audit/out/gap_by_disease.csv) the per-disease count of facts held and lacking.

**Order.** These scripts need material that is not in this repository, so their outputs are stored for checking:

- `build_edges.py` needs the full texts of the source papers.
- `gap_by_disease.py` needs a scoring module that is not included in this repository.
- `compare_primekgplus_batten.py` needs the PrimeKG-Plus bundle ([doi:10.5281/zenodo.21346181](https://doi.org/10.5281/zenodo.21346181), CC0).

<a id="follow-up-analyses"></a>

## Follow-up analyses: `follow-up-analyses/`

**Question.** Of the drugs ChEMBL lists as approved for a lysosomal storage disease, how many act on a gene of the shared lysosomal list, so that a drug-to-gene join can see them at all?

| Script | What it does | Writes |
|---|---|---|
| `scripts/untargeted_lsd_drugs.py [--fetch]` | Lists each drug approved for a lysosomal storage disease (ChEMBL 37 indications), its mechanisms, and whether it matches a gene on the shared list. `--fetch` downloads the ChEMBL tables | `out/untargeted_lsd_drugs.csv` |

**Key output.** [`out/untargeted_lsd_drugs.csv`](follow-up-analyses/out/untargeted_lsd_drugs.csv), one row per drug with its source link.

**Order.** Run from the folder itself: `python3 -I scripts/untargeted_lsd_drugs.py --fetch`. It reads `lysosomal-mechanisms-check/data/drug_gene_actions.csv`.

<a id="strongest-evidence-ranks"></a>

## Strongest-evidence ranks: `strongest-evidence-ranks/`

**Question.** Where does the model rank the approved drugs that have human trial or case-series evidence in an NCL? Finding [EC-15](../FINDINGS.md#ec-15) rests on it.

| Script | What it does | Writes |
|---|---|---|
| `strongest_evidence_ranks.py` | Keeps the tried-drug rows of every NCL whose evidence level is `trial` or `case_series`, and joins each drug to its rank for that disease by name | `out/strongest_evidence_ranks.csv` |

**Key output.** [`out/strongest_evidence_ranks.csv`](strongest-evidence-ranks/out/strongest_evidence_ranks.csv), one row per evidence row, with the drug's rank, how its name was matched (`exact`, `salt_removed`, `first_word` or `not_on_list`) and its source.

**Order.** It reads the tried-drug tables of `cln3-check/` and `other-ncls-check/` and the rank tables, and can run from any folder.

## Rerunning the analysis

1. **Fetch the third-party files that are not stored:** run `python3 tools/fetch_datasets.py` from the repository root (KEGG, Open Targets, and any rank table not stored). See [`../datasets/README.md`](../datasets/README.md).
2. **Run the offline scripts from their `scripts/` folders, in this order.** In `cln3-check/`: `build_matched_drugs.py`, `rank_tests.py`, `tried_drugs_across_diseases.py`, `full_text_sensitivity.py`. In `other-ncls-check/`: `build_disease.py` for each of the 12 diseases, then `cross_ncl.py` and `summarize.py`. In `lysosomal-mechanisms-check/`: `kegg_sets.py`, `tried_drug_classes.py`, `brain_controls.py`, then `lysosomal_tests.py`. Then `strongest_evidence_ranks.py`. These steps need no network and rewrite the stored outputs byte for byte. `lysosomal_tests.py` takes a few minutes; the rest take about a minute together.
3. **Rebuild stored inputs only if needed.** `fetch_chembl.py` and `map_drugs_to_genes.py` (CLN3 check), `training_labels.py`, `drug_gene_actions.py` and `kg_pull_lsd.py` (lysosomal-mechanisms check), and `kg_links.py` (other-NCLs check) read live services. `kg_audit.py` runs after `lysosomal_tests.py` once the graph pulls of `kg_pull_lsd.py` and `kg_links.py` are in place. ChEMBL and Every Cure may have published newer releases than those used here (ChEMBL 37; Every Cure's release of 9 Nov 2026), and the results then change.

Random tests are seeded, so a rerun draws the same random groups: seed 20261126, and 20261127 for the lysosomal-mechanisms check. The gene lists, the tried-drug tables and the CLN3 links cannot be rebuilt by command: AI tools wrote them from the literature, and the files are the record.

<a id="glossary"></a>

## Glossary

- **Rank:** the position of a drug in the model's list for one disease, among about 1,748 drugs; 1 is the model's best guess at a treatment.
- **Percentile:** a rank scaled to 0 to 1, as (rank - 0.5) / number of ranked drugs, so that diseases with different numbers of ranked drugs can be compared. Lower is better.
- **Training example:** a drug-disease pair the model was told is a real treatment (**known positive**) or a real non-treatment (**known negative**). It carries no rank.
- **Gene list (pathway gene set):** the genes involved in what goes wrong in a disease, in groups, each with an evidence label and a source. File name: `pathway_gene_sets.csv`.
- **Evidence label:** how a gene's role was shown: in the disease itself, in another NCL or lysosomal disease, or only as a hypothesis.
- **Drug-informed gene:** a gene listed because a drug acting on it was tried in the disease, not because the gene itself was shown to be involved.
- **Tried drugs:** approved drugs already tested for an effect on the disease itself, in its cells, animals or patients, whatever the result. File name: `drug_evidence.csv`.
- **Matched drug:** a ranked drug that acts on a listed gene, or that is in the tried-drug table. File name: `matched_drugs.csv`.
- **Views A, B and C:** three versions of a gene list. View A has every gene. View B leaves out drug-informed genes, which would make the test circular. View C keeps only genes with evidence in the disease itself.
- **Random-group test:** the median rank of a group of drugs compared with the medians of 20,000 random groups of the same size; the p value is the share of random groups that do as well.
- **Specificity test:** for each drug, its rank for one NCL minus its median rank for the other NCLs. A drug that ranks high for every NCL alike scores near 0.
- **Target cluster:** genes that are hit by exactly the same set of drugs (such as subunits of one complex), merged and counted once, because drugs that share a target have similar ranks.
- **Main, strict and undisputed views** (lysosomal-mechanisms check): the main view uses every listed gene with evidence. The strict view also requires a drug to act in the wanted direction. The undisputed view also drops the genes the list marks as disputed.
- **Disease groups:** the 13 NCLs; the other lysosomal diseases, split into brain-led, body-led and mixed; and brain and body control diseases with no lysosomal cause.
- **Method control:** a gene set where a signal is expected, used to check that the test can detect one. Examples: a KEGG disease pathway, a genetic-evidence target set, or the targets of a disease's own known treatments.
- **q value:** a p value adjusted for the number of tests in a family (Benjamini-Hochberg).
- **Knowledge graph, node, edge:** Every Cure's network of facts the model learns from; a node is a drug, gene, disease or other thing, and an edge is a link between two nodes.
- **Held, lacking:** whether the graph has any direct link between the two things a dated fact joins.
