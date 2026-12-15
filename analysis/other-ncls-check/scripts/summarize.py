#!/usr/bin/env python3
"""Cross-disease table for the other-NCLs check. Reads ../diseases/*/out/summary.json and,
for comparison only, the CLN3 check's outputs (../../cln3-check/out/), which
this script never rewrites. Writes ../out/cross_disease_table.csv and prints a markdown table.

Usage: python3 summarize.py
"""
import csv
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
CLN3 = os.path.abspath(os.path.join(BASE, "..", "cln3-check", "out"))
KEYS = ["tested_drugs", "view_a_all", "view_b_no_drug_informed", "view_c_disease_evidence",
        "view_a_excl_corticosteroids"]


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def row_from(name, tests, extra):
    r = {"disease": name, **extra}
    for k in KEYS:
        t = tests.get(k, {})
        r[f"{k}_n"] = t.get("n", 0)
        r[f"{k}_median"] = t.get("median", "")
        r[f"{k}_p"] = t.get("p_better_or_equal", "")
    return r


def order(d):
    n = d.replace("cln", "")
    return int(n) if n.isdigit() else 99


def main():
    rows = []
    inputs = [os.path.join(CLN3, "rank_tests.json"), os.path.join(CLN3, "summary.json"),
              os.path.join(CLN3, "..", "data", "drug_evidence.csv")]
    c3t = json.load(open(os.path.join(CLN3, "rank_tests.json")))["tests"]
    c3s = json.load(open(os.path.join(CLN3, "summary.json")))
    rows.append(row_from("cln3", {
        "tested_drugs": c3t["cln3_tested_drugs"], "view_a_all": c3t["view_a"],
        "view_b_no_drug_informed": c3t["view_b"], "view_c_disease_evidence": c3t["view_c"],
        "view_a_excl_corticosteroids": c3t["view_a_excl_corticosteroids"]},
        {"pathway_genes": 49, "genes_without_drug": len(c3s["pathway_genes_with_no_cln3_scored_drug"]),
         "evidence_drugs": len({r["drug"] for r in csv.DictReader(open(os.path.join(CLN3, "..", "data", "drug_evidence.csv")))}),
         "labeled": ""}))   # evidence_drugs: distinct drugs in the CLN3 tried-drug table
    for p in sorted(glob.glob(os.path.join(BASE, "diseases", "*", "out", "summary.json")),
                    key=lambda p: order(p.split(os.sep)[-3])):
        s = json.load(open(p))
        inputs.append(p)
        rows.append(row_from(s["disease"], s["tests"], {
            "pathway_genes": s["n_pathway_genes"],
            "genes_without_drug": len(s["pathway_genes_with_no_scored_drug"]),
            "evidence_drugs": s["n_evidence_drugs"],
            "labeled": "; ".join(s["everycure_labeled_drugs"])}))
    os.makedirs(os.path.join(BASE, "out"), exist_ok=True)
    with open(os.path.join(BASE, "out", "cross_disease_table.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    write_provenance(os.path.join(BASE, "out", "cross_disease_table.csv"), inputs)

    def cell(r, k):
        n, m, p = r[f"{k}_n"], r[f"{k}_median"], r[f"{k}_p"]
        return "-" if not n else f"{m:g} (n={n}, p={p:.3g})"

    print("| Disease | Genes (no drug) | Tested drugs | View A | View B | View C |")
    print("|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['disease']} | {r['pathway_genes']} ({r['genes_without_drug']}) | {cell(r,'tested_drugs')} | "
              f"{cell(r,'view_a_all')} | {cell(r,'view_b_no_drug_informed')} | {cell(r,'view_c_disease_evidence')} |")


if __name__ == "__main__":
    main()
