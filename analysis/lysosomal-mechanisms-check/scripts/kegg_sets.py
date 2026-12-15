#!/usr/bin/env python3
"""Parse the KEGG pathway files stored in datasets/kegg/ into
../data/kegg_gene_sets.csv (set_id, set_name, role, gene_symbol).

role = "net" for the three mechanical lysosome nets, "method_control" for the four
disease pathways used to test whether gene-level matching can show a signal at all.
KEGG is free for academic use (https://www.kegg.jp/kegg/legal.html); the files come from
https://rest.kegg.jp/get/<pathway>, with the fetch date in each file name (tools/fetch_datasets.py
downloads them). Usage: python3 kegg_sets.py
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
RAW = os.path.join(ROOT, "datasets", "kegg")
SETS = [("hsa04142", "net", ""), ("hsa04140", "net", ""), ("hsa00600", "net", ""),
        ("hsa04930", "method_control", "T2D"), ("hsa05310", "method_control", "ASTHMA"),
        ("hsa05323", "method_control", "RA"), ("hsa05016", "method_control", "HUNTINGTON")]


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def main():
    rows = []
    for pid, role, disease in SETS:
        text = open(os.path.join(RAW, f"KEGG_2026-11-27_pathway_{pid}.txt")).read()
        name = re.search(r"^NAME\s+(.+?)(?: - Homo sapiens.*)?$", text, re.M).group(1).strip()
        block = re.search(r"^GENE\s+(.*?)^(?=[A-Z_]+\s)", text, re.S | re.M).group(1)
        genes = sorted({m.group(1).upper() for m in re.finditer(r"^\s*\d+\s+([^;\s]+);", "            " + block, re.M)})
        for g in genes:
            rows.append({"set_id": pid, "set_name": name, "role": role, "control_disease": disease, "gene_symbol": g})
        print(pid, name, len(genes))
    out = os.path.join(HERE, "..", "data", "kegg_gene_sets.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["set_id", "set_name", "role", "control_disease", "gene_symbol"])
        w.writeheader()
        w.writerows(rows)
    write_provenance(out, [(os.path.join(RAW, f"KEGG_2026-11-27_pathway_{pid}.txt"),
                            f"KEGG REST get/{pid}, fetched 27 Nov 2026") for pid, _, _ in SETS],
                     {"sets": [[pid, role, disease] for pid, role, disease in SETS]})


if __name__ == "__main__":
    main()
