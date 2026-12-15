#!/usr/bin/env python3
"""Brain-matched controls for the lysosomal-mechanisms check.

Question: when a brain disease's own biology is taken from a source that does not come from drugs
(Open Targets genetic evidence; KEGG disease pathways), do drugs acting on those genes rank better
for that disease than for the other brain diseases? And does that hold once every target of the
disease's own training examples is removed, which is the NCLs' situation?

Tests per gene set (target clusters as in lysosomal_tests.py, two-sided, +1 correction; 20,000 draws
by default, seeded per test from lysosomal_tests.py's SEED, 20261127):
  T1  own disease against chance
  T2  own disease minus the other seven brain diseases, against the same difference for all clusters (primary)
  T3  as T2, without clusters holding a target of the disease's known treatments (training-label positives)
each with exact-drug-set clusters and with overlapping clusters merged (Jaccard of drug sets >= 0.5).
Also: the same-direction known-treatment control against the other brain diseases only, merged clusters.

Inputs: Every Cure score files and training labels (datasets/everycure/), Open Targets
genetic-evidence targets (datasets/opentargets/), KEGG pathways (datasets/kegg/),
../data/drug_gene_actions.csv. Outputs: ../out/brain_controls.csv, ../out/brain_controls.json.
Usage: python3 brain_controls.py [--reps 20000]
"""
import argparse
import csv
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lysosomal_tests import BASE, RAW, ROOT, MIN_UNITS, load, two_sided, bh  # noqa: E402

BRAIN = ["PARKINSON", "ALZHEIMER", "MS", "EPILEPSY", "HUNTINGTON", "DRAVET", "RETT", "SMA2"]
PRIMARY = ["PARKINSON", "ALZHEIMER", "MS", "EPILEPSY"]
OT_DIR = os.path.join(ROOT, "datasets", "opentargets")
KEGG_DIR = os.path.join(ROOT, "datasets", "kegg")
KEGG = {"PARKINSON": "KEGG_2026-11-28_pathway_hsa05012.txt", "ALZHEIMER": "KEGG_2026-11-28_pathway_hsa05010.txt",
        "HUNTINGTON": "KEGG_2026-11-27_pathway_hsa05016.txt"}
OT_FILE = {"MS": "EFO_0803536"}   # Open Targets disease ID in the file name, where it differs from the default pattern
TOP_N = 100


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def ot_genes(dis):
    pat = os.path.join(OT_DIR, f"OPENTARGETS_26.09_genetic-association-targets_{dis}_{OT_FILE.get(dis, '')}*.json")
    f = sorted(glob.glob(pat))[0]
    rows = json.load(open(f))["rows"]
    ga = [(r["target"]["approvedSymbol"].upper(), next((t["score"] for t in r["datatypeScores"] if t["id"] == "genetic_association"), 0.0))
          for r in rows]
    ga = sorted([g for g in ga if g[1] > 0], key=lambda g: (-g[1], g[0]))[:TOP_N]
    return [g for g, _ in ga], os.path.basename(f)


