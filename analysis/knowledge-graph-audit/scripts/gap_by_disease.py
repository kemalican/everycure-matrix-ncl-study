#!/usr/bin/env python3
"""Knowledge-graph audit: per NCL disease (and the CLN3 gene), which of the dated NCL facts (benchmark v0
track 3) Every Cure's knowledge graph (release of 2026-11-09, one-hop extracts) holds and which it lacks, with
the source years of the lacking facts.

Usage: python3 scripts/gap_by_disease.py      (from knowledge-graph-audit/)

Reuses track 3's scorer unchanged (lysosomal-benchmark/v0/scripts/score_track3.py, score()). Offline. Writes no
Every Cure edge: only fact IDs from the benchmark and counts.

Writes:
  out/gap_by_disease.csv   one row per disease plus a CLN3-gene row: facts, held, lacking, recall, lacking by year bin
  out/gap_facts.csv        one row per fact: held or lacking (fact fields copied from track 3, without notes)
  out/gap_summary.json     the scorer's full result plus the year profile of the lacking facts
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, ".."))
V0S = os.path.abspath(os.path.join(WS, "..", "..", "lysosomal-benchmark", "v0", "scripts"))
sys.path.insert(0, V0S)
from common import DATA, DISEASES, EVERYCURE_RAW, read_csv  # noqa: E402
from score_track3 import YEAR_BINS, score  # noqa: E402

OUT = os.path.join(WS, "out")


def year_bin(y):
    if not y:
        return "year unknown"
    y = int(y)
    return next(l for lo, hi, l in YEAR_BINS if lo <= y <= hi)


def load_extracts():
    edges, nodes, files = [], {}, []
    for did, _, _, mondo, _ in DISEASES:
        p = os.path.join(EVERYCURE_RAW, f"EVERYCURE_2026-11-09_kg-edges_{did}_{mondo.replace(':', '-')}.json")
        g = json.load(open(p))
        edges += g["edges"]; nodes.update(g["nodes"]); files.append(os.path.basename(p))
    p = os.path.join(EVERYCURE_RAW, "EVERYCURE_2026-11-09_kg-edges_CLN3-gene_NCBIGene-1201.json")
    g = json.load(open(p))
    edges += g["edges"]; nodes.update(g["nodes"]); files.append(os.path.basename(p))
    return edges, nodes, files


def main():
    os.makedirs(OUT, exist_ok=True)
    edges, nodes, files = load_extracts()
    res = score(edges, nodes, gene_centered=("CLN3",))
    held = set(res["held_fact_ids"])
    facts = read_csv(os.path.join(DATA, "track3", "facts.csv"))
    bins = [l for *_, l in YEAR_BINS] + ["year unknown"]

    # Extra view for the CLN3 gene: is each CLN3-disease pathway gene linked to the CLN3 gene node itself?
    gene_nbrs = collections.defaultdict(set)
    g = json.load(open(os.path.join(EVERYCURE_RAW, "EVERYCURE_2026-11-09_kg-edges_CLN3-gene_NCBIGene-1201.json")))
    for e in g["edges"]:
        gene_nbrs[e["subject"]].add(e["object"]); gene_nbrs[e["object"]].add(e["subject"])
    cln3_nbrs = gene_nbrs["NCBIGene:1201"]

    rows, per = [], collections.defaultdict(lambda: collections.Counter())
    lacking_genes = collections.defaultdict(list)
    for f in facts:
        unit = f["disease"] or ("CLN3 gene" if f["gene"] == "CLN3" else f"{f['gene']} gene")
        checkable = not (f["kind"] == "key_finding" and f["gene"] != "CLN3")
        ok = f["id"] in held
        b = year_bin(f["source_year"])
        rows.append({"fact_id": f["id"], "unit": unit, "kind": f["kind"], "disease": f["disease"], "mondo": f["mondo"],
                     "gene": f["gene"], "ncbi_gene": f["ncbi_gene"], "source": f["source"],
                     "source_pmid": f["source_pmid"], "source_year": f["source_year"], "year_bin": b,
                     "status": ("held" if ok else "lacking") if checkable else "not_checkable",
                     "cln3_gene_linked": ("yes" if f["ncbi_gene"] in cln3_nbrs else "no") if f["disease"] == "CLN3" else ""})
        if not checkable:
            per[unit]["not_checkable"] += 1
            continue
        per[unit]["facts"] += 1
        per[unit]["held"] += ok
        if not ok:
            per[unit]["lacking"] += 1
            per[unit]["lacking:" + b] += 1
            per[unit]["lacking_2018_on"] += bool(f["source_year"]) and int(f["source_year"]) >= 2018
            lacking_genes[unit].append(f["gene"])
        per[unit]["facts:" + b] += 1
        if f["disease"] == "CLN3" and f["kind"] == "pathway_gene":
            per[unit]["pathway_genes_linked_to_cln3_gene_node"] += f["ncbi_gene"] in cln3_nbrs

    order = [d[0] for d in DISEASES] + sorted(u for u in per if u not in {d[0] for d in DISEASES})
    out = []
    for u in order:
        c = per[u]
        r = {"unit": u, "mondo": next((d[3] for d in DISEASES if d[0] == u), ""), "facts": c["facts"], "held": c["held"],
             "lacking": c["lacking"], "recall": round(c["held"] / c["facts"], 3) if c["facts"] else "",
             "not_checkable": c["not_checkable"]}
        for b in bins:
            r["lacking_" + b.replace(" ", "_")] = c["lacking:" + b]
        r["lacking_2018_on"] = c["lacking_2018_on"]
        r["lacking_genes"] = ";".join(sorted(set(lacking_genes[u])))
        out.append(r)
    tot = collections.Counter()
    for u in order:
        tot.update(per[u])
    trow = {"unit": "ALL", "mondo": "", "facts": tot["facts"], "held": tot["held"], "lacking": tot["lacking"],
            "recall": round(tot["held"] / tot["facts"], 3), "not_checkable": tot["not_checkable"]}
    for b in bins:
        trow["lacking_" + b.replace(" ", "_")] = tot["lacking:" + b]
    trow["lacking_2018_on"] = tot["lacking_2018_on"]
    trow["lacking_genes"] = ""
    out.append(trow)

    with open(os.path.join(OUT, "gap_by_disease.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    with open(os.path.join(OUT, "gap_facts.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    year_profile = {b: {"facts": tot["facts:" + b], "lacking": tot["lacking:" + b]} for b in bins}
    summ = {k: v for k, v in res.items() if k != "held_fact_ids"}
    summ.update({"extracts_read": files, "edges_read": len(edges), "lacking_year_profile": year_profile,
                 "cln3_pathway_genes_linked_to_cln3_gene_node": per["CLN3"]["pathway_genes_linked_to_cln3_gene_node"]})
    json.dump(summ, open(os.path.join(OUT, "gap_summary.json"), "w"), indent=1)
    # provenance sidecars
    root = os.path.abspath(os.path.join(WS, "..", "..", "..", ".."))
    sys.path.insert(0, os.path.join(root, "scripts"))
    from provenance import write_sidecar
    ins = [(os.path.join(EVERYCURE_RAW, f), "Every Cure KG 2026-11-09") for f in files]
    ins += [os.path.join(DATA, "track3", "facts.csv"), os.path.join(V0S, "score_track3.py")]
    for f in ("gap_by_disease.csv", "gap_facts.csv", "gap_summary.json"):
        write_sidecar(os.path.join(OUT, f), ins, os.path.abspath(__file__), "python3 scripts/gap_by_disease.py",
                      agent="deterministic script")
    for r in out:
        print(r["unit"], r["facts"], r["held"], r["lacking"], r["recall"],
              {b: r["lacking_" + b.replace(" ", "_")] for b in bins}, r["lacking_2018_on"])
    print("year profile:", year_profile)
    print("CLN3 pathway genes linked to the CLN3 gene node:", per["CLN3"]["pathway_genes_linked_to_cln3_gene_node"])


if __name__ == "__main__":
    main()
