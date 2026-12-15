# Reproduction script for the findings that rest on Every Cure's files alone

One script, `check_everycure_files.py`, downloads Every Cure's published files and recomputes, in six parts, every finding of our study that needs only those files. It then compares each value with the value the study's pages state. Its inputs are Every Cure's six published datasets and one list of disease IDs, so anyone can run it to check these findings against Every Cure's data.

Every Cure is a nonprofit that looks for new uses of existing medicines. Its model, MATRIX, gives each of about 1,750 drugs a rank for every disease, and rank 1 is the model's best guess at a treatment. The findings checked here concern the 13 neuronal ceroid lipofuscinoses (NCLs, also called Batten diseases), a group of inherited brain diseases. The study itself is described in [`../REPORT.md`](../REPORT.md). What the last run found is in [`RESULTS.md`](RESULTS.md).

## Running the script

You need Python 3.9 or later and one package, duckdb. We ran it with Python 3.14 and duckdb 2.0.1.

```
pip install duckdb
python check_everycure_files.py
```

The script prints a plain-text report and writes `results.json` beside itself.

| Option | What it does |
|---|---|
| `--cache DIR` | Where the downloaded files go. Default: `./everycure-cache` |
| `--skip-download` | Use the files already in the cache and do not contact Hugging Face |
| `--only N` | Run one part, N from 1 to 6. The result goes to `results.only-N.json` |
| `--expected FILE` | The values to compare with. Default: `expected.json` in this folder |
| `--out FILE` | Where to write the results |

If you have a Hugging Face token in the environment variable `HF_TOKEN`, the script sends it to huggingface.co only and never prints it. No token is needed.

## Downloaded files

The script downloads 60 parquet files from six public datasets of the Hugging Face organization `everycure`, 6.47 GB in all. Each dataset is pinned to one revision, so the script reads the same bytes every time.

