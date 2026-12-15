#!/usr/bin/env python3
"""Other-NCLs check: build one disease's matched-drug list, with the random-group tests.

Same method as the CLN3 check (../../cln3-check), generalized:
  - pathway list:  ../diseases/<d>/data/pathway_gene_sets.csv  (fixed before any rank was joined to it)
  - evidence:      ../diseases/<d>/data/drug_evidence.csv      (written without looking at ranks)
  - drug -> genes: ../../cln3-check/data/drug_gene_map.csv (shared, read only)
  - ranks:         datasets/everycure/EVERYCURE_<date>_matrix-scores_<D>_<MONDO>.csv
Outputs in ../diseases/<d>/out/: matched_drugs.csv, summary.json, rank_tests.json.

Random-group test: for a group of n drugs with observed median rank m, draw n
distinct ranks from 1..N `reps` times and report the share of draws whose median
is <= m (p_better_or_equal) and >= m (p_worse_or_equal). 20,000 draws by default
(--reps), seed 20261126.

Output is hypothesis generation, never a suggestion to start or stop any drug.

Usage: python3 build_disease.py <disease folder name, e.g. cln2> <extract csv> [--reps 20000]
"""
import argparse
import csv
import json
import os
import random
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
GENEMAP = os.path.abspath(os.path.join(BASE, "..", "cln3-check", "data", "drug_gene_map.csv"))
SEED = 20261126
# Highest first. "CLN3 evidence" accepted so the CLN3 files can be rerun as a check.
CONF_ORDER = {"disease evidence": 0, "CLN3 evidence": 0, "NCL/lysosomal evidence": 1, "hypothesis": 2}
# Evidence-table spellings that differ from Every Cure's (checked by hand for CLN3).
# A disease folder may add its own in data/aliases.csv (from,to).
BASE_ALIASES = {"nacetylcysteine": "acetylcysteine", "lithium": "lithiumcarbonate",
                "clomiphene": "clomifene", "retigabineezogabine": "retigabine"}
STEROID = re.compile(r"glucocorticoid|corticosteroid", re.I)


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def rand_test(ranks, N, reps, rng):
    n = len(ranks)
    if n == 0:
        return {"n": 0}
    m = statistics.median(ranks)
    pop = range(1, N + 1)
    le = ge = 0
    for _ in range(reps):
        r = statistics.median(rng.sample(pop, n))
        le += r <= m
        ge += r >= m
    return {"n": n, "median": m, "p_better_or_equal": le / reps, "p_worse_or_equal": ge / reps}


