# Curated CLN3 links in the format of Every Cure's knowledge graph

Each row of `cln3_links.csv` is one sourced finding about CLN3 disease, written as a link in the format of Every Cure's knowledge graph. The set has 108 links joining 92 nodes, and 87 of the links are new to the graph. Its main uses are as candidate links for a knowledge graph, after an expert read, and as a test of whether a graph holds recent CLN3 biology.

## Motivation

Every Cure's knowledge graph is the network of facts its drug-repurposing model, MATRIX, learns from: things such as drugs, genes and diseases, joined by links, each with its source. The graph calls a link an "edge". The graph lacks most recent findings about CLN3 disease, one of the Batten diseases ([`../graph-gaps/`](../graph-gaps/README.md)). This set writes 108 such findings as links, with the graph's own identifiers and relation names, so that they can be checked and, if found sound, added. Each link carries a word-for-word quote from its source. Most of the links are new to the graph: 87 of the 108 join pairs that the graph (release of 9 Nov 2026) does not join.

## Composition

**Files:**

- `cln3_links.csv`: the 108 links, 43 columns.
- `cln3_links.jsonl`: the same links and field names, one JSON object per line, with empty values left out.
- `cln3_nodes.jsonl`: the 92 things the links join, with their identifiers, names, categories and whether Every Cure's graph has them.

### Columns of `cln3_links.csv`

| Columns | Meaning and values |
|---|---|
| `edge_id` | `CLN3-E001` to `CLN3-E108` |
| `edge_type` | `drug_tested`, `gene_gene`, `gene_process`, `disease_phenotype`, `disease_chemical`, `chemical_gene`, `gene_chemical` |
| `scope` | `cln3`, or `bmp_axis_context` for the five context links |
| `subject`, `object`, each with `_name` and `_category` | The two things joined: identifier (NCBIGene, MONDO, HP, GO, CHEBI), name and Biolink category. Biolink is the shared vocabulary of categories and relations that the graph uses |
| `predicate` | The Biolink relation. Drug links use only `in_preclinical_trials_for` (cells or animals), `in_clinical_trials_for` (a trial in patients) and `studied_to_treat` (case reports and series) |
| `object_aspect_qualifier`, `object_direction_qualifier` | For `affects` links: what changes (`transport`, `activity`, `abundance`, `expression`) and which way (`increased`, `decreased`). They state the gene's normal effect. `subject_aspect_qualifier` is always empty |
| `finding_direction` | The finding as observed, for example "increased in CLN3 deficiency" |
| `tested_effect_direction`, `max_research_phase`, `not_a_treats_claim`, `combination_with` | Drug links only: `improved`, `mixed` or `no_effect`; the research phase; always `true`; the second drug of a combination |
| `source`, `source_link`, `source_citation`, `year` | PubMed or trial-registry number, a link that opens, citation, year |
| `quote`, `quote_location`, `quote_source` | The quote (at most 426 characters), where it stands in the source, and whether it came from the `fulltext`, the `abstract` or a `registry` record |
| `quote_shortened` | `yes` on the 2 links (`CLN3-E059`, `CLN3-E077`) whose quotes from closed papers are shortened to under 30 words, marked `[...]`; `no` otherwise |
| `quote_file_sha256`, `quote_verified`, `fulltext_checked` | Checksum of the text file the quote check searched; `yes` on all 108; whether the full text was read |
| `evidence_label` | `experimental`, `experimental_replicated` (a second lab, cited), `clinical` (measured in patients), `clinical_consensus`, `abstract_only`, `preprint` (not peer reviewed) |
| `model_type`, `model_detail` | `cell`, `animal`, `patient`, `in_vitro` or several joined by `;`, and a description |
| `supporting_source`, `supporting_quote`, `supporting_quote_verified` | A second source or quote, on 7 links |
| `everycure_held`, `everycure_match` | `no`, or `exact` when the graph already joins the pair with the same kind of relation, and then that link's relation and source |
| `subject_in_everycure_graph`, `object_in_everycure_graph` | Whether the graph has the node at all |
| `knowledge_level`, `agent_type`, `primary_knowledge_source` | `knowledge_assertion`; `automated_agent` (an AI agent curated it); a placeholder source name that is not registered anywhere |
| `notes` | Caveats |

