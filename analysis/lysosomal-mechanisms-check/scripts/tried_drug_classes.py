#!/usr/bin/env python3
"""The CLN3 check's tried-drug result with each of Every Cure's drug classes counted once, so that
several drugs of one class cannot carry the result. The approved drugs already tried in CLN3 (from
the CLN3 check's out/matched_drugs.csv) fall into k of Every Cure's drug classes. Observed: the median
over those k classes of the class's median CLN3 rank (tried drugs only). Chance: k classes drawn at
random from all classes, one random drug from each; 20,000 draws, seed 20261127. Two-sided p with the
+1 correction. Writes ../out/tried_drug_classes.json.
Usage: python3 tried_drug_classes.py
"""
import collections, csv, json, os, statistics
import numpy as np


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None



HERE = os.path.dirname(os.path.abspath(__file__))
OS_ = os.path.abspath(os.path.join(HERE, "..", ".."))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
SCORES = os.path.join(ROOT, "datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_CLN3_MONDO-0008767.csv")
MATCHED = os.path.join(OS_, "cln3-check/out/matched_drugs.csv")
allr = list(csv.DictReader(open(SCORES)))
m = list(csv.DictReader(open(MATCHED)))
tried = {r["ec_id"] for r in m if r["cln3_studies"] not in ("", "0")}
cl, tc = collections.defaultdict(list), collections.defaultdict(list)
for r in allr:
    k = r["drug_class"] or r["drug"]
    cl[k].append(int(r["rank_drug"]))
    if r["ec_id"] in tried:
        tc[k].append(int(r["rank_drug"]))
obs = statistics.median(statistics.median(v) for v in tc.values())
keys, k, reps = sorted(cl), len(tc), 20000
rng = np.random.default_rng(20261127)
le = ge = 0
for _ in range(reps):
    pick = rng.choice(len(keys), k, replace=False)
    med = np.median([cl[keys[i]][rng.integers(len(cl[keys[i]]))] for i in pick])
    le += med <= obs
    ge += med >= obs
out = {"tried_drugs_ranked": sum(len(v) for v in tc.values()), "classes_among_tried": k, "all_classes": len(keys),
       "median_of_class_medians": obs, "p_two_sided": min(1.0, 2 * (min(le, ge) + 1) / (reps + 1)), "reps": reps}
OUT = os.path.join(HERE, "..", "out", "tried_drug_classes.json")
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1)
write_provenance(OUT, [(SCORES, "Every Cure MATRIX scores, 9 Nov 2026 release"), MATCHED], {"seed": 20261127, "reps": reps})
print(out)
