#!/usr/bin/env python3
"""Graph-link audit for the lysosomal-mechanisms check.

For the 13 NCLs, the 17 other lysosomal diseases and the parent entry "Gaucher disease": how many
direct links each has in Every Cure's knowledge graph (release of 2026-11-09), of what kind and from
which source, how many linked nodes are lysosome-relevant (LYSO_TERMS), how many linked genes are on the shared
lysosomal gene list, and how many links tie a drug to the disease as a treatment. Then, across the 30
diseases, the Spearman correlation of linked genes (and linked list genes) with the disease's main-view
median percentile (exploratory; permutation p, two-sided, 20,000 permutations, seed 20261127).

Direct links are only part of what a graph model uses; this describes raw material, not reasoning.
Inputs: datasets/everycure/EVERYCURE_2026-11-09_kg-edges_*.json (pulled by the other-NCLs
check's kg_links.py and by kg_pull_lsd.py), ../data/pathway_gene_sets.csv, ../out/cluster_tests.csv,
the training labels. Outputs: ../out/kg_audit.csv, ../out/kg_audit.json. Usage: python3 kg_audit.py
"""
import collections
import csv
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lysosomal_tests import BASE, RAW, NCL, LSD_BRAIN, LSD_BODY, LSD_MIXED, SEED  # noqa: E402

GENE_CATS = {"biolink:Protein", "biolink:Gene", "biolink:Polypeptide", "biolink:GenomicEntity"}
DRUG_CATS = {"biolink:Drug", "biolink:SmallMolecule", "biolink:ChemicalEntity", "biolink:MolecularMixture"}
PHENO_CATS = {"biolink:PhenotypicFeature", "biolink:Behavior"}
TREATS = re.compile(r"treat", re.I)
# Lysosome-relevant links are counted as well as totals: a linked node that is
# not a gene counts when its name matches one of these terms.
LYSO_TERMS = re.compile(r"lysosom|autophag|endosom|lipofuscin|ceroid|sphingo|ceramide|glucosylcer|glucocerebros|ganglioside|"
                        r"cholesterol|storage|lipid accum|mannose.6|mtor|tfeb|v-atpase|vacuol|cathepsin", re.I)


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def ranks(x):
    x = np.asarray(x, dtype=float)
    o = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[o] = np.arange(len(x))
    for v in np.unique(x):          # average ties
        m = x == v
        r[m] = r[m].mean()
    return r


def spearman(a, b, reps=20000):
    ra, rb = ranks(a), ranks(b)
    rho = float(np.corrcoef(ra, rb)[0, 1])
    rng = np.random.default_rng(SEED)
    null = np.array([np.corrcoef(ra, rng.permutation(rb))[0, 1] for _ in range(reps)])
    p = min(1.0, 2 * (min((null <= rho).sum(), (null >= rho).sum()) + 1) / (reps + 1))
    return rho, p


