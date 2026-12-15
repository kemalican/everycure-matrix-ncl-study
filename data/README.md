# Datasets built for the study

This folder holds the four datasets we built to test Every Cure's open data on the 13 Batten diseases (in medical terms the neuronal ceroid lipofuscinoses, or NCLs). They are tables of drugs already tried, gene lists, a set of sourced CLN3 links, and a table of what Every Cure's knowledge graph holds. Every Cure's model, MATRIX, gives each of about 1,750 drugs, most of them approved, a rank for every disease, and rank 1 is the model's best guess at a treatment. We compared those ranks, and Every Cure's knowledge graph, with the files below.

## Index of the datasets

Each folder has a datasheet that gives the purpose, every column, the counts, how the rows were made, and the limits. Read it before using a file.

| Folder | What it holds | Size | Main limit |
|---|---|---|---|
| [`tried-drugs/`](tried-drugs/README.md) | Approved drugs already tested in each NCL's cells, animals or patients. One row is one drug in one study, with the direction of the result and a source link. Studies that found no effect are kept as negative samples | 199 rows in one file, for 13 diseases; three diseases have no row | A row says a drug was tested, never that it works. Most rows are cell or animal studies, and 33 rows cite an abstract and name no full text |
| [`gene-lists/`](gene-lists/README.md) | The genes involved in what goes wrong in each NCL, plus one shared list for general lysosome repair (the lysosome is the cell's recycling center). Each row has a source link and an evidence label | 418 rows in one file: 13 disease lists and one shared list, 251 distinct genes | The lists are a test instrument, not an agreed description of the biology |
| [`cln3-links/`](cln3-links/README.md) | Sourced findings about CLN3 disease, written as links in the format of Every Cure's knowledge graph, the network of facts its model learns from. Each link carries a word-for-word quote from its source | 108 links joining 92 nodes | The 63 drug links say "tested", never "treats" |
| [`graph-gaps/`](graph-gaps/README.md) | For 240 dated facts about the NCLs, whether Every Cure's knowledge graph holds a link between the two things each fact joins | 240 facts, and a summary of 17 rows | 223 of the 240 facts come from our gene lists, and "held" means only that some link exists |

## Every Cure's rank tables

The ranks themselves are Every Cure's and sit in a separate folder, [`../datasets/everycure/`](../datasets/everycure/README.md). It holds 44 extracts of Every Cure's scores file, one per disease: the 13 NCLs, the NCL group term and 30 comparison diseases. Each has between 1,561 and 1,748 rows, one per ranked drug, 76,316 rows in all, so that every number in the analysis can be checked. A rank is an output of Every Cure's model, not evidence about a drug.

## Construction of the lists and tables

AI tools (Claude Code agents running Anthropic's Claude models) drafted the lists and tables from the published literature. The agent that wrote a list or table was barred from every file of ranks; the writer of the CLN3 gene list reported two incidental glimpses of rank files. Each gene list was fixed before any rank was joined to it. Every row of the tried-drug tables was checked against the full text of its paper wherever the full text could be obtained, by agents that saw no rank. No disease expert has reviewed the lists or tables.

The script that combines the per-disease tables into these files is [`build_data.py`](build_data.py); the per-disease tables and the analyses that use them are in [`../analysis/`](../analysis/README.md).

## Licenses and citation

- **Our own tables and lists** (everything in `tried-drugs/`, `gene-lists/`, `cln3-links/` and `graph-gaps/`) are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Quotes inside the link set remain their publishers'.** They are short quotations, each with its source, used for scholarly comment.
- **The rank tables are Every Cure's model output,** taken from its [`matrix-scores`](https://huggingface.co/datasets/everycure/matrix-scores) dataset, release of 9 Nov 2026. Every Cure states no license for that dataset; see [`../LICENSE-DATA.md`](../LICENSE-DATA.md).
- **Citation:** cite this repository from its [`CITATION.cff`](../CITATION.cff), and name the file and the version you used. For a rank, cite Every Cure's `matrix-scores` dataset and its release date. For a quote or a study result, cite the original paper, which every row links to.

These files are for research use only. Nothing in them is medical advice.
