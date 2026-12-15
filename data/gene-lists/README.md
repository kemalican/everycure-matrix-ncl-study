# Gene lists for the 13 Batten diseases and for lysosome repair

Each row of `gene_lists_all.csv` is one gene on one of 14 lists, with its group, an evidence label and a source link; the file has 418 rows covering 251 distinct genes. Its main use is to test whether a drug-ranking model ranks approved drugs that act on a disease's biology higher than random drugs.

## Motivation

We built the lists to test whether Every Cure's drug-repurposing model, MATRIX, ranks approved drugs that act on a disease's biology higher than random drugs. A gene list names the genes involved in what goes wrong in a disease, sorted into groups by what they do. There is one list for each of the 13 Batten diseases with a known gene (the neuronal ceroid lipofuscinoses, or NCLs). There is also one shared list, `lysosomal-shared`, of ways a drug could help any lysosomal disease. The lysosome is the cell's recycling center, which fails in all these diseases.

The lists are a test instrument, not an agreed description of the biology.

## Composition

**File:** `gene_lists_all.csv`, 418 rows, 7 columns, 14 lists, 251 distinct genes. One row is one gene in one group of one list.

### Columns

| Column | Meaning and allowed values |
|---|---|
| `list` | `CLN1` to `CLN14` (no CLN9, which has no known gene), or `lysosomal-shared` |
| `group_id`, `group_name` | The group within the list, as a short ID and a plain name |
| `gene_symbol` | Human gene symbol, as named by the HUGO Gene Nomenclature Committee (HGNC) |
| `confidence` | The evidence label. Disease lists: `CLN3 evidence` or `disease evidence` (measured in that disease), `NCL/lysosomal evidence` (measured in another NCL or lysosomal disease), `hypothesis`. Shared list: `NCL evidence`, `lysosomal evidence` (a lysosomal disease that is not an NCL), `hypothesis` |
| `source_url` | One link to the strongest source |
| `note` | Tags, then free text with further sources. `[DISPUTED]` marks a conflict between sources |

The `note` tags are separated by semicolons:

- **`level=`** says how the link between gene and disease was shown, with the values in the table below. Levels can be joined with `+`. A row whose level contains `drug` is **drug-informed**.
- **`direction=` and `diseases=`** (shared list only): what a drug would have to do to the protein to help (`inhibit`, `activate` or `either`), and the diseases in which the evidence was obtained.
- **`sub=`** (CLN3 and CLN10) names a sub-pathway. **`geno=`** (CLN11 and CLN12) names the genotype of the cells or animals studied, such as `null` or `het`.

| `level=` value | How the link was shown |
|---|---|
| `gene` | The gene's own protein, activity or deletion |
| `substrate` | The molecule its enzyme handles |
| `interaction` | Direct binding |
| `perturbation` | A tool compound or genetic change |
| `drug` | A drug with this target was tested, the gene itself was not |
| `inference` | Analogy, review or prediction |

### Counts by list

Counted from the file. Evidence labels are given as own disease / other NCL or lysosomal / hypothesis, and for the shared list as NCL / other lysosomal / hypothesis.

| List | Genes | Groups | Evidence labels | Drug-informed rows |
|---|---|---|---|---|
| CLN1 | 48 | 6 | 45 / 1 / 2 | 8 |
| CLN2 | 14 | 4 | 9 / 2 / 3 | 2 |
| CLN3 | 49 | 6 | 25 / 8 / 16 | 16 |
| CLN4 | 13 | 4 | 10 / 0 / 3 | 3 |
| CLN5 | 24 | 4 | 19 / 1 / 4 | 2 |
| CLN6 | 20 | 6 | 15 / 1 / 4 | 2 |
| CLN7 | 21 | 6 | 17 / 1 / 3 | 2 |
| CLN8 | 29 | 6 | 21 / 3 / 5 | 3 |
| CLN10 | 28 | 4 | 20 / 5 / 3 | 0 |
| CLN11 | 43 | 7 | 22 / 2 / 19 | 9 |
| CLN12 | 25 | 7 | 17 / 0 / 8 | 6 |
| CLN13 | 5 | 2 | 2 / 0 / 3 | 0 |
| CLN14 | 14 | 5 | 13 / 0 / 1 | 0 |
| lysosomal-shared | 84 (85 rows) | 9 | 28 / 54 / 3 | 33 |

The 12 lists other than CLN3 hold 186 distinct genes. In the shared list ABL1 sits in two groups. Most of the shared list's `direction` tags ask a drug to inhibit its target (59 inhibit, 22 activate and 4 either).

Many listed genes have no approved drug with a curated mechanism in ChEMBL, a public database of drug mechanisms, so a drug-ranking test cannot reach them. They are 26 of the 49 CLN3 genes, 139 of the 186 genes on the other 12 disease lists, and 48 of the 84 shared genes. What this means for the study is finding [EC-10](../../FINDINGS.md#ec-10).

## Collection process

AI tools drafted the lists from the published literature for us: Claude Code agents running Anthropic's Claude models. Claude Sonnet 5.5 wrote the CLN3 list, and Claude Opus 5.5 and Sonnet 5.5 wrote the other twelve. For the shared list, Opus 5.5 wrote 80 rows and Sonnet 5.5 wrote 5; Sonnet 5.5 checked every row against its sources.

The writers were barred from every file of model ranks; the writer of the CLN3 list reported two incidental glimpses of rank files. No gene was added only because an approved drug acts on it. Genes listed because a drug acting on them was tested in the disease are tagged `level=drug` (drug-informed).

## Preprocessing, cleaning and labeling

Each list was fixed before any rank was joined to it, and is kept as fixed.

The combined file is built by [`../build_data.py`](../build_data.py), which copies the 14 lists unchanged and adds the `list` column.

## Uses

### Intended uses

Test a ranking model three ways, as the study does: with all rows, with the rows that are not drug-informed, and with the rows that have evidence in the disease itself. The lists can also serve as candidate gene facts to check against a knowledge graph, as in [`../graph-gaps/`](../graph-gaps/README.md). A gene on a list is not a claim that a drug acting on it helps.

### Known limits

- **Review:** AI tools wrote the lists; no disease expert has reviewed them.
- **Retracted source:** one source of a CLN12 row has been retracted.
- **Drug-informed rows make a test circular:** the gene is listed because a drug was tried, so drop those rows before asking whether a model knows the biology.
- **Borrowed evidence:** the shared list takes its evidence from any lysosomal disease, not only the NCLs.

## Distribution

The file is part of this repository, as CSV, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite this repository from its [`CITATION.cff`](../../CITATION.cff), with the file name and version, and cite the source paper for any single row.

## Maintenance

The authors of this repository maintain the dataset. Errors can be reported as issues on this repository.