| Dataset | What it is | Files | Size |
|---|---|---|---|
| [matrix-scores](https://huggingface.co/datasets/everycure/matrix-scores) | The model's score and rank for 39.5 million drug and disease pairs | 10 | 3.65 GB |
| [kg-edges](https://huggingface.co/datasets/everycure/kg-edges) | The links of the knowledge graph the model learns from | 36 | 2.00 GB |
| [kg-nodes](https://huggingface.co/datasets/everycure/kg-nodes) | The things those links join: drugs, genes, diseases | 11 | 0.81 GB |
| [disease-list](https://huggingface.co/datasets/everycure/disease-list) | Every Cure's list of diseases | 1 | 6.2 MB |
| [drug-list](https://huggingface.co/datasets/everycure/drug-list) | Every Cure's list of drugs | 1 | 0.25 MB |
| [indications-list](https://huggingface.co/datasets/everycure/indications-list) | Every Cure's curated table of approved ("on-label") and established unapproved ("off-label") uses | 1 | 0.11 MB |

The scores and the graph are the release of 9 Nov 2026 ("Every Cure KG v0.15.0 + ARPA 5.5 proteomics edges"). The exact revisions and the sha256 of every file are in [`RESULTS.md`](RESULTS.md#files-read) and `expected.json`.

Each file is downloaded whole, one at a time. If Hugging Face answers "too many requests" (HTTP 429), the script waits as long as it is told and tries again. After each download it computes the file's sha256 and compares it with the one Hugging Face lists; a file that does not match is not kept. Files already in the cache are checked the same way and are not downloaded again.

## Run time and requirements

- **Download:** depends on your connection. Ours took about 7 minutes.
- **The check itself:** about 40 seconds on a 16-core laptop with the files already downloaded, including the checksum of every file. The script limits the database to 4 threads, so a smaller laptop takes longer.
- **Memory:** about 3 GB at the peak. DuckDB reads the parquet files from disk, and they are never loaded into Python.
- **Disk:** 6.5 GB for the files.

## Output format

For each part, the script prints the records it found, then a table with one line per value: the value found, the value the study's pages state, and one of three words. The study's pages are the report, the findings register and the proposed changes.

- **MATCH:** the script found what the study's pages state.
- **DIFFERS:** it found something else. The script then ends with exit code 1.
- **NEW:** the study's pages do not state this value; the script computes it.

`results.json` holds every value, every comparison and the exact records behind each finding. [`RESULTS.md`](RESULTS.md#comparison-with-the-study-report) gives the outcome of the last run as a readable page.

The `from` field in `expected.json`, and the `reported_in` field in `results.json`, name the report section, finding or proposal that states each value.

## Parts of the script and the findings they check

Each finding is stated once, in [`../FINDINGS.md`](../FINDINGS.md), and each proposed correction once, in [`../PROPOSED-CHANGES.md`](../PROPOSED-CHANGES.md). This table says which part of the script recomputes the values behind each.

| Part | What the script recomputes | Finding or proposal it checks | Values found on the last run |
|---|---|---|---|
| 1 | Training examples per disease (pairs the model was told are real treatments or non-treatments), and the training rows for the diseases studied | Finding [EC-02](../FINDINGS.md#ec-02); proposal [B2](../PROPOSED-CHANGES.md#b2) | [Part 1](RESULTS.md#part-1) |
| 2 | Ranks of approved pairs that are not training examples, including cerliponase alfa and the approved lysosomal treatments | Findings [EC-03](../FINDINGS.md#ec-03) and [EC-12](../FINDINGS.md#ec-12); proposals [B1](../PROPOSED-CHANGES.md#b1) and [B3](../PROPOSED-CHANGES.md#b3) | [Part 2](RESULTS.md#part-2) |
| 3 | Rank correlations between the 13 NCL rankings and other diseases' rankings | Finding [EC-01](../FINDINGS.md#ec-01) | [Part 3](RESULTS.md#part-3) |
| 4 | The records that look wrong, with their identifiers | Finding [EC-13](../FINDINGS.md#ec-13); proposals [A1](../PROPOSED-CHANGES.md#a1) to [A4](../PROPOSED-CHANGES.md#a4) | [Part 4](RESULTS.md#part-4) |
| 5 | Levacetylleucine's nodes and links in the graph | Finding [EC-03](../FINDINGS.md#ec-03) | [Part 5](RESULTS.md#part-5) |
| 6 | The highest PubMed number cited on links around each NCL and the CLN3 gene | Finding [EC-16](../FINDINGS.md#ec-16) | [Part 6](RESULTS.md#part-6) |

Part 2 counts approved pairs that are not training examples and prints what Every Cure's dataset cards say about them. Whether these pairs are left out of training on purpose is one of the [questions for Every Cure](../REPORT.md#questions-for-every-cure).

## Inputs other than Every Cure's files

- **`expected.json`:** the values the study's pages state, used only for the comparison.
- **One list of disease IDs:** to print the on-label pairs for lysosomal storage diseases, the script needs to know which diseases are lysosomal, and Every Cure's disease list has no such category. So the script carries a list of 185 disease IDs: the term "lysosomal storage disease" (`MONDO:0002561`) and everything below it in the MONDO disease ontology, release of 3 Nov 2026. The list only selects which rows one table shows.
- **Network access:** apart from the downloads, the script contacts nothing.

## Files in this folder

| File | What it is |
|---|---|
| `check_everycure_files.py` | The script. One file, readable from top to bottom; each part is one function whose first lines say what it checks and which columns it uses |
| `expected.json` | The values the study's pages state, each with the section, finding or proposal that states it, and the sha256 of every file read |
| `results.json` | The output of the last run: every value, every comparison and the exact records behind each finding |
| [`RESULTS.md`](RESULTS.md) | The same run as a readable page |

## Release scope and license of Every Cure's files

- **One release:** everything here describes the release of 9 Nov 2026. To check a newer release, change the revisions in `DATASETS` at the top of the script and run it; values that changed show as DIFFERS.
- **Terms of use:** the matrix-scores dataset states no license. The script downloads the files to your own machine and does not redistribute them; `results.json` and `RESULTS.md` quote individual values from them. Licenses for the rest of this repository are in [`../LICENSE-DATA.md`](../LICENSE-DATA.md).
