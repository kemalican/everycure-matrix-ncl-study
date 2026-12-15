#!/usr/bin/env python3
"""Fetch Every Cure's training-label rows (the drug-disease pairs the model was trained on,
which carry no rank) for every disease used in the lysosomal-mechanisms check, and say which are
known treatments (is_known_positive) and which are known non-treatments (is_known_negative).

The per-disease score extracts leave these rows out, and a drug's absence from a disease's
ranking does not say which of the two kinds it is.
Writes datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_training-labels.csv
Usage: python3 training_labels.py
"""
import csv, glob, json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
RAW = os.path.join(ROOT, "datasets", "everycure")
API = "https://datasets-server.huggingface.co/filter?"


def get(u):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(u, timeout=60))
        except Exception:
            time.sleep(5 * (i + 1))
    raise SystemExit("failed: " + u)


def main():
    src, names, dis = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_*_MONDO-*.csv"))):
        m = re.search(r"scores_(.+?)_MONDO-(\d+)", f)
        dis[m.group(1)] = "MONDO:" + m.group(2)
        for r in csv.DictReader(open(f)):
            src[r["source"]] = r["ec_id"]
            names[r["ec_id"]] = r["drug"]
    out = []
    for name, mondo in sorted(dis.items()):
        off, rows = 0, []
        while True:
            d = get(API + urllib.parse.urlencode(dict(dataset="everycure/matrix-scores", config="default", split="train",
                                                      where=f"\"target\"='{mondo}' AND \"rank_drug\" IS NULL", offset=off, length=100)))
            rows += [r["row"] for r in d["rows"]]
            off += 100
            if off >= d.get("num_rows_total", 0):
                break
            time.sleep(0.3)
        for r in rows:
            ec = src.get(r["source"], "")
            out.append({"disease": name, "mondo": mondo, "source": r["source"], "ec_id": ec, "drug": names.get(ec, ""),
                        "is_known_positive": bool(r.get("is_known_positive")), "is_known_negative": bool(r.get("is_known_negative"))})
        print(name, len(rows), sum(1 for r in rows if r.get("is_known_positive")), sum(1 for r in rows if r.get("is_known_negative")), flush=True)
        time.sleep(0.3)
    p = os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "rows ->", p)


if __name__ == "__main__":
    main()
