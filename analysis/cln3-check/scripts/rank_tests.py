#!/usr/bin/env python3
"""Random-group test for the CLN3 check: is the median Every Cure rank of a group of drugs better
than that of a random group of the same size? Reads out/matched_drugs.csv (run build_matched_drugs.py
first) and writes out/rank_tests.json.

For a group of k drugs with median rank m, k distinct ranks are drawn from 1..N (N = 1,748 scored
drugs) 20,000 times with seed 20261126; p_better_or_equal is the share of draws whose median is <= m,
p_worse_or_equal the share >= m. Groups: the tried drugs, the tried drugs that also act on a gene of
the pathway list (key "cln3_tried_drugs_on_list_genes"), views A, B and C, and view A
without the corticosteroids (drugs acting on NR3C1).

Usage: python3 rank_tests.py
"""
import csv, json, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
N, REPS, SEED = 1748, 20000, 20261126


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, "matched_drugs.csv"))))
    random.seed(SEED)

    def test(rk):
        m, k = statistics.median(rk), len(rk)
        sims = [statistics.median(random.sample(range(1, N + 1), k)) for _ in range(REPS)]
        return {"n": k, "median": m, "p_better_or_equal": sum(s <= m for s in sims) / REPS,
                "p_worse_or_equal": sum(s >= m for s in sims) / REPS}

    tried = [r for r in rows if r["cln3_studies"] != "0"]
    res = {
        "cln3_tested_drugs": test([int(r["rank"]) for r in tried]),
        "cln3_tried_drugs_on_list_genes": test([int(r["rank"]) for r in tried if r["matched_genes"]]),
        "view_a": test([int(r["rank"]) for r in rows if r["in_view_a_all"] == "True"]),
        "view_b": test([int(r["rank"]) for r in rows if r["in_view_b_no_drug_informed"] == "True"]),
        "view_c": test([int(r["rank"]) for r in rows if r["in_view_c_cln3_evidence"] == "True"]),
        "view_a_excl_corticosteroids": test([int(r["rank"]) for r in rows if r["in_view_a_all"] == "True"
                                             and "NR3C1" not in r["matched_genes"]]),
    }
    with open(os.path.join(OUT, "rank_tests.json"), "w") as f:
        json.dump({"seed": SEED, "reps": REPS, "N": N, "tests": res}, f, indent=2)
    write_provenance(os.path.join(OUT, "rank_tests.json"), [os.path.join(OUT, "matched_drugs.csv")],
                     {"seed": SEED, "reps": REPS, "N": N})
    for k, v in res.items():
        print(f"{k:45s} n={v['n']:3d} median={v['median']:7.1f} p_better={v['p_better_or_equal']:.4f} p_worse={v['p_worse_or_equal']:.4f}")


if __name__ == "__main__":
    main()