### Counts by kind of link

Counted from the file.

| Kind of link | Links | New to the graph |
|---|---|---|
| Drug tested in CLN3 (46 drugs) | 63 | 45 |
| Gene to gene | 17 | 15 |
| Gene to process or function | 8 | 8 |
| Disease to clinical feature | 8 | 7 |
| Chemical to disease | 7 | 7 |
| Gene and chemical | 5 | 5 |
| All | 108 | 87 |

The links come from 47 sources. Most drug links report an improvement, and most come from cell studies (45 improved, 10 mixed, 8 no effect; 39 in cells, 16 in animals, 8 in patients). Most links rest on experiments in cells or animals (evidence labels: 80 experimental, 5 replicated, 8 clinical, 8 clinical consensus, 6 abstract only, 1 preprint).

The set holds no personal data.

## Collection process

An AI tool wrote the links for us: a Claude Code agent running Anthropic's Claude Opus 5.5, under rules fixed before the first link was written. Whether this agent had seen any model rank is not recorded; no link uses a rank. The rules:

- Each link has the CLN3 gene or CLN3 disease at one end, except five context links on the enzymes that make and break down the lipid BMP (bis(monoacylglycero)phosphate).
- Each rests on a source's own data, not on a review. Clinical features may cite an expert consensus, labeled as such.
- Links about one gene variant, or about any patient, are excluded.
- A script must find each quote word for word in the source text, or the build fails.

The drug links come from rows of the CLN3 tried-drug table ([`../tried-drugs/`](../tried-drugs/README.md)). Three links come from a comparison with another group's Batten disease curation in the public graph PrimeKG-Plus. Claude Opus 5.5 and Claude Sonnet 5.5 took the quotes from full texts wherever the full text could be obtained. Of the 108 quotes, 101 come from full texts, 6 from abstracts and 1 from a trial-registry record.

## Preprocessing, cleaning and labeling

The build script that writes the links, `build_edges.py` in [`../../analysis/knowledge-graph-audit/scripts/`](../../analysis/knowledge-graph-audit/scripts/), checks each node against Every Cure's graph, looks up each source in PubMed, runs the word-for-word quote check, and marks whether the graph already holds the link. A link counts as held when the graph joins the same two nodes with the same kind of relation.

The file in this folder is built by [`../build_data.py`](../build_data.py), which copies the rows unchanged, with three exceptions. It shortens the two quotes from closed papers, leaves out the two columns that name our local copies of papers, and replaces references to unpublished notes with plain words.

## Uses

### Intended uses

Use the links as candidates for a knowledge graph, after an expert read, or as a test of whether a graph holds recent CLN3 biology. **Drug links say "tested", never "treats".** Most come from cell screens with a single readout, and training a model to treat them as "treats" labels would misread them. That is why each carries `not_a_treats_claim = true` and its direction of effect.

### Known limits

- **Review:** no disease expert has reviewed the set. The script proves that a quote is in its source, not that it supports the link; the agent judged that.
- **Abstracts and a dissertation:** six drug links rest on an abstract, and one context link on a dissertation, labeled `preprint`.
- **Missing citations:** two links (`CLN3-E106`, `CLN3-E108`) have an empty citation and year.
- **"New to the graph"** looks at direct links only, and does not judge what an existing link says.
- **Other organisms:** a few links rest on worm, fly or yeast experiments, placed on the human gene or disease; `model_detail` names the organism.
- **Few negative results:** 8 of the 63 drug links report no effect.

## Distribution

The files are part of this repository, as CSV and JSON Lines. Our curation is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The quotes remain their publishers': they are short quotations for scholarly comment, each with its source. Cite this repository from its [`CITATION.cff`](../../CITATION.cff), and the original paper for any quote.

## Maintenance

The authors of this repository maintain the set. Errors can be reported as issues on this repository.
