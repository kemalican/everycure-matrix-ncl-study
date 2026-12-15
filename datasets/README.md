# Third-party data read by the analysis

The analysis reads files from four outside sources: Every Cure, ChEMBL, KEGG and Open Targets. This folder stores Every Cure's per-disease rank tables and a list of every third-party file used; scripts fetch the rest. Licenses are in [`../LICENSE-DATA.md`](../LICENSE-DATA.md).

## Stored data

- **[`everycure/`](everycure/README.md):** the per-disease rank tables taken from Every Cure's scores file, 46 files and 14 MB in all (44 per-disease rank tables, one file of training examples and one CLN2 table with the indications-list flags recorded). They are Every Cure's model output, stored here so that every number in the analysis can be checked without a download. Their README gives their source, columns and terms.
- **`extracts.tsv`:** the name, row count and checksum of every third-party file the analysis uses, including those not stored here.

<a id="data-not-stored"></a>

## Data not stored, and how to fetch it

Scripts fetch every third-party file that is not stored here. `tools/fetch_datasets.py` fetches the score extracts, the KEGG files and the Open Targets extracts; the analysis scripts fetch the rest. To run `tools/fetch_datasets.py` from the repository root:

```
python3 tools/fetch_datasets.py              # everything missing
python3 tools/fetch_datasets.py --list       # show what would be fetched
python3 tools/fetch_datasets.py CLN3 PARKINSON   # only these disease labels
```

It writes into `datasets/`, never overwrites a file that is already there, and compares each download with the checksum in `extracts.tsv`.

| What | Source | Script |
|---|---|---|
| Drug scores for one disease (`EVERYCURE_<release date>_matrix-scores_<label>_MONDO-<id>.csv`, one row per ranked drug), for a disease not stored in `everycure/` | https://huggingface.co/datasets/everycure/matrix-scores through the Hugging Face datasets-server API, joined to drug names from https://huggingface.co/datasets/everycure/drug-list | `tools/fetch_datasets.py`, which calls `tools/everycure_scores.py` once per disease |
| Training-label rows for every disease studied (`..._training-labels.csv`) | The same dataset: the rows with no rank | `analysis/lysosomal-mechanisms-check/scripts/training_labels.py` |
| Knowledge-graph links of each disease (`..._kg-edges_<label>_MONDO-<id>.json`) | https://huggingface.co/datasets/everycure/kg-edges and https://huggingface.co/datasets/everycure/kg-nodes | `analysis/other-ncls-check/scripts/kg_links.py`, and `analysis/lysosomal-mechanisms-check/scripts/kg_pull_lsd.py` for the other lysosomal diseases |
| KEGG pathways (`KEGG_2026-11-27_pathway_<id>.txt`) | https://rest.kegg.jp/get/<id> | `tools/fetch_datasets.py` |
| ChEMBL mechanisms, approved molecules and targets (ChEMBL 37) | https://www.ebi.ac.uk/chembl/ | `analysis/cln3-check/scripts/fetch_chembl.py` (about 5 minutes) |
| Genetic-evidence targets for the brain-disease controls of the lysosomal-mechanisms check (`OPENTARGETS_26.09_genetic-association-targets_<label>_<id>.json`, the first 200 targets by genetic-association score) | https://api.platform.opentargets.org/api/v4/graphql, release 26.09 (archive: https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/26.09/) | `tools/fetch_datasets.py`, which checks the genes the analysis reads rather than the bytes, because the API orders tied rows differently on each call |

## Release versions and reproducibility

- **Every Cure release:** the analysis uses the matrix-scores release of **9 Nov 2026** (dataset revision `4a53314d0d354844464abd98409a406c42930691`). The datasets-server API serves only the current release, so `tools/fetch_datasets.py` prints the revision it is reading and compares each download with the checksum in `extracts.tsv`. If Every Cure has published a newer release, the checksums differ and the numbers in the report do not reproduce exactly.
- **File names:** they keep the release date, 2026-11-09, because the scripts look for it. The KEGG file names keep the date of the download.
- **Training examples:** known-treatment and known-non-treatment pairs (the model's training examples) carry no rank in the score files. So they are absent from the per-disease extracts, and `training_labels.py` collects them separately.
- **Whole-file check:** the [`../reproduce/`](../reproduce/README.md) folder downloads Every Cure's complete files, pinned by revision, and recomputes the findings that rest on them alone.