def stats(rk, N):
    if not rk:
        return {"n": 0}
    return {"n": len(rk), "median_rank": statistics.median(rk), "best_rank": min(rk),
            "in_top_100": sum(x <= 100 for x in rk), "in_top_10pct": sum(x <= N / 10 for x in rk),
            "in_bottom_half": sum(x > N / 2 for x in rk)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("disease")
    ap.add_argument("extract")
    ap.add_argument("--reps", type=int, default=20000)
    ap.add_argument("--dir", help="override the disease folder (used for the CLN3 check)")
    ap.add_argument("--evidence", default="drug_evidence.csv")
    ap.add_argument("--out", help="override the output folder")
    a = ap.parse_args()
    ddir = a.dir or os.path.join(BASE, "diseases", a.disease)
    data, out = os.path.join(ddir, "data"), a.out or os.path.join(ddir, "out")
    os.makedirs(out, exist_ok=True)

    sets = list(csv.DictReader(open(os.path.join(data, "pathway_gene_sets.csv"))))
    gene_to = {}
    for s in sets:
        m = re.search(r"level=([^;]+)", s.get("note") or "")
        s["level"] = m.group(1).strip() if m else ""
        s["drug_informed"] = "drug" in s["level"]
        s["confidence"] = s["confidence"].strip()
        if s["confidence"] not in CONF_ORDER:
            raise SystemExit(f"unknown confidence label {s['confidence']!r} for {s['gene_symbol']}")
        gene_to.setdefault(s["gene_symbol"].strip().upper(), []).append(s)
    gmap = {r["ec_id"]: r for r in csv.DictReader(open(GENEMAP))}
    ranks = list(csv.DictReader(open(a.extract)))
    N = len(ranks)

    aliases = dict(BASE_ALIASES)
    ap_path = os.path.join(data, "aliases.csv")
    if os.path.exists(ap_path):
        for r in csv.DictReader(open(ap_path)):
            aliases[norm(r["from"])] = norm(r["to"])
    ev = {}
    ev_path = os.path.join(data, a.evidence)
    ev_rows = list(csv.DictReader(open(ev_path))) if os.path.exists(ev_path) else []
    for r in ev_rows:
        for part in re.split(r"\s*(?:\+|/|,| and | plus )\s*", r["drug"]):
            if part.strip():
                k = norm(part)
                ev.setdefault(aliases.get(k, k), []).append(r)

    rows = []
    for r in ranks:
        g = gmap.get(r["ec_id"], {})
        genes = [x for x in (g.get("genes") or "").split(";") if x]
        hits = [(gene, s) for gene in genes for s in gene_to.get(gene, [])]
        e = ev.get(norm(r["drug"]), [])
        if not hits and not e:
            continue
        groups = sorted({s["group_name"] for _, s in hits})
        best = min((CONF_ORDER[s["confidence"]] for _, s in hits), default=None)
        hits_b = [h for h in hits if not h[1]["drug_informed"]]
        hits_c = [h for h in hits if CONF_ORDER[h[1]["confidence"]] == 0]
        rows.append({
            "rank": int(r["rank_drug"]), "drug": r["drug"], "ec_id": r["ec_id"],
            "drug_class": r["drug_class"], "approved_usa": r["approved_usa"],
            "everycure_labels": r.get("labels", ""),
            "pathway_groups": " | ".join(groups),
            "matched_genes": ";".join(sorted({gene for gene, _ in hits})),
            "matched_gene_levels": ";".join(sorted({f"{gene}:{s['confidence']}:{s['level']}" for gene, s in hits})),
            "in_view_a_all": bool(hits), "in_view_b_no_drug_informed": bool(hits_b),
            "in_view_c_disease_evidence": bool(hits_c),
            "only_via_drug_informed": bool(hits) and not hits_b,
            "n_groups": len(groups),
            "best_pathway_confidence": {0: "disease evidence", 1: "NCL/lysosomal evidence", 2: "hypothesis"}.get(best, ""),
            "chembl_mechanisms": g.get("mechanisms", ""),
            "broad_target_pathway_genes": ";".join(sorted(x for x in (g.get("broad_target_genes") or "").split(";") if x in gene_to)),
            "studies": len(e), "evidence_levels": ";".join(sorted({x["evidence_level"] for x in e})),
            "outcome_directions": ";".join(sorted({x["outcome_direction"] for x in e})),
            "links": " ".join(sorted({x["link"] for x in e if x.get("link")})),
        })
    rows.sort(key=lambda x: x["rank"])
    inputs = [os.path.join(data, "pathway_gene_sets.csv"), GENEMAP]
    inputs += [p for p in (ev_path, ap_path) if os.path.exists(p)]
    inputs.append((a.extract, "Every Cure MATRIX scores, 9 Nov 2026 release"))
    params = {"disease": a.disease, "seed": SEED, "reps": a.reps, "evidence": a.evidence}
    if rows:
        with open(os.path.join(out, "matched_drugs.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        write_provenance(os.path.join(out, "matched_drugs.csv"), inputs, params)

    def rk(pred):
        return [x["rank"] for x in rows if pred(x)]

    own_genes = {s["gene_symbol"].upper() for s in sets if s["level"] == "gene" and CONF_ORDER[s["confidence"]] == 0}
    groups_def = {
        "tested_drugs": lambda x: x["studies"] > 0,
        "tested_drugs_on_pathway_gene": lambda x: x["studies"] > 0 and x["in_view_a_all"],
        "tested_drugs_patient_level": lambda x: x["studies"] > 0 and bool(set(x["evidence_levels"].split(";")) & {"trial", "case_series", "case_report"}),
        "view_a_all": lambda x: x["in_view_a_all"],
        "view_b_no_drug_informed": lambda x: x["in_view_b_no_drug_informed"],
        "view_c_disease_evidence": lambda x: x["in_view_c_disease_evidence"],
        "view_a_excl_corticosteroids": lambda x: x["in_view_a_all"] and not STEROID.search(x["drug_class"] or ""),
    }
    rng = random.Random(SEED)
    tests = {k: rand_test(rk(f), N, a.reps, rng) for k, f in groups_def.items()}
    with open(os.path.join(out, "rank_tests.json"), "w") as f:
        json.dump({"seed": SEED, "reps": a.reps, "N": N, "extract": os.path.basename(a.extract), "tests": tests},
                  f, indent=1)
    write_provenance(os.path.join(out, "rank_tests.json"), inputs, params)

    scored = {norm(r["drug"]) for r in ranks}
    summary = {
        "disease": a.disease, "extract": os.path.basename(a.extract), "n_scored": N,
        "n_scored_with_human_gene": sum(1 for r in ranks if gmap.get(r["ec_id"], {}).get("genes")),
        "expected_median_if_random": (N + 1) / 2,
        "n_pathway_genes": len(sets), "n_drug_informed_rows": sum(s["drug_informed"] for s in sets),
        "n_evidence_rows": len(ev_rows), "n_evidence_drugs": len({norm(r["drug"]) for r in ev_rows}),
        "everycure_labeled_drugs": [f'{r["drug"]} ({r["rank_drug"]}: {r["labels"]})' for r in ranks if r.get("labels")],
        "views": {k: stats(rk(f), N) for k, f in groups_def.items()},
        "own_gene_drugs": sorted(f'{x["drug"]} ({x["rank"]})' for x in rows if own_genes & set(x["matched_genes"].split(";"))),
        "positive_control_drug_informed_genes": {
            s["gene_symbol"]: sorted(f'{x["drug"]} ({x["rank"]})' for x in rows if s["gene_symbol"].upper() in x["matched_genes"].split(";"))
            for s in sets if s["drug_informed"]},
        "pathway_genes_with_no_scored_drug": sorted({s["gene_symbol"].upper() for s in sets} - {g for x in rows for g in x["matched_genes"].split(";") if g}),
        "only_via_drug_informed": sum(x["only_via_drug_informed"] for x in rows),
        "top_tested": [f'{x["drug"]} ({x["rank"]})' for x in rows if x["studies"]][:10],
        "top_view_b_untested": [f'{x["drug"]} ({x["rank"]}; {x["matched_genes"]})' for x in rows if x["in_view_b_no_drug_informed"] and not x["studies"]][:10],
        "evidence_names_not_in_scores": sorted(k for k in ev if k not in scored),
        "tests": tests,
    }
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    write_provenance(os.path.join(out, "summary.json"), inputs, params)
    print(json.dumps({k: summary[k] for k in ("disease", "n_pathway_genes", "n_evidence_drugs", "tests")}, indent=1))


if __name__ == "__main__":
    main()
