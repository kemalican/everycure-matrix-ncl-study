#!/usr/bin/env python3
"""Build the combined data files in this folder from the study's own tables.

  python3 data/build_data.py

It reads the per-disease tables in the study folders (analysis/ in this repository) and writes:
  tried-drugs/tried_drugs_all_ncls.csv   the 13 tried-drug tables in one file (a leading `disease` column)
  gene-lists/gene_lists_all.csv          the 14 gene lists in one file (a leading `list` column)
  cln3-links/cln3_links.csv, .jsonl      the curated CLN3 links, without the two columns that name
                                         the authors' private paper files
  cln3-links/cln3_nodes.jsonl            the nodes those links use
  graph-gaps/gap_facts.csv, gap_by_disease.csv   which dated NCL facts Every Cure's graph holds
Nothing is computed here: rows are copied unchanged, apart from two quotes from closed papers that
are shortened to under 30 words (marked in the column `quote_shortened`).
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
# the study folders: analysis/ in the public repository, the folder above public/ in the working copy
BASE = next(p for p in (os.path.join(HERE, "..", "analysis"), os.path.join(HERE, "..", ".."))
            if os.path.isdir(os.path.join(p, "cln3-check")))
C1 = os.path.join(BASE, "cln3-check", "data")
C2 = os.path.join(BASE, "other-ncls-check", "diseases")
C3 = os.path.join(BASE, "lysosomal-mechanisms-check", "data")
KG = os.path.join(BASE, "knowledge-graph-audit", "out")
ORDER = ["CLN1", "CLN2", "CLN3", "CLN4", "CLN5", "CLN6", "CLN7", "CLN8", "CLN10", "CLN11", "CLN12", "CLN13", "CLN14"]
DROP = ("quote_file", "supporting_file")          # private file paths
# quotes from closed papers, shortened (edge id: the shortened quote)
SHORT = {
    "CLN3-E059": "Pretreatment of patient lymphoblasts with 20 µM flupirtine prior to etoposide resulted in a "
                 "significant reduction in the number of cells with J-aggregates compared with "
                 "non-flupirtine-treated cells [...]",
    "CLN3-E077": "Amlodipine pretreatment decreased TUNEL positive cells [...] from 89% ± 2.31 to 54% ± 5.51 "
                 "(p = 0.05) in CLN3-silenced cells",
}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write(path, fields, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"{os.path.relpath(path, HERE)}: {len(data)} rows")


def folder(d):
    return C1 if d == "CLN3" else os.path.join(C2, d.lower(), "data")


def main():
    # tried-drug tables
    out, fields = [], None
    for d in ORDER:
        f, data = rows(os.path.join(folder(d), "drug_evidence.csv"))
        fields = fields or f
        assert f == fields, (d, f)
        out += [{"disease": d, **r} for r in data]
    write(os.path.join(HERE, "tried-drugs", "tried_drugs_all_ncls.csv"), ["disease"] + fields, out)

    # gene lists
    out, fields = [], None
    for name, path in [(d, os.path.join(folder(d), "pathway_gene_sets.csv")) for d in ORDER] + \
                      [("lysosomal-shared", os.path.join(C3, "pathway_gene_sets.csv"))]:
        f, data = rows(path)
        fields = fields or f
        assert f == fields, (name, f)
        out += [{"list": name, **r} for r in data]
    write(os.path.join(HERE, "gene-lists", "gene_lists_all.csv"), ["list"] + fields, out)

    # CLN3 links
    f, data = rows(os.path.join(KG, "cln3_edges.csv"))
    fields = [c for c in f if c not in DROP]
    i = fields.index("quote_location")
    fields.insert(i, "quote_shortened")
    for r in data:
        for c in DROP:
            r.pop(c)
        r["quote_shortened"] = "yes" if r["edge_id"] in SHORT else "no"
        r["quote"] = SHORT.get(r["edge_id"], r["quote"])
    write(os.path.join(HERE, "cln3-links", "cln3_links.csv"), fields, data)
    with open(os.path.join(HERE, "cln3-links", "cln3_links.jsonl"), "w", encoding="utf-8") as g:
        for r in data:
            g.write(json.dumps({k: v for k, v in r.items() if v != ""}, ensure_ascii=False) + "\n")
    with open(os.path.join(KG, "cln3_nodes.jsonl"), encoding="utf-8") as src, \
            open(os.path.join(HERE, "cln3-links", "cln3_nodes.jsonl"), "w", encoding="utf-8") as g:
        g.write(src.read())

    # graph gaps
    for name in ("gap_facts.csv", "gap_by_disease.csv"):
        f, data = rows(os.path.join(KG, name))
        write(os.path.join(HERE, "graph-gaps", name), f, data)


if __name__ == "__main__":
    main()