def main():
    listed = {r["gene_symbol"].strip().upper() for r in csv.DictReader(open(os.path.join(BASE, "data", "pathway_gene_sets.csv")))}
    lyso = {r["gene_symbol"].upper() for r in csv.DictReader(open(os.path.join(BASE, "data", "kegg_gene_sets.csv"))) if r["role"] == "net"}
    drugged = {r["gene"] for r in csv.DictReader(open(os.path.join(BASE, "data", "drug_gene_actions.csv")))}
    med = {r["target"]: float(r["median_percentile"]) for r in csv.DictReader(open(os.path.join(BASE, "out", "cluster_tests.csv")))
           if r["view"] == "evidence" and r["median_percentile"]}
    pvals = {r["target"]: r["p_two_sided"] for r in csv.DictReader(open(os.path.join(BASE, "out", "cluster_tests.csv")))
             if r["view"] == "evidence"}
    pos = collections.Counter()
    for r in csv.DictReader(open(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv"))):
        if r["is_known_positive"] == "True":
            pos[r["disease"]] += 1
    cls = {**{n: "NCL" for n in NCL}, **{n: "LSD_BRAIN" for n in LSD_BRAIN}, **{n: "LSD_BODY" for n in LSD_BODY},
           **{n: "LSD_MIXED" for n in LSD_MIXED}, "GAUCHER-parent": "parent entry"}
    rows, pulls = [], []
    for lab in list(cls):
        fs = glob.glob(os.path.join(RAW, f"EVERYCURE_2026-11-09_kg-edges_{lab}_MONDO-*.json"))
        if not fs:
            print(lab, "no pull on file")
            continue
        d = json.load(open(fs[0]))
        pulls.append((fs[0], "Every Cure knowledge graph, 9 Nov 2026 release (kg_links.py, kg_pull_lsd.py)"))
        mondo, edges, nodes = d["mondo"], d["edges"], d["nodes"]
        cats, srcs = collections.Counter(), collections.Counter()
        genes, drugs, treat_drugs, phenos, lyso_nodes = set(), set(), set(), set(), set()
        for e in edges:
            o = e["object"] if e["subject"] == mondo else e["subject"]
            n = nodes.get(o, {"name": o, "category": "?"})
            cats[n["category"]] += 1
            srcs[(e.get("primary_knowledge_source") or "").replace("infores:", "")] += 1
            if n["category"] in GENE_CATS and o.startswith("NCBIGene:"):
                genes.add((n.get("name") or o).split()[0].upper())
            elif n["category"] in DRUG_CATS:
                drugs.add(o)
                if TREATS.search(e["predicate"]):
                    treat_drugs.add(o)
            elif n["category"] in PHENO_CATS:
                phenos.add(o)
            if not (n["category"] in GENE_CATS and o.startswith("NCBIGene:")) and LYSO_TERMS.search(n.get("name") or ""):
                lyso_nodes.add(n.get("name"))
        ne = len(edges)
        rows.append({"disease": lab, "class": cls[lab], "mondo": mondo, "training_positives": pos.get(lab, 0),
                     "direct_links": ne, "linked_genes": len(genes), "linked_list_genes": len(genes & listed),
                     "list_genes_linked": ";".join(sorted(genes & listed)),
                     "linked_lysosome_pathway_genes": len(genes & lyso),
                     "lysosome_pathway_genes_with_an_approved_drug": len(genes & lyso & drugged),
                     "lysosome_pathway_genes_linked": ";".join(sorted(genes & lyso)),
                     "linked_lysosome_related_other_nodes": len(lyso_nodes),
                     "linked_drugs_chemicals": len(drugs), "drugs_linked_as_treatment": len(treat_drugs),
                     "linked_phenotypes": len(phenos),
                     "share_primekg": round(srcs.get("primekg", 0) / ne, 3) if ne else "",
                     "share_semmeddb": round(srcs.get("semmeddb", 0) / ne, 3) if ne else "",
                     "main_view_median_percentile": med.get(lab, ""),
                     "main_view_position_of_1748": round(med[lab] * 1748) if lab in med else "",
                     "main_view_p": pvals.get(lab, ""), "raw_file": os.path.basename(fs[0])})
    panel = [r for r in rows if r["class"] != "parent entry" and r["main_view_median_percentile"] != ""]
    corr = {}
    for k in ("linked_genes", "linked_list_genes", "linked_lysosome_pathway_genes", "linked_lysosome_related_other_nodes", "direct_links", "drugs_linked_as_treatment"):
        rho, p = spearman([r[k] for r in panel], [r["main_view_median_percentile"] for r in panel])
        corr[k] = {"spearman_rho_with_main_view_percentile": round(rho, 3), "p_two_sided": round(p, 4), "diseases": len(panel)}
    ncl = [r for r in rows if r["class"] == "NCL"]
    ncl_median = {k: float(np.median([r[k] for r in ncl])) for k in
                  ("direct_links", "linked_genes", "linked_list_genes", "linked_lysosome_pathway_genes", "linked_lysosome_related_other_nodes", "linked_drugs_chemicals", "drugs_linked_as_treatment")}
    out = os.path.join(BASE, "out")
    with open(os.path.join(out, "kg_audit.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "kg_audit.json"), "w") as fh:
        json.dump({"rows": rows, "correlations": corr, "ncl_median": ncl_median,
                   "note": "Lower percentile = better rank, so a negative rho means more links go with better ranks."},
                  fh, indent=1)
    inputs = [os.path.join(BASE, "data", x) for x in ("pathway_gene_sets.csv", "kegg_gene_sets.csv", "drug_gene_actions.csv")]
    inputs += [os.path.join(BASE, "out", "cluster_tests.csv"), (os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv"), "Every Cure MATRIX training labels, 9 Nov 2026 release (training_labels.py)")] + pulls
    for name in ("kg_audit.csv", "kg_audit.json"):
        write_provenance(os.path.join(out, name), inputs, {"seed": SEED, "spearman_reps": 20000})
    for r in rows:
        print(f"{r['disease']:15} {r['class']:12} pos={r['training_positives']:>2} links={r['direct_links']:>5} genes={r['linked_genes']:>4} "
              f"list={r['linked_list_genes']:>3} lysoG={r['linked_lysosome_pathway_genes']:>3} lysoN={r['linked_lysosome_related_other_nodes']:>3} drugs={r['linked_drugs_chemicals']:>4} treat={r['drugs_linked_as_treatment']:>3} "
              f"primekg={r['share_primekg']} pos1748={r['main_view_position_of_1748']}")
    print("NCL median", ncl_median)
    print(json.dumps(corr, indent=1))


if __name__ == "__main__":
    main()
