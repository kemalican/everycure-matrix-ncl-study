#!/usr/bin/env python3
"""What a disease is directly linked to in Every Cure's knowledge graph.

Pulls every edge of everycure/kg-edges whose subject or object is the disease's
MONDO ID, and the name and category of each node at the other end (everycure/kg-nodes),
through the Hugging Face datasets-server filter API. Saves the raw pull once under
datasets/everycure/ (append-only: an existing file is reused, never
rewritten), then writes a summary: links by category and by source, the linked
genes, the linked drugs and chemicals, and which genes on the disease's frozen
pathway list are directly linked.

Direct links are only part of what a graph model uses (it also follows paths of
two or more steps), so this describes the model's raw material, not its reasoning.

Usage: python3 kg_links.py <label, e.g. CLN2> <MONDO:id> <pathway_gene_sets.csv> <out.json>
"""
import collections
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
RAW = os.path.join(ROOT, "datasets", "everycure")
API = "https://datasets-server.huggingface.co/filter?"
GENE_CATS = {"biolink:Protein", "biolink:Gene", "biolink:Polypeptide", "biolink:GenomicEntity"}
DRUG_CATS = {"biolink:Drug", "biolink:SmallMolecule", "biolink:ChemicalEntity", "biolink:MolecularMixture"}
PHENO_CATS = {"biolink:PhenotypicFeature", "biolink:Behavior"}


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def get(**p):
    err = None
    for i in range(8):
        try:
            return json.load(urllib.request.urlopen(API + urllib.parse.urlencode(p), timeout=240))
        except Exception as e:  # 503s and rate limits are common
            err = e
            time.sleep(8 * (i + 1))
    raise err


def pull(mondo):
    rows, off, total = [], 0, None
    w = f"\"subject\"='{mondo}' OR \"object\"='{mondo}'"
    while total is None or off < total:
        d = get(dataset="everycure/kg-edges", config="default", split="train", where=w, offset=off, length=100)
        total = d["num_rows_total"]
        rows += [r["row"] for r in d["rows"]]
        off += 100
    ids = sorted({r["object"] if r["subject"] == mondo else r["subject"] for r in rows})
    names = {}
    for i in range(0, len(ids), 40):
        w = " OR ".join(f"\"id\"='{x}'" for x in ids[i:i + 40])
        d = get(dataset="everycure/kg-nodes", config="default", split="train", where=w, length=100)
        for r in d["rows"]:
            x = r["row"]
            names[x["id"]] = {"name": x.get("name"), "category": x.get("category")}
    return {"mondo": mondo, "release": "2026-11-09", "edges": rows, "nodes": names}


def main():
    label, mondo, pathway, out = sys.argv[1:5]
    raw = os.path.join(RAW, f"EVERYCURE_2026-11-09_kg-edges_{label}_{mondo.replace(':', '-')}.json")
    if os.path.exists(raw):
        data = json.load(open(raw))
    else:
        data = pull(mondo)
        json.dump(data, open(raw, "w"))
    edges, nodes = data["edges"], data["nodes"]

    def other(r):
        return r["object"] if r["subject"] == mondo else r["subject"]

    cats, srcs = collections.Counter(), collections.Counter()
    genes, drugs, phenos = {}, {}, set()
    for r in edges:
        o = other(r)
        n = nodes.get(o, {"name": o, "category": "?"})
        cats[n["category"]] += 1
        srcs[(r.get("primary_knowledge_source") or "").replace("infores:", "")] += 1
        how = f'{(r.get("primary_knowledge_source") or "").replace("infores:", "")}:{r["predicate"].replace("biolink:", "")}'
        if n["category"] in GENE_CATS and o.startswith("NCBIGene:"):
            genes.setdefault(n["name"], set()).add(how)
        elif n["category"] in DRUG_CATS:
            drugs.setdefault(n["name"], set()).add(how)
        elif n["category"] in PHENO_CATS:
            phenos.add(n["name"])
    # Node names for genes read like "CLN5 protein, human"; take the first token as the symbol.
    linked_symbols = {name.split()[0].upper() for name in genes}
    pw = [r["gene_symbol"].upper() for r in csv.DictReader(open(pathway))] if os.path.exists(pathway) else []
    n_edges = len(edges)
    summary = {
        "disease": label, "mondo": mondo, "raw_file": os.path.relpath(raw, ROOT), "n_edges": n_edges,
        "share_phenotype_edges": round(sum(v for k, v in cats.items() if k in PHENO_CATS) / n_edges, 3) if n_edges else None,
        "share_gene_edges": round(sum(v for k, v in cats.items() if k in GENE_CATS) / n_edges, 3) if n_edges else None,
        "share_drug_edges": round(sum(v for k, v in cats.items() if k in DRUG_CATS) / n_edges, 3) if n_edges else None,
        "n_unique_phenotypes": len(phenos), "n_linked_genes": len(genes), "n_linked_drugs_chemicals": len(drugs),
        "by_category": dict(cats.most_common()), "by_source": dict(srcs.most_common()),
        "linked_genes": {k: sorted(v) for k, v in sorted(genes.items())},
        "linked_drugs_chemicals": {k: sorted(v) for k, v in sorted(drugs.items())},
        "pathway_genes": len(pw),
        "pathway_genes_directly_linked": sorted(set(pw) & linked_symbols),
        "pathway_genes_not_linked": sorted(set(pw) - linked_symbols),
    }
    with open(out, "w") as f:
        json.dump(summary, f, indent=1)
    inputs = [(raw, "Every Cure knowledge graph, 9 Nov 2026 release (Hugging Face everycure/kg-edges and kg-nodes)")]
    if os.path.exists(pathway):
        inputs.append(pathway)
    write_provenance(out, inputs, {"disease": label, "mondo": mondo})
    print(label, n_edges, "edges; phenotype share", summary["share_phenotype_edges"], "; genes", len(genes),
          "; pathway genes linked", len(summary["pathway_genes_directly_linked"]), "of", len(pw))


if __name__ == "__main__":
    main()
