#!/usr/bin/env python3
"""Pull Every Cure's MATRIX drug scores for CLN3 (and related NCL disease IDs).

Every Cure publishes a machine-learning score for every drug against every disease
as the open Hugging Face dataset everycure/matrix-scores (about 39.5M rows, ~3.6 GB).
This script avoids the full download: it pages through the Hugging Face
datasets-server /filter API for one MONDO disease ID, joins drug names from
everycure/drug-list, and writes a CSV ranked by rank_drug (1 = the drug the
model scores highest for that disease).

Usage:
  python3 tools/everycure_scores.py <out.csv> [MONDO:0008767]
  python3 tools/everycure_scores.py --check        # print dataset version info only

Default disease: MONDO:0008767 (neuronal ceroid lipofuscinosis 3 / CLN3 disease).
Related IDs: MONDO:0019262 (Batten disease), MONDO:0016295 (NCL);
MONDO:0979346 / MONDO:0979347 (juvenile / protracted juvenile NCL 3) had no rows
in the 9 Nov 2026 release.

Output is research-only hypotheses (see the dataset card). Write extracts to
datasets/everycure/ under a name that carries the dataset's
lastModified date, and never overwrite an earlier extract.
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request

API = "https://datasets-server.huggingface.co"
HUB = "https://huggingface.co/api/datasets/"


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # rate limit (429) or transient error
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def q(path, **params):
    return f"{API}/{path}?{urllib.parse.urlencode(params)}"


def info():
    meta = get(HUB + "everycure/matrix-scores")
    return {"sha": meta.get("sha"), "lastModified": meta.get("lastModified"),
            "version_note": (meta.get("description") or "").strip().splitlines()[0:2]}


def drug_list():
    drugs, off = {}, 0
    while True:
        d = get(q("rows", dataset="everycure/drug-list", config="default", split="train",
                  offset=off, length=100))
        rows = d.get("rows", [])
        for r in rows:
            drugs[r["row"]["id"]] = r["row"]
        off += 100
        if not rows or off >= d.get("num_rows_total", 0):
            return drugs


def scores(mondo):
    out, off, total = [], 0, None
    while total is None or off < total:
        d = get(q("filter", dataset="everycure/matrix-scores", config="default", split="train",
                  where=f"\"target\"='{mondo}'", orderby="\"rank_drug\" ASC",
                  offset=off, length=100))
        total = d.get("num_rows_total", 0)
        out += [r["row"] for r in d.get("rows", [])]
        off += 100
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        print(json.dumps(info(), indent=1))
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out_path = sys.argv[1]
    mondo = sys.argv[2] if len(sys.argv) > 2 else "MONDO:0008767"
    meta = info()
    drugs = drug_list()
    allrows = scores(mondo)
    # Training-label pairs (is_known_positive) come back with no score, rank or
    # drug ID: the model does not rank what it was trained on. Count them, keep
    # them out of the ranked CSV.
    unranked = [r for r in allrows if r.get("rank_drug") is None]
    rows = sorted((r for r in allrows if r.get("rank_drug") is not None), key=lambda r: r["rank_drug"])
    if unranked:
        print(f"{len(unranked)} unranked rows (known positives: "
              f"{sum(1 for r in unranked if r.get('is_known_positive'))}) left out of the CSV")
    # ec_indications_list_*: cerliponase alfa for CLN2 carries
    # ec_indications_list_on_label=True but is_known_positive=False, so the
    # indications-list flags are kept beside the training labels.
    flags = ["is_known_positive", "is_known_negative", "off_label", "trial_sig_better",
             "trial_non_sig_better", "trial_sig_worse", "trial_non_sig_worse",
             "ec_indications_list_on_label", "ec_indications_list_off_label"]
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank_drug", "drug", "ec_id", "source", "drug_class", "drug_function",
                    "approved_usa", "treat_score", "not_treat_score", "unknown_score",
                    "transformed_treat_score", "global_rank", "labels"])
        for r in rows:
            d = drugs.get(r["source_ec_id"], {})
            w.writerow([r["rank_drug"], d.get("name", "?"), r["source_ec_id"], r["source"],
                        d.get("drug_class"), d.get("drug_function"), d.get("approved_usa"),
                        r["untransformed_treat_score"], r["not treat score"], r["unknown score"],
                        r["transformed_treat_score"], r["rank"],
                        ";".join(k for k in flags if r.get(k))])
    print(f"{mondo}: {len(rows)} drugs -> {out_path}")
    print(f"dataset sha {meta['sha']} lastModified {meta['lastModified']}")
    for r in rows[:15]:
        print(r["rank_drug"], drugs.get(r["source_ec_id"], {}).get("name", "?"),
              round(r["untransformed_treat_score"], 3))


if __name__ == "__main__":
    main()
