#!/usr/bin/env python3
"""Sensitivity tests for the CLN3 check, on subsets of the tried-drug table after the full-text check
of its sources. The gene list is not edited. The tests ask:
  - how the tried-drug result splits between the ten drugs that the full-text check added to the table
    (ADDED) and the rest;
  - whether it holds for the drugs with an improved result only, and for the scored hits of the
    Soldati 2021 drug screen (SOLDATI_HITS);
  - what view B would show if ABL1 were counted as a drug-informed gene (imatinib was tested in
    CLN3-knockout cells: Domingues 2025), and which drugs that would drop.
Reads out/matched_drugs.csv; writes out/full_text_sensitivity.json. Same random-group test as
rank_tests.py: 20,000 draws from N = 1,748 ranks, seed 20261126.
Usage: python3 full_text_sensitivity.py
"""
import csv, json, os, random, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
N, REPS, SEED = 1748, 20000, 20261126
ADDED = {"toremifene", "apomorphine", "itraconazole", "ketoconazole", "aripiprazole", "benztropine", "donepezil",
         "ospemifene", "imatinib", "sirolimus"}
SOLDATI_HITS = {"tamoxifen", "toremifene", "apomorphine", "itraconazole", "ketoconazole", "aripiprazole", "benztropine", "donepezil"}


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, "matched_drugs.csv"))))
    random.seed(SEED)

    def test(rs):
        rk = [int(r["rank"]) for r in rs]
        m, k = statistics.median(rk), len(rk)
        sims = [statistics.median(random.sample(range(1, N + 1), k)) for _ in range(REPS)]
        return {"n": k, "median": m, "p_better_or_equal": sum(s <= m for s in sims) / REPS,
                "p_worse_or_equal": sum(s >= m for s in sims) / REPS,
                "drugs": sorted(f'{r["drug"]} ({r["rank"]})' for r in rs) if k <= 12 else None}

    tried = [r for r in rows if r["cln3_studies"] != "0"]
    def levels(r):
        return [x.split(":") for x in r["matched_gene_levels"].split(";") if x]
    view_b = [r for r in rows if r["in_view_b_no_drug_informed"] == "True"]
    view_b_abl1 = [r for r in view_b if any(g != "ABL1" and "drug" not in lv for g, _, lv in levels(r))]
    res = {
        "tried_found_by_search": test([r for r in tried if r["drug"].lower() not in ADDED]),
        "tried_found_in_full_texts": test([r for r in tried if r["drug"].lower() in ADDED]),
        "tried_all": test(tried),
        "tried_improved_only": test([r for r in tried if "improved" in r["cln3_outcome_directions"].split(";")]),
        "soldati_2021_screen_hits_scored": test([r for r in tried if r["drug"].lower() in SOLDATI_HITS]),
        "view_b_as_frozen": test(view_b),
        "view_b_if_ABL1_counted_as_drug_informed": test(view_b_abl1),
        "view_b_drugs_dropped_by_that_change": sorted(f'{r["drug"]} ({r["rank"]})' for r in view_b if r not in view_b_abl1),
    }
    with open(os.path.join(OUT, "full_text_sensitivity.json"), "w") as f:
        json.dump({"seed": SEED, "reps": REPS, "N": N, "tests": res}, f, indent=2)
    write_provenance(os.path.join(OUT, "full_text_sensitivity.json"), [os.path.join(OUT, "matched_drugs.csv")],
                     {"seed": SEED, "reps": REPS, "N": N, "found_in_full_texts": sorted(ADDED),
                      "soldati_hits": sorted(SOLDATI_HITS)})
    for k, v in res.items():
        print(k, {a: b for a, b in v.items() if a != "drugs"} if isinstance(v, dict) else v)
        if isinstance(v, dict) and v.get("drugs"):
            print("    ", v["drugs"])


if __name__ == "__main__":
    main()
