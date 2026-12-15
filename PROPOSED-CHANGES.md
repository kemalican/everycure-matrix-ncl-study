# Proposed changes to Every Cure's data

Every Cure's public data contains records that look wrong, and several bear on the lysosomal and Batten diseases. This page is the one home of each proposed correction. For each record it gives what is wrong, why it matters, its identifiers, the part of the reproduce script that checks it and, where the list is long, a CSV in [`proposed-changes/`](proposed-changes/). It also offers two datasets and asks one question.

Four terms recur. A **training example** is a drug-disease pair that the model is told is a real treatment or a real non-treatment; the scores file calls them known positives and known negatives. The **knowledge graph** is Every Cure's network of links between drugs, genes and diseases, in which each thing is a **node**. The **indications list** is Every Cure's hand-curated table of approved (on-label) and off-label drug uses. **MONDO** is the disease classification whose identifiers Every Cure uses.

## Summary of the proposals

- **Wrong training examples.** Two training examples may teach the model a treatment that does not exist, in diseases with almost no examples. A tuberculosis antibiotic is one of only four examples for Gaucher disease type 1 ([A2](#a2)). A Gaucher drug may be one of only two for Fabry disease ([B2](#b2)).
- **Approvals misstated.** The graph says cerliponase alfa, approved only for CLN2 disease, treats CLN3 and other Batten diseases ([A1](#a1)). A Fabry treatment approved in the US is marked not approved there ([A3](#a3)). Three lysosomal treatments are listed as approved for diseases they do not treat ([A4](#a4)).
- **Records that contradict each other.** For nine pairs, the indications list says the drug is used for the disease, while the model was taught that it does not treat it ([B1](#b1)).
- **A pattern no single record explains.** Approved lysosomal treatments that are not training examples rank lower than other approved treatments in the same position ([B3](#b3)).
- **Contributions offered.** 87 sourced CLN3 links that the graph lacks ([C1](#c1)), 199 rows of tried-drug evidence for the Batten diseases ([C2](#c2)), and a question about the rule for off-label rows ([C3](#c3)).

**Repository of each record.** Which repository holds each record is an open question: the drug list, the disease list and the indications list are maintained separately, and the graph is built from upstream graphs. The [submission plan](#submission-plan) starts by asking where each correction belongs.

**Deliberate choices.** Some of these records may be deliberate choices in Every Cure's pipeline. Where that seems possible, the proposal says so.

**Data read.** The reproduce script, [`reproduce/check_everycure_files.py`](reproduce/check_everycure_files.py), reads every current value on this page from Every Cure's files at fixed revisions. The records themselves are in [`reproduce/results.json`](reproduce/results.json) under `records`, and the run is described in [`reproduce/RESULTS.md`](reproduce/RESULTS.md). Revisions read: matrix-scores `4a53314d0d35` (release of 9 Nov 2026), kg-edges `77c5d5e331a1` and kg-nodes `cc167d1c1e67` (graph v0.15.0), drug-list `dc75f85084ba` (13 Oct 2026 release) and indications-list `ac939696773d` (30 Jun 2026 release).

## Records that look wrong

<a id="a1"></a>

### A1. Cerliponase alfa is linked as treating 17 Batten disease terms it is not approved for

The graph claims that cerliponase alfa, an enzyme approved only for CLN2 disease, treats 17 other Batten disease terms, CLN3 among them. Anyone reading the graph sees a false treatment claim. The model does not use these links today, because they sit on a second node for the same drug. Merging the drug's three nodes would hand them to the model (see "Duplicate drug nodes" in the table).

| | |
|---|---|
| **Location** | Knowledge graph (`kg-edges`, v0.15.0), links whose source is PrimeKG, a public knowledge graph (`infores:primekg`) |
| **Current value** | The node `UMLS:C4475875` ("Cerliponase alfa", categorized as a protein) has a `biolink:treats` link in both directions (38 links) to 19 disease terms. Biolink is the shared vocabulary of relation types the graph uses. The terms are CLN1, CLN2, CLN3, CLN4, CLN5, CLN6, CLN7, CLN8, CLN10, CLN11 and CLN13; the general terms "Neuronal ceroid lipofuscinosis" and "Batten disease"; and six other terms (clinical forms, two further subtypes and one obsolete entry) |
| **Proposed** | Keep the links to CLN2 disease (`MONDO:0008769`). Remove the 17 links to other terms. The links to late infantile NCL (`MONDO:0015674`) are a judgment call for Every Cure: the FDA label names the disease "late infantile neuronal ceroid lipofuscinosis type 2 (CLN2)", but in the graph this term also groups CLN1, CLN5, CLN6, CLN7, CLN8 and CLN10 |
| **Rationale** | Cerliponase alfa is a copy of the enzyme TPP1, which is deficient in CLN2 disease. Its only approved use is CLN2 disease ([FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2017/761052lbl.pdf)). The other Batten diseases have other broken genes, and we know of no evidence that the enzyme helps them. It looks as if a link to one disease was copied to the whole family; PrimeKG groups many NCLs on one disease node, and the grouped node may have been expanded to every member |
| **Duplicate drug nodes** | The drug has three nodes in the graph. The model scores `UNII:X8R2D92QP1`, which carries the correct link to CLN2 disease from DrugCentral, a public drug database, and no link to CLN3. It lists `UMLS:C4475875` among its equivalent identifiers, yet the two are not merged. A third node, `ATC:A16AB17`, is separate again. Merging the three would put the wrong links on the scored node, so the removal should come first |
| **Check** | Part 4a of the reproduce script |
| **Data** | All 19 terms, with the proposed action for each: [`proposed-changes/cerliponase_alfa_treats_links.csv`](proposed-changes/cerliponase_alfa_treats_links.csv) |

<a id="a2"></a>

### A2. Cycloserine is a training example of a treatment for Gaucher disease

The model is taught that a tuberculosis antibiotic treats Gaucher disease. For Gaucher disease type 1, this one example is a quarter of everything the model is taught about the disease.

| | |
|---|---|
| **Location** | Scores file (`matrix-scores`), rows with `is_known_positive` true |
| **Current value** | Cycloserine (`CHEBI:40009`; drug-list entry `EC:00413`) is a known positive for six Gaucher disease terms: `MONDO:0009265` (type 1), `MONDO:0009266`, `MONDO:0009267`, `MONDO:0011945`, `MONDO:0012517` and `MONDO:0018150`. Its other 11 known positives are ten tuberculosis terms and one urinary infection term |
| **Proposed** | Remove the six Gaucher rows from the training examples |
| **Rationale** | Cycloserine is an antibiotic labeled for tuberculosis ([labels on DailyMed](https://dailymed.nlm.nih.gov/dailymed/search.cfm?labeltype=all&query=cycloserine)). We know of no evidence that it treats Gaucher disease. The scores file has no column that names a label's source, so the origin of these rows cannot be traced from the public files. The published training set draws partly on statements text-mined from the literature, one possible origin |
| **Significance** | One wrong example is a quarter of what the model is taught about Gaucher disease type 1, which has four training examples in all |
| **Check** | Part 4b of the reproduce script |
| **Data** | All 17 known positives of cycloserine: [`proposed-changes/cycloserine_known_positives.csv`](proposed-changes/cycloserine_known_positives.csv) |

<a id="a3"></a>

### A3. Agalsidase beta, approved in the US, is marked not approved there

Every Cure's drug list marks a Fabry disease treatment that is approved in the US as not approved there. Agalsidase beta has no entry of its own: it is filed under a different medicine, agalsidase alfa, which is not approved in the US.

| | |
|---|---|
| **Location** | Drug list (`drug-list`, 13 Oct 2026 release), entry `EC:00033` (translator ID `UNII:2HLC17MX9G`, DrugBank `DB15874`); indications list, row 70 (the file's index column) |
| **Current value** | One entry, `EC:00033`, is named "Agalsidase alfa", lists "Agalsidase beta" among its other names, has an empty `aggregated_with` field and is marked `NOT_APPROVED` in the US. Twenty-eight other entries record merged drugs through `aggregated_with`. The indications list uses the same entry under the name "Agalsidase beta" for Fabry disease, on-label |
| **Proposed** | Either give agalsidase beta its own entry, or mark the shared entry as approved in the US |
| **Rationale** | These are two different medicines. Agalsidase beta (Fabrazyme) is approved in the US for Fabry disease ([FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2021/103979s5309lbl.pdf)). Agalsidase alfa (Replagal) is approved in Europe ([EMA](https://www.ema.europa.eu/en/medicines/human/EPAR/replagal)) and not in the US. As it stands, a US-approved Fabry treatment appears as not approved. The merge may be deliberate; if so, the approval field is the part that looks wrong |
| **Check** | Part 4c of the reproduce script |
| **Data** | The entry and the indications-list row are in [`reproduce/results.json`](reproduce/results.json), records `4c.agalsidase.drug_list_entries` and `4c.agalsidase.indications_rows` |

<a id="a4"></a>

### A4. Three enzyme and chaperone therapies are listed for a disease they do not treat

Every Cure's indications list states three approvals that do not exist. Three treatments for Fabry and Niemann-Pick disease are listed as approved (on-label) for a disease they do not treat, and two of them land on the same unrelated disease.

**Table A4. Indications-list rows that name the wrong disease** (indications list, 30 Jun 2026 release; row numbers are the file's index column).

| Row | Drug | Disease on the list | Proposed disease | Evidence |
|---|---|---|---|---|
| 2614 | Olipudase alfa (`EC:01177`) | Achondroplasia (`MONDO:0007037`), on-label | Acid sphingomyelinase deficiency (`MONDO:0100464`), the disease the FDA label names, for its manifestations outside the brain; or Niemann-Pick disease type B (`MONDO:0011871`). The graph's DrugCentral links use types A and B (`MONDO:0009756`, `MONDO:0011871`) | [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2022/761261s000lbl.pdf) |
| 2756 | Pegunigalsidase alfa (`EC:01247`) | Factor XIII, A subunit, deficiency (`MONDO:0013187`), on-label | Fabry disease (`MONDO:0010526`) | [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2023/761161s000lbl.pdf) |
| 2377 | Migalastat (`EC:01053`) | Factor XIII, A subunit, deficiency (`MONDO:0013187`), on-label | Fabry disease (`MONDO:0010526`) | [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2018/208623lbl.pdf) |

Two Fabry disease medicines landing on the same unrelated disease suggests one error upstream. The name "Fabry disease" may have been matched to the wrong disease identifier somewhere in the pipeline, which is worth checking at the source. Every Cure's own records disagree with these rows. The graph's DrugCentral links have the right diseases for olipudase alfa and pegunigalsidase alfa, and migalastat is a known positive for Fabry disease in the scores file.

The error carries into the scores file, where the on-label flag sits on the wrong pair. Olipudase alfa carries the flag for achondroplasia (rank 1,422) and not for Niemann-Pick disease types A or B (ranks 1,220 and 1,050). Pegunigalsidase alfa carries it for factor XIII deficiency (rank 1,180) and not for Fabry disease (rank 876).

Two more rows sit under factor XIII deficiency. One is the factor XIII A-subunit product itself (row 1473, which is correct). The other is inclisiran, a cholesterol medicine (row 1876, `EC:00824`, off-label), whose two other rows are for coronary atherosclerosis and familial hypercholesterolemia. Its row here also looks out of place, but no replacement is proposed because the intended disease is unknown.

- **Check:** part 4d of the reproduce script.
- **Data:** the rows, the graph links and the score rows are in [`reproduce/results.json`](reproduce/results.json), records `4d.*`.

## Patterns that need review

<a id="b1"></a>

### B1. Nine approved or listed uses are taught to the model as non-treatments

For nine pairs, Every Cure's own records contradict each other, so in each one either the list or the training is wrong. The indications list says the drug is used for the disease, but the scores file flags the pair as a known negative: the model was taught that the drug does not treat it. Six of the pairs are marked approved (on-label) on the list, and three off-label.

**Table B1. Listed pairs that are training examples of a non-treatment.**

| Row | Drug | Disease | On the list as | In the scores file as |
|---|---|---|---|---|
| 2463 | Natalizumab | Relapsing-remitting multiple sclerosis | On-label | Known negative |
| 1343 | Epinephrine | Asthma | On-label | Known negative |
| 412 | Bendamustine | Waldenstrom macroglobulinemia | On-label | Known negative |
| 2387 | Liothyronine | Hyperthyroidism | On-label | Known negative |
| 2191 | Lubiprostone | Irritable bowel syndrome | On-label | Known negative |
| 2327 | Methscopolamine | Peptic ulcer disease | On-label | Known negative |
| 75 | Alemtuzumab | Aplastic anemia | Off-label | Known negative |
| 1765 | Hydrochlorothiazide | Calcium oxalate kidney stones | Off-label | Known negative |
| 2146 | Lithium | Major depressive disorder | Off-label | Known negative |

These pairs are outside the Batten diseases; the reproduce script finds them while counting the whole file. Each needs a judgment we have not made. In at least one, liothyronine (a thyroid hormone) for an overactive thyroid, the indications list may be the record that is wrong, not the training example.

- **Check:** part 2c of the reproduce script.
- **Data:** drug and disease identifiers in [`proposed-changes/listed_pairs_labeled_known_negative.csv`](proposed-changes/listed_pairs_labeled_known_negative.csv).

<a id="b2"></a>

### B2. Eliglustat tartrate may be a wrong training example for Fabry disease

One of only two training examples for Fabry disease may be wrong. It teaches the model that eliglustat, a Gaucher disease drug, treats Fabry disease; if that is wrong, half of what the model is taught about Fabry disease is wrong. In the scores file, eliglustat tartrate (`CHEBI:83353`) is a known positive for Fabry disease (`MONDO:0010526`); the other is migalastat (`CHEBI:135923`). The indications list has eliglustat for Gaucher disease only (`EC:00572`, `MONDO:0018150`, on-label), where it is also a known positive. We have not checked the literature for a Fabry use. If there is none, the row should go.

- **Check:** part 1 of the reproduce script, the list of training rows.
- **Data:** [`reproduce/results.json`](reproduce/results.json), record `1.training_rows_listed`.

<a id="b3"></a>

### B3. Approved lysosomal treatments rank far lower than other approved treatments

Approved lysosomal treatments that are not training examples rank lower, as a group, than other approved treatments in the same position. Across all 1,132 on-label pairs that are not training examples, the middle rank is 230 of about 1,748. The 19 among them that treat a lysosomal storage disease have a middle rank of 811. Three enzyme replacement therapies, for mucopolysaccharidosis type 7, Pompe disease and CLN2 disease, are in the bottom quarter of their disease's list. Enzyme replacement therapies are manufactured copies of the one enzyme a patient lacks.

This matters because lysosomal diseases are the kind of rare disease the model is meant to help. The 19 pairs also make a ready-made test of whether a future release has learned to recognize these treatments. Whether the 1,132 approved pairs that are not training examples are left out of training on purpose is [question 2 for Every Cure](REPORT.md#questions-for-every-cure), so we make no claim that they should be training examples. The findings behind this pattern are [EC-03](FINDINGS.md#ec-03) and [EC-12](FINDINGS.md#ec-12), and the report's discussion gives a reading of why ([`REPORT.md`](REPORT.md)).

**Table B3. The lowest-ranked approved lysosomal treatments.**

| Drug | Disease | Rank (of 1,748 ranked drugs; 1,744 for Niemann-Pick disease type C) |
|---|---|---|
| Vestronidase alfa | Mucopolysaccharidosis type 7 | 1,447 |
| Avalglucosidase alfa | Pompe disease (glycogen storage disease II) | 1,433 |
| Cerliponase alfa | CLN2 disease | 1,335 |
| Cipaglucosidase alfa | Late-onset Pompe disease | 959 |
| Laronidase | Hurler syndrome | 947 |
| Velmanase alfa | Alpha-mannosidosis | 934 |
| Laronidase | Scheie syndrome | 932 |
| Levacetylleucine | Niemann-Pick disease type C | 915 |

"Lysosomal storage disease" here means `MONDO:0002561` and the 185 terms under it in the MONDO classification. The indications list has 25 on-label pairs for these terms: the 19 above, scored without being training examples, and 6 that are training examples. It misses olipudase alfa, pegunigalsidase alfa and migalastat, which it files under a disease that is not lysosomal ([A4](#a4)).

- **Check:** part 2c of the reproduce script.
- **Data:** all 25 on-label lysosomal pairs, with their status and rank, in [`proposed-changes/approved_lysosomal_pairs.csv`](proposed-changes/approved_lysosomal_pairs.csv).

## Proposed additions

<a id="c1"></a>

### C1. 87 sourced CLN3 links that the graph does not hold

We offer 87 sourced links about CLN3 disease that the graph does not hold. [`data/cln3-links/`](data/cln3-links/README.md) holds 108 links about CLN3 in the graph's own format, each with its source, a word-for-word quote and where in the source the quote is. The graph already connects the two ends of 21 of them; the other 87 are new to it. Drug links use predicates that say a drug was tested in a model or in patients, never that it treats the disease, and each carries the direction of the result. We propose them as candidate links for review, and would rework the format to whatever the receiving graph needs.

- **Check:** the link set's datasheet says how each link and quote is verified ([`data/cln3-links/`](data/cln3-links/README.md)); finding [EC-17](FINDINGS.md#ec-17).
- **Data:** [`data/cln3-links/cln3_links.csv`](data/cln3-links/cln3_links.csv).

<a id="c2"></a>

### C2. 199 rows of tried-drug evidence for the Batten diseases

Most of what is known about approved drugs in the Batten diseases is evidence the model may have no place for: tests in cells, animals or a few patients. [`data/tried-drugs/`](data/tried-drugs/README.md) records 199 such studies, one row per study, with the result and the source. It keeps negative results on purpose: 39 rows where the drug had no effect and 3 where it made things worse. Evidence of this kind is not an approval, and most of it is not a clinical trial, so where it belongs in Every Cure's data is the first of the [questions for Every Cure](REPORT.md#questions-for-every-cure).

- **Check:** the datasheet in [`data/tried-drugs/`](data/tried-drugs/README.md).
- **Data:** [`data/tried-drugs/tried_drugs_all_ncls.csv`](data/tried-drugs/tried_drugs_all_ncls.csv).

<a id="c3"></a>

### C3. Criteria for off-label rows, with miglustat for CLN3 disease as a test case

We ask what rule makes a pair an off-label row, using miglustat for CLN3 disease as a test case. Miglustat is approved for Gaucher disease type 1 and, in the EU, for Niemann-Pick disease type C. The indications list marks it off-label for type C and has no row for CLN3 disease with any drug.

In Norway, all 19 children with CLN3 disease (all Norwegian patients under 18) had individual approval for off-label miglustat by May 2026 ([proposal ID2026_030 to Norway's system for new treatments](https://nyemetoder.no/49c626/contentassets/56522b740152484da6e166c4f5722317/id2026_030-miglustat-ved-cln3-sykdom.-forslag-.-mottatt-27.05.2026.pdf)). The proposal adds that Sweden and Denmark offer it off-label; that is the proposer's statement, and no Swedish or Danish document was opened. On 19 Oct 2026, Norway's Ordering Forum declined a national assessment because the evidence of effect was "too uncertain and limited" ([case page](https://www.nyemetoder.no/metoder/id2026_030), our translation from Norwegian).

No regulator has approved miglustat for CLN3 disease, and the model ranks it 614 of 1,748 for CLN3. We ask what the rule is for an off-label row, so that cases like this one can be judged against it.

- **Check:** the absence of a CLN3 row is in part 2a of the reproduce script; the rank is in the CLN3 rank table in [`datasets/everycure/`](datasets/everycure/README.md).
- **Data:** the sources linked above.

## Submission plan

1. Ask on Every Cure's repository where each record is maintained. The records here touch the graph's upstream sources, the training set, the drug list and the indications list.
2. Open one issue per group of records, each linking to this page and to the reproduce script.
3. Sign Every Cure's contributor agreement and open pull requests where a file in their repository holds the record.
