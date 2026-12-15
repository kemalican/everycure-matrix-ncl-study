# Coverage of Batten disease facts in Every Cure's knowledge graph

Each row of `gap_facts.csv` is one dated fact about a Batten disease, marked by whether Every Cure's knowledge graph holds it; the file has 240 rows, and `gap_by_disease.csv` sums them in 17 rows. Its main use is as a checklist of candidate facts for testing what a biomedical knowledge graph holds about the Batten diseases.

## Motivation

Every Cure's knowledge graph is the network of facts its drug-repurposing model, MATRIX, learns from: things such as drugs, genes and diseases, joined by links, each with its source. The model can only use what the graph holds. So we wrote down 240 dated facts about the 13 Batten diseases (the neuronal ceroid lipofuscinoses, or NCLs) and checked each against the graph's release of 9 Nov 2026. A dated fact joins two things, here a disease or gene and a gene, and rests on a paper of known year.

What the counts show about the graph is finding [EC-16](../../FINDINGS.md#ec-16) of the study.

## Composition

**Files:** `gap_facts.csv` (240 facts, one row each, 13 columns) and `gap_by_disease.csv` (17 summary rows, 14 columns).

### Columns of `gap_facts.csv`

| Column | Meaning and values |
|---|---|
| `fact_id` | `t3-0001` to `t3-0240` |
| `unit` | The disease the fact belongs to (`CLN1` to `CLN14`), or `CLN3 gene`, `CLN5 gene`, `PLA2G15 gene` for the key findings |
| `kind` | `disease_gene`, `pathway_gene` or `key_finding` |
| `disease`, `mondo` | The disease and its identifier in MONDO, the disease ontology Every Cure uses. Empty for the key findings |
| `gene`, `ncbi_gene` | The gene's symbol and its NCBI Gene identifier |
| `source`, `source_pmid`, `source_year` | A link to the paper behind the fact, its PubMed number and its year. Number and year are empty for 12 facts |
| `year_bin` | `to 2009`, `2010-2017`, `2018-2021`, `2022 on` or `year unknown` |
| `status` | `held`, `lacking` or `not_checkable` |
| `cln3_gene_linked` | CLN3 facts only: `yes` or `no`, whether the graph links this gene to the CLN3 gene itself |

### Columns of `gap_by_disease.csv`

One row per `unit` (13 diseases and 3 genes), plus a row `ALL`.

| Column | Meaning |
|---|---|
| `unit`, `mondo` | As above |
| `facts`, `held`, `lacking` | Checkable facts, and how many the graph holds and lacks |
| `recall` | `held` divided by `facts`: the share of checkable facts the graph holds |
| `not_checkable` | Facts that could not be checked |
| `lacking_to_2009`, `lacking_2010-2017`, `lacking_2018-2021`, `lacking_2022_on`, `lacking_year_unknown` | The lacking facts by year of the source paper |
| `lacking_2018_on` | Lacking facts from 2018 or later |
| `lacking_genes` | The genes of the lacking facts, separated by `;` |

### Counts by kind, year and disease

Counted from `gap_facts.csv` by `kind`, `status` and `year_bin`. Of the 240 facts, 238 can be checked, and the graph holds 53 of those (22%).

| Kind | Facts | Held | Lacking | Not checkable |
|---|---|---|---|---|
| Disease gene | 13 | 13 | 0 | 0 |
| Pathway gene | 223 | 40 | 183 | 0 |
| Key finding | 4 | 0 | 2 | 2 |
| All | 240 | 53 | 185 | 2 |

Checkable facts by year of the source paper:

| Year of the source paper | Checkable facts | Lacking | Share lacking |
|---|---|---|---|
| To 2009 | 35 | 20 | 57% |
| 2010-2017 | 65 | 51 | 78% |
| 2018-2021 | 55 | 40 | 73% |
| 2022 or later | 71 | 63 | 89% |
| Year unknown | 12 | 11 | |

Facts held, of facts checkable, by disease:

| Disease | Facts held | Facts checkable |
|---|---|---|
| CLN1 | 8 | 45 |
| CLN2 | 4 | 9 |
| CLN3 | 6 | 26 |
| CLN4 | 2 | 10 |
| CLN5 | 8 | 19 |
| CLN6 | 6 | 15 |
| CLN7 | 4 | 17 |
| CLN8 | 6 | 21 |
| CLN10 | 3 | 20 |
| CLN11 | 2 | 22 |
| CLN12 | 1 | 17 |
| CLN13 | 1 | 2 |
| CLN14 | 2 | 13 |

## Collection process

The facts were assembled from the NCL literature. They are of three kinds:

- **13 disease-gene facts,** one per NCL: this disease is caused by this gene.
- **223 pathway-gene facts:** a gene on one of our gene lists ([`../gene-lists/`](../gene-lists/README.md)), tied to its disease by evidence from that disease. Hypothesis rows are left out. AI tools drafted those lists without seeing any of the model's ranks.
- **4 key findings** about the CLN3 gene and two related genes, CLN5 and PLA2G15. Two cannot be checked from our extracts of the graph, which leaves 238 checkable facts.

## Preprocessing, cleaning and labeling

A script, `gap_by_disease.py` in [`../../analysis/knowledge-graph-audit/scripts/`](../../analysis/knowledge-graph-audit/scripts/), asks one question of each fact: does any link in the graph join its two things? The link may run in either direction and have any relation type. The rule was set before counting. It is generous to the graph, because it does not read what a link says. No AI model takes part in the count. The script needs a scoring module that is not included in this repository.

As of 13 Dec 2026, the graph's data files had the same checksums as the release of 9 Nov 2026, so the count describes the current graph. The files in this folder are copied unchanged from the script's output by [`../build_data.py`](../build_data.py).

## Uses

### Intended uses

Use `gap_facts.csv` as a checklist of candidate facts when testing what any biomedical knowledge graph holds about the NCLs, with the same rule or a stricter one. For Every Cure's graph, the `lacking` rows show where sourced additions could help, and [`../cln3-links/`](../cln3-links/README.md) is a curated set for CLN3. A `lacking` row is not an error in the graph.

### Known limits

- **The count depends on our lists:** 223 of the 240 facts come from our gene lists. A gene we left out is a fact nobody asked the graph about, and a gene we should not have listed counts as a gap. So the share describes our facts, not all NCL knowledge.
- **"Held" measures presence, not correctness:** CLN3 and the gene TFEB, for example, count as linked through a link built from expression data, not through the finding we were checking.
- **Direct links only:** paths of two or more links are not examined.
- **Key findings are matched by name,** a rougher rule than the identifier match used for the other facts.
- **One release:** the graph of 9 Nov 2026.

## Distribution

The files are part of this repository, as CSV, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite this repository from its [`CITATION.cff`](../../CITATION.cff), with the file name and version. The graph itself is Every Cure's: [`kg-edges`](https://huggingface.co/datasets/everycure/kg-edges) and [`kg-nodes`](https://huggingface.co/datasets/everycure/kg-nodes).

## Maintenance

The authors of this repository maintain the dataset. Errors can be reported as issues on this repository.
