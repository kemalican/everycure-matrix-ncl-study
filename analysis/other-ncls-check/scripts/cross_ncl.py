#!/usr/bin/env python3
"""Cross-disease tests for the other-NCLs check.

1. Similarity: Spearman correlation between the drug rankings of every pair of
   diseases (NCLs and comparison diseases), and top-50 overlap.
2. Specificity: for each NCL with a pathway gene list, do the drugs acting on its
   pathway genes (view B: genes not on the list only because a drug was tried) rank
   better for that disease than for the other NCLs? For each drug,
   delta = rank for this disease - median rank for the other NCLs (negative = ranked
   better here). The group's median delta is compared with 20,000 random groups of
   the same size drawn from all drugs (seed 20261126). A model that ranks a drug high
   for every NCL alike (an antipsychotic, say) gives delta near 0.
3. Known treatments: rank of each drug that carries a flag in the extract's `labels`
   column (Every Cure's indications-list flags, where the extract has them).

CLN3 is read from the CLN3 check's folder (never rewritten). Writes ../out/cross_ncl.json.
Usage: python3 cross_ncl.py
"""
import csv
import glob
import itertools
import json
import os
import random
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
RAW = os.path.join(ROOT, "datasets", "everycure")
CLN3_SETS = os.path.join(BASE, "..", "cln3-check", "data", "pathway_gene_sets.csv")
GENEMAP = os.path.join(BASE, "..", "cln3-check", "data", "drug_gene_map.csv")
NCL = ["CLN1", "CLN2", "CLN3", "CLN4", "CLN5", "CLN6", "CLN7", "CLN8", "CLN10", "CLN11", "CLN12", "CLN13", "CLN14"]
SEED, REPS = 20261126, 20000


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


LOADED = []        # every file read, in order, for the provenance sidecar


def load_ranks():
    R = {}
    for f in glob.glob(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_*_MONDO-*.csv")):
        name = re.search(r"scores_(.+?)_MONDO", f).group(1)
        rows = list(csv.DictReader(open(f)))
        LOADED.append((f, "Every Cure MATRIX scores, 9 Nov 2026 release"))
        R[name] = {"ranks": {r["ec_id"]: int(r["rank_drug"]) for r in rows},
                   "names": {r["ec_id"]: r["drug"] for r in rows},
                   "labels": [(r["drug"], int(r["rank_drug"]), r["labels"]) for r in rows if r.get("labels")]}
    return R


def spearman(a, b):
    ks = sorted(set(a) & set(b))
    x, y = [a[k] for k in ks], [b[k] for k in ks]
    mx, my = statistics.mean(x), statistics.mean(y)
    num = sum((i - mx) * (j - my) for i, j in zip(x, y))
    return num / (sum((i - mx) ** 2 for i in x) * sum((j - my) ** 2 for j in y)) ** 0.5


def view_b_genes(path):
    out = set()
    for s in csv.DictReader(open(path)):
        m = re.search(r"level=([^;]+)", s.get("note") or "")
        if "drug" not in (m.group(1) if m else ""):
            out.add(s["gene_symbol"].strip().upper())
    return out


def main():
    R = load_ranks()
    names = sorted(R)
    ncl = [n for n in NCL if n in R]
    sim = {f"{a}|{b}": round(spearman(R[a]["ranks"], R[b]["ranks"]), 3) for a, b in itertools.combinations(names, 2)}
    top50 = {n: {k for k, v in R[n]["ranks"].items() if v <= 50} for n in names}
    overlap = {f"{a}|{b}": len(top50[a] & top50[b]) for a, b in itertools.combinations(names, 2)}

    gmap = {r["ec_id"]: {g for g in r["genes"].split(";") if g} for r in csv.DictReader(open(GENEMAP))}
    rng = random.Random(SEED)
    spec = {}
    for n in ncl:
        path = CLN3_SETS if n == "CLN3" else os.path.join(BASE, "diseases", n.lower(), "data", "pathway_gene_sets.csv")
        if not os.path.exists(path):
            continue
        genes = view_b_genes(path)
        LOADED.append(path)
        others = [m for m in ncl if m != n]
        delta = {}
        for ec, rk in R[n]["ranks"].items():
            sib = [R[m]["ranks"][ec] for m in others if ec in R[m]["ranks"]]
            if sib:
                delta[ec] = rk - statistics.median(sib)
        grp = [ec for ec in delta if gmap.get(ec, set()) & genes]
        if not grp:
            spec[n] = {"n": 0}
            continue
        obs = statistics.median(delta[ec] for ec in grp)
        pool = list(delta.values())
        le = sum(statistics.median(rng.sample(pool, len(grp))) <= obs for _ in range(REPS))
        spec[n] = {"n": len(grp), "median_delta": obs, "p_better_or_equal": le / REPS,
                   "n_ranked_better_here": sum(delta[ec] < 0 for ec in grp),
                   "drugs": sorted((R[n]["names"][ec], R[n]["ranks"][ec], round(delta[ec])) for ec in grp)[:40]}
    out = {"similarity_spearman": sim, "top50_overlap": overlap, "specificity_view_b": spec,
           "labeled": {n: R[n]["labels"] for n in names if R[n]["labels"]}, "seed": SEED, "reps": REPS,
           "ncl_included": ncl, "comparison_diseases": [n for n in names if n not in NCL]}
    os.makedirs(os.path.join(BASE, "out"), exist_ok=True)
    with open(os.path.join(BASE, "out", "cross_ncl.json"), "w") as f:
        json.dump(out, f, indent=1)
    write_provenance(os.path.join(BASE, "out", "cross_ncl.json"), [GENEMAP] + LOADED, {"seed": SEED, "reps": REPS})
    ncl_pairs = [v for k, v in sim.items() if all(x in NCL for x in k.split("|"))]
    print("NCL-NCL Spearman: min %.3f median %.3f max %.3f" % (min(ncl_pairs), statistics.median(ncl_pairs), max(ncl_pairs)))
    for c in out["comparison_diseases"]:
        vals = [v for k, v in sim.items() if c in k.split("|") and any(x in NCL for x in k.split("|"))]
        print(f"{c} vs NCLs: median %.3f" % statistics.median(vals))
    for n, s in spec.items():
        print(n, {k: v for k, v in s.items() if k != "drugs"})
    for n, l in out["labeled"].items():
        print("labeled", n, l[:6])


if __name__ == "__main__":
    main()
