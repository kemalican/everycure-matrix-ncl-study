#!/usr/bin/env python3
"""CLN3 check: do the drugs tried in CLN3 rank high because of CLN3, or for every disease?

Takes the approved drugs already tested in CLN3 that the model scores for CLN3 (the rows of
../out/matched_drugs.csv with CLN3 studies) and finds their middle (median) rank in every
published Every Cure ranking: the 9 Nov 2026 matrix-scores extracts, one per disease.
A disease's ranking leaves out its training examples, so lists differ a little in length; the
table also gives the middle rank as a share of the list.

Inputs:
  ../out/matched_drugs.csv   from build_matched_drugs.py
  datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_<disease>_MONDO-<id>.csv
Outputs (../out):
  tried_drugs_across_diseases.csv    one row per disease: drugs found, middle rank, list length,
                                     share of the list, and place among the diseases (1 = highest)
  tried_drugs_across_diseases.json   the same, with the place of CLN3

Usage: python3 tried_drugs_across_diseases.py
"""
import csv
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
EXTRACTS = os.path.join(ROOT, "datasets/everycure")
PATTERN = re.compile(r"^EVERYCURE_2026-11-09_matrix-scores_(?P<name>[A-Za-z0-9-]+)_(?P<mondo>MONDO-\d+)\.csv$")

sys.path.insert(0, HERE)
from build_matched_drugs import write_provenance  # noqa: E402


def main():
    matched = os.path.join(OUT, "matched_drugs.csv")
    tried = sorted({r["ec_id"] for r in csv.DictReader(open(matched, encoding="utf-8"))
                    if (r.get("cln3_studies") or "0") not in ("", "0")})
    rows, inputs = [], [matched]
    for path in sorted(glob.glob(os.path.join(EXTRACTS, "EVERYCURE_2026-11-09_matrix-scores_*.csv"))):
        m = PATTERN.match(os.path.basename(path))
        if not m:
            continue                      # the training-label table and the CLN2 file with labels
        ranks = {r["ec_id"]: int(r["rank_drug"]) for r in csv.DictReader(open(path, encoding="utf-8"))
                 if r.get("rank_drug")}
        found = [ranks[e] for e in tried if e in ranks]
        med = float(statistics.median(found))
        rows.append({"disease": m["name"], "mondo": m["mondo"].replace("-", ":"), "tried_drugs_ranked": len(found),
                     "middle_rank": med, "list_length": len(ranks), "share_of_list": round(med / len(ranks), 3)})
        inputs.append(path)
    rows.sort(key=lambda r: (r["share_of_list"], r["disease"]))
    for i, r in enumerate(rows, 1):
        r["place"] = i
    os.makedirs(OUT, exist_ok=True)
    out_csv = os.path.join(OUT, "tried_drugs_across_diseases.csv")
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    cln3 = next(r for r in rows if r["disease"] == "CLN3")
    summary = {"tried_drugs": len(tried), "diseases": len(rows), "cln3": cln3,
               "diseases_ranking_them_higher_than_cln3": [r["disease"] for r in rows if r["place"] < cln3["place"]],
               "middle_rank_range": [min(r["middle_rank"] for r in rows), max(r["middle_rank"] for r in rows)]}
    out_json = os.path.join(OUT, "tried_drugs_across_diseases.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    for out in (out_csv, out_json):
        write_provenance(out, inputs, params={"tried_drug_rule": "matched_drugs.csv rows with cln3_studies > 0"})
    print(f"{len(tried)} tried drugs; CLN3 places {cln3['place']} of {len(rows)} "
          f"(middle rank {cln3['middle_rank']} of {cln3['list_length']})")


if __name__ == "__main__":
    main()