def kegg_genes(fname):
    text = open(os.path.join(KEGG_DIR, fname)).read()
    block = re.search(r"^GENE\s+(.*?)^(?=[A-Z_]+\s)", text, re.S | re.M).group(1)
    return sorted({m.group(1).upper() for m in re.finditer(r"^\s*\d+\s+([^;\s]+);", "            " + block, re.M)})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=20000)
    a = ap.parse_args()
    R = load()
    ranked_anywhere = set().union(*[set(R[n]["rank"]) for n in R])
    act = {}
    for r in csv.DictReader(open(os.path.join(BASE, "data", "drug_gene_actions.csv"))):
        if r["ec_id"] in ranked_anywhere:
            act.setdefault(r["ec_id"], {})[r["gene"]] = r["direction"]
    gene_drugs = {}
    for ec in sorted(act):
        for g in act[ec]:
            gene_drugs.setdefault(g, set()).add(ec)
    by_set = {}
    for g in sorted(gene_drugs):
        by_set.setdefault(frozenset(gene_drugs[g]), []).append(g)
    exact = [{"genes": set(gs), "drugs": set(ds)} for ds, gs in sorted(by_set.items(), key=lambda kv: kv[1][0])]

    # merged clusters: join clusters whose drug sets overlap by Jaccard >= 0.5 (union-find)
    parent = list(range(len(exact)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    drug_cl = {}
    for i, c in enumerate(exact):
        for e in c["drugs"]:
            drug_cl.setdefault(e, []).append(i)
    for i, c in enumerate(exact):
        for j in sorted({j for e in c["drugs"] for j in drug_cl[e] if j > i}):
            d = exact[j]["drugs"]
            if len(c["drugs"] & d) / len(c["drugs"] | d) >= 0.5:
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(exact)):
        groups.setdefault(find(i), []).append(i)
    merged = [{"genes": set().union(*[exact[i]["genes"] for i in ix]), "drugs": set().union(*[exact[i]["drugs"] for i in ix])}
              for _, ix in sorted(groups.items())]
    variants = {"exact clusters": exact, "merged clusters": merged}

    def cscore(drugs, names):
        per = []
        for n in names:
            xs = [R[n]["pct"][e] for e in drugs if e in R[n]["pct"]]
            if xs:
                per.append(statistics.median(xs))
        return statistics.median(per) if per else None

    labels = {}
    for r in csv.DictReader(open(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv"))):
        if r["ec_id"] and r["is_known_positive"] == "True":
            labels.setdefault(r["disease"], set()).add(r["ec_id"])

    sets = []
    for dis in BRAIN:
        g, f = ot_genes(dis)
        sets.append({"disease": dis, "source": "Open Targets genetic evidence", "file": f, "genes": g})
        if dis in KEGG:
            sets.append({"disease": dis, "source": "KEGG pathway", "file": KEGG[dis], "genes": kegg_genes(KEGG[dis])})

    rows = []
    for vname, clusters in variants.items():
        gene_cl = {g: i for i, c in enumerate(clusters) for g in c["genes"]}

        def specific(view, dis, ref, label):
            pool, vals = [], []
            for i, c in enumerate(clusters):
                ds = [e for e in c["drugs"] if e in R[dis]["rank"]]
                x, y = cscore(ds, [dis]), cscore(ds, ref)
                if x is not None and y is not None:
                    pool.append(x - y)
                    if i in view:
                        vals.append(x - y)
            return two_sided(vals, pool, a.reps, label)

        for s in sets:
            dis = s["disease"]
            ref = [n for n in BRAIN if n != dis]
            pos = sorted(e for e in labels.get(dis, set()) if e in act)
            pos_genes = {g for e in pos for g in act[e]}
            view = {gene_cl[g] for g in s["genes"] if g in gene_cl}
            view_t3 = {i for i in view if not (clusters[i]["genes"] & pos_genes)}
            universe = [x for x in (cscore(c["drugs"], [dis]) for c in clusters) if x is not None]
            own = [x for x in (cscore(clusters[i]["drugs"], [dis]) for i in sorted(view)) if x is not None]
            tag = f"{vname}|{s['source']}|{dis}"
            t1 = two_sided(own, universe, a.reps, "T1|" + tag)
            t2 = specific(view, dis, ref, "T2|" + tag)
            t3 = specific(view_t3, dis, ref, "T3|" + tag)
            row = {"clusters_variant": vname, "disease": dis, "primary": dis in PRIMARY, "gene_set": s["source"],
                   "file": s["file"], "genes_in_set": len(s["genes"]),
                   "genes_with_a_drug": sum(g in gene_cl for g in s["genes"]), "clusters": len(view),
                   "clusters_without_training_targets": len(view_t3), "training_positives_with_targets": len(pos),
                   "T1_position_of_1748": round(t1["median"] * 1748) if "median" in t1 else "",
                   "T1_p": t1.get("p_two_sided", ""), "T1_side": t1.get("side", ""),
                   "T2_own_minus_brain": t2.get("median", ""), "T2_universe": t2.get("pool_median", ""),
                   "T2_places_of_1748": round((t2["median"] - t2["pool_median"]) * 1748) if "median" in t2 else "",
                   "T2_p": t2.get("p_two_sided", ""), "T2_side": t2.get("side", ""),
                   "T3_own_minus_brain": t3.get("median", ""),
                   "T3_places_of_1748": round((t3["median"] - t3["pool_median"]) * 1748) if "median" in t3 else "",
                   "T3_p": t3.get("p_two_sided", ""), "T3_side": t3.get("side", ""),
                   "set_genes_with_a_drug": ";".join(sorted(g for g in s["genes"] if g in gene_cl))}
            rows.append(row)

        # same-direction known-treatment control, against the other brain diseases only
        for dis in BRAIN:
            pos = sorted(e for e in labels.get(dis, set()) if e in act)
            wanted = {}
            for e in pos:
                for g, d in act[e].items():
                    if d in ("inhibit", "activate"):
                        wanted.setdefault(g, set()).add(d)
            view = {}
            for i, c in enumerate(clusters):
                gs = c["genes"] & set(wanted)
                if gs:
                    ds = [e for e in c["drugs"] if e in R[dis]["rank"] and any(act[e].get(g) in wanted[g] for g in gs)]
                    if ds:
                        view[i] = ds
            ref = [n for n in BRAIN if n != dis]
            pool, vals = [], []
            for i, c in enumerate(clusters):
                ds = [e for e in c["drugs"] if e in R[dis]["rank"]]
                x, y = cscore(ds, [dis]), cscore(ds, ref)
                if x is not None and y is not None:
                    pool.append(x - y)
                if i in view:
                    x, y = cscore(view[i], [dis]), cscore(view[i], ref)
                    if x is not None and y is not None:
                        vals.append(x - y)
            t = two_sided(vals, pool, a.reps, f"KT|{vname}|{dis}")
            rows.append({"clusters_variant": vname, "disease": dis, "primary": dis in PRIMARY,
                         "gene_set": "targets of known treatments, same direction", "file": "training labels",
                         "clusters": len(view), "training_positives_with_targets": len(pos),
                         "T2_own_minus_brain": t.get("median", ""), "T2_universe": t.get("pool_median", ""),
                         "T2_places_of_1748": round((t["median"] - t["pool_median"]) * 1748) if "median" in t else "",
                         "T2_p": t.get("p_two_sided", ""), "T2_side": t.get("side", "")})

    fam = []
    for r in rows:
        if r["clusters_variant"] == "exact clusters" and r["primary"] and r["gene_set"] == "Open Targets genetic evidence":
            for k in ("T2", "T3"):
                fam.append({"row": r, "k": k, "p_two_sided": r[f"{k}_p"]})
    bh(fam)
    for f in fam:
        if "q" in f:
            f["row"][f"{f['k']}_q"] = f["q"]
    out = os.path.join(BASE, "out")
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(out, "brain_controls.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "brain_controls.json"), "w") as fh:
        json.dump({"reps": a.reps, "top_n_open_targets": TOP_N, "brain_panel": BRAIN, "primary": PRIMARY,
                   "exact_clusters": len(exact), "merged_clusters": len(merged), "rows": rows}, fh, indent=1)
    inputs = [(os.path.join(RAW, R[n]["file"]), "Every Cure MATRIX scores, 9 Nov 2026 release") for n in sorted(R)]
    inputs += [(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv"), "Every Cure MATRIX training labels, 9 Nov 2026 release (training_labels.py)"), os.path.join(BASE, "data", "drug_gene_actions.csv")]
    inputs += [(os.path.join(OT_DIR if s["source"].startswith("Open Targets") else KEGG_DIR, s["file"]),
                "Open Targets Platform 26.09" if s["source"].startswith("Open Targets") else "KEGG REST, fetched 28 Nov 2026")
               for s in sets]
    params = {"reps": a.reps, "top_n_open_targets": TOP_N, "brain_panel": BRAIN, "primary": PRIMARY,
              "min_units": MIN_UNITS}
    for name in ("brain_controls.csv", "brain_controls.json"):
        write_provenance(os.path.join(out, name), inputs, params)
    fmt = lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)
    for r in rows:
        print(f"{r['clusters_variant'][:6]:6} {r['disease']:10} {r['gene_set'][:28]:28} cl={r['clusters']:>3}/{r.get('clusters_without_training_targets', ''):>3} "
              f"T1 {fmt(r.get('T1_position_of_1748', '')):>5} p={fmt(r.get('T1_p', '')):>6} | T2 {fmt(r.get('T2_places_of_1748', '')):>5} p={fmt(r.get('T2_p', '')):>6} {r.get('T2_side', ''):6} "
              f"| T3 {fmt(r.get('T3_places_of_1748', '')):>5} p={fmt(r.get('T3_p', '')):>6} {r.get('T3_side', '')}")


if __name__ == "__main__":
    main()
