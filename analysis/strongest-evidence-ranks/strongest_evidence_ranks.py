#!/usr/bin/env python3
"""Where Every Cure's MATRIX model ranks the approved drugs that have human trial or case-series
evidence in an NCL.

Reads, for the CLN3 check and the other-NCLs check, each disease's tried-drug table
(data/drug_evidence.csv, written blind to ranks) and the disease's score extract of Every Cure's
matrix-scores release of 2026-11-09 (datasets/everycure/). Keeps the rows whose
evidence_level is `trial` or `case_series`, and joins the drug to its rank for that disease.

Output: out/strongest_evidence_ranks.csv, one row per evidence row, with its source. A drug is joined
by its normalized name only: an exact match counts as `exact`; a salt written in the table but not on
the list (cysteamine bitartrate = Cysteamine) counts as `salt_removed`; a combination row joined on its
first word is marked `first_word` and is not used in the pair summary; a drug not on the 1,748-drug list is
`not_on_list`. Nothing here says a drug works: several trials found no effect, and a high rank for a
failed trial is not a benefit.

Run from anywhere: python3 strongest_evidence_ranks.py
"""
import csv, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
EC = os.path.dirname(HERE)  # the study folder: the check folders are its children, in the private and the shared layout alike
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in [HERE] + [os.path.abspath(os.path.join(HERE, *[".."] * i)) for i in range(1, 8)]
            if os.path.isdir(os.path.join(p, "datasets")))
DS = os.path.join(ROOT, "datasets/everycure")
OUT = os.path.join(HERE, "out")
N_DRUGS = 1748

DISEASES = {  # disease -> (MONDO id as used in the extract file names, folder holding data/drug_evidence.csv)
    "CLN1": ("MONDO-0009744", "other-ncls-check/diseases/cln1"),
    "CLN2": ("MONDO-0008769", "other-ncls-check/diseases/cln2"),
    "CLN3": ("MONDO-0008767", "cln3-check"),
    "CLN4": ("MONDO-0008083", "other-ncls-check/diseases/cln4"),
    "CLN5": ("MONDO-0009745", "other-ncls-check/diseases/cln5"),
    "CLN6": ("MONDO-0011144", "other-ncls-check/diseases/cln6"),
    "CLN7": ("MONDO-0012588", "other-ncls-check/diseases/cln7"),
    "CLN8": ("MONDO-0010830", "other-ncls-check/diseases/cln8"),
    "CLN10": ("MONDO-0012414", "other-ncls-check/diseases/cln10"),
    "CLN11": ("MONDO-0013866", "other-ncls-check/diseases/cln11"),
    "CLN12": ("MONDO-0017809", "other-ncls-check/diseases/cln12"),
    "CLN13": ("MONDO-0014147", "other-ncls-check/diseases/cln13"),
    "CLN14": ("MONDO-0012721", "other-ncls-check/diseases/cln14"),
}
LEVELS = ("trial", "case_series")


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower()).strip()


def inputs():
    files = []
    for d, (mid, folder) in DISEASES.items():
        files.append(os.path.join(DS, f"EVERYCURE_2026-11-09_matrix-scores_{d}_{mid}.csv"))
        files.append(os.path.join(EC, folder, "data", "drug_evidence.csv"))
    return files


def main():
    rows = []
    for d, (mid, folder) in DISEASES.items():
        score = os.path.join(DS, f"EVERYCURE_2026-11-09_matrix-scores_{d}_{mid}.csv")
        ranks = {norm(r["drug"]): (int(r["rank_drug"]), r["drug"]) for r in csv.DictReader(open(score, encoding="utf-8"))}
        ev = list(csv.DictReader(open(os.path.join(EC, folder, "data", "drug_evidence.csv"), encoding="utf-8")))
        for x in ev:
            if x["evidence_level"] not in LEVELS:
                continue
            n = norm(x["drug"])
            hit, how = ranks.get(n), "exact"
            if not hit:  # same active ingredient written as a salt in the table (cysteamine bitartrate = Cysteamine)
                n_salt = re.sub(r"\b(bitartrate|hydrochloride|tartrate|mesylate|sodium)\b", "", n)
                n_salt = re.sub(r"\s+", " ", n_salt).strip()
                if n_salt != n and ranks.get(n_salt):
                    hit, how = ranks[n_salt], "salt_removed"
            if not hit:
                cands = [v for k, v in ranks.items() if k.split()[0] == n.split()[0]]
                if len(cands) == 1 and ("combination" in n or "+" in x["drug"]):
                    hit, how = cands[0], "first_word"
                else:
                    how = "not_on_list"
            rows.append({
                "disease": d, "mondo_id": mid.replace("-", ":"), "drug": x["drug"],
                "evidence_level": x["evidence_level"], "outcome_direction": x["outcome_direction"],
                "outcome_summary": x["outcome_summary"],
                "rank": hit[0] if hit else "", "rank_of": N_DRUGS if hit else "",
                "matched_name_on_list": hit[1] if hit else "", "name_match": how,
                "source_pmid_or_nct": x["pmid_or_nct"], "source_link": x["link"],
                "evidence_label": "tried-drug table row (written blind to ranks); rank from the 9 Nov 2026 score extract",
            })
    rows.sort(key=lambda r: (r["disease"], r["drug"], r["evidence_level"], r["outcome_direction"], r["source_pmid_or_nct"]))
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, "strongest_evidence_ranks.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    pairs = {}
    for r in rows:
        if r["name_match"] in ("exact", "salt_removed"):
            pairs[(r["disease"], r["drug"])] = int(r["rank"])
    ranks = sorted(pairs.values())
    med = ranks[len(ranks) // 2] if len(ranks) % 2 else (ranks[len(ranks) // 2 - 1] + ranks[len(ranks) // 2]) / 2
    print(f"{len(rows)} evidence rows, {len(pairs)} scored disease-drug pairs (exact name match)")
    for (d, drug), rk in sorted(pairs.items(), key=lambda kv: kv[1]):
        dirs = sorted({r["outcome_direction"] for r in rows if (r["disease"], r["drug"]) == (d, drug)})
        lv = sorted({r["evidence_level"] for r in rows if (r["disease"], r["drug"]) == (d, drug)})
        print(f"  {rk:5d}  {d:5s} {drug}  [{', '.join(lv)}; {', '.join(dirs)}]")
    print(f"ranks {ranks[0]} to {ranks[-1]}, median {med} (of {N_DRUGS}; a random drug sits near {N_DRUGS // 2})")
    nl = [(r["disease"], r["drug"]) for r in rows if r["name_match"] not in ("exact", "salt_removed")]
    print("not scored in the pair summary:", sorted(set(nl)))
    return out


if __name__ == "__main__":
    main()
