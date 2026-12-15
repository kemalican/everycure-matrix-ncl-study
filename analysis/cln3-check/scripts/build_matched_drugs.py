#!/usr/bin/env python3
"""CLN3 check: join the CLN3 pathway gene list, the drug-to-gene map, Every Cure's CLN3
ranks and the CLN3 drug evidence table into one matched-drug list.

Inputs (all under ../data unless noted):
  pathway_gene_sets.csv   the CLN3 gene list, fixed before any rank was joined to it
  drug_gene_map.csv       from map_drugs_to_genes.py
  drug_evidence.csv       approved drugs tested in CLN3, written without looking at ranks
  datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_CLN3_MONDO-0008767.csv
Outputs (../out):
  matched_drugs.csv       every CLN3-scored drug that hits a pathway gene or has CLN3 evidence
  summary.json            counts and rank statistics of views A, B and C

Output is hypothesis generation for discussion with clinicians and researchers,
never a suggestion to start or stop any drug.

Usage: python3 build_matched_drugs.py
"""
import csv
import json
import os
import re
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "out")
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
EXTRACT = os.path.join(ROOT, "datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_CLN3_MONDO-0008767.csv")
CONF_ORDER = {"CLN3 evidence": 0, "NCL/lysosomal evidence": 1, "hypothesis": 2}


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def main():
    os.makedirs(OUT, exist_ok=True)
    sets = list(csv.DictReader(open(os.path.join(DATA, "pathway_gene_sets.csv"))))
    gene_to = {}
    for s in sets:
        m = re.search(r"level=([^;]+)", s.get("note") or "")
        s["level"] = m.group(1).strip() if m else ""
        s["drug_informed"] = "drug" in s["level"]
        gene_to.setdefault(s["gene_symbol"].strip().upper(), []).append(s)
    gmap = {r["ec_id"]: r for r in csv.DictReader(open(os.path.join(DATA, "drug_gene_map.csv")))}
    ranks = list(csv.DictReader(open(EXTRACT)))
    n_total = len(ranks)

    # Evidence-table names that differ from Every Cure's spelling (checked by
    # hand). Selenium sulfide (a topical) is deliberately NOT an alias for
    # the sodium selenite in the antioxidant combination.
    aliases = {"nacetylcysteine": "acetylcysteine", "lithium": "lithiumcarbonate",
               "clomiphene": "clomifene", "retigabineezogabine": "retigabine"}
    ev = {}
    for r in csv.DictReader(open(os.path.join(DATA, "drug_evidence.csv"))):
        for part in re.split(r"\s*(?:\+|/|,| and | plus )\s*", r["drug"]):
            if part.strip():
                k = norm(part)
                ev.setdefault(aliases.get(k, k), []).append(r)

    rows = []
    for r in ranks:
        g = gmap.get(r["ec_id"], {})
        genes = [x for x in (g.get("genes") or "").split(";") if x]
        hits = [(gene, s) for gene in genes for s in gene_to.get(gene, [])]
        groups = sorted({s["group_name"] for _, s in hits})
        best = min((CONF_ORDER.get(s["confidence"], 9) for _, s in hits), default=None)
        e = ev.get(norm(r["drug"]), [])
        if not hits and not e:
            continue
        levels = sorted({x["evidence_level"] for x in e})
        dirs = sorted({x["outcome_direction"] for x in e})
        hits_b = [(gene, s) for gene, s in hits if not s["drug_informed"]]
        hits_c = [(gene, s) for gene, s in hits if s["confidence"] == "CLN3 evidence"]
        rows.append({
            "rank": int(r["rank_drug"]), "drug": r["drug"], "ec_id": r["ec_id"],
            "drug_class": r["drug_class"], "approved_usa": r["approved_usa"],
            "pathway_groups": " | ".join(groups),
            "matched_genes": ";".join(sorted({gene for gene, _ in hits})),
            "matched_gene_levels": ";".join(sorted({f"{gene}:{s['confidence']}:{s['level']}" for gene, s in hits})),
            "in_view_a_all": bool(hits), "in_view_b_no_drug_informed": bool(hits_b),
            "in_view_c_cln3_evidence": bool(hits_c),
            "only_via_drug_informed": bool(hits) and not hits_b,
            "n_groups": len(groups),
            "best_pathway_confidence": {v: k for k, v in CONF_ORDER.items()}.get(best, ""),
            "chembl_mechanisms": g.get("mechanisms", ""),
            "broad_target_pathway_genes": ";".join(sorted(x for x in (g.get("broad_target_genes") or "").split(";") if x in gene_to)),
            "cln3_studies": len(e), "cln3_evidence_levels": ";".join(levels),
            "cln3_outcome_directions": ";".join(dirs),
            "cln3_links": " ".join(sorted({x["link"] for x in e if x.get("link")})),
        })
    rows.sort(key=lambda x: x["rank"])
    with open(os.path.join(OUT, "matched_drugs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    inputs = [os.path.join(DATA, "pathway_gene_sets.csv"), os.path.join(DATA, "drug_gene_map.csv"),
              os.path.join(DATA, "drug_evidence.csv"), (EXTRACT, "Every Cure MATRIX scores, 9 Nov 2026 release")]
    write_provenance(os.path.join(OUT, "matched_drugs.csv"), inputs)

    def stats(rs):
        rk = [x["rank"] for x in rs]
        if not rk:
            return {"n": 0}
        return {"n": len(rk), "median_rank": statistics.median(rk), "best_rank": min(rk),
                "in_top_100": sum(1 for x in rk if x <= 100), "in_top_10pct": sum(1 for x in rk if x <= n_total / 10),
                "in_bottom_half": sum(1 for x in rk if x > n_total / 2)}

    mapped = sum(1 for r in ranks if gmap.get(r["ec_id"], {}).get("genes"))
    summary = {
        "n_cln3_scored": n_total, "n_with_human_gene": mapped,
        "expected_median_rank_if_random": (n_total + 1) / 2,
        "pathway_drugs_any": stats([x for x in rows if x["pathway_groups"]]),
        "view_a_all": stats([x for x in rows if x["in_view_a_all"]]),
        "view_b_no_drug_informed": stats([x for x in rows if x["in_view_b_no_drug_informed"]]),
        "view_c_cln3_evidence": stats([x for x in rows if x["in_view_c_cln3_evidence"]]),
        "positive_control_drug_informed_genes": {
            s["gene_symbol"]: sorted(f'{x["drug"]} ({x["rank"]})' for x in rows
                                     if s["gene_symbol"] in x["matched_genes"].split(";"))
            for s in sets if s["drug_informed"]},
        "pathway_genes_with_no_cln3_scored_drug": sorted(
            {s["gene_symbol"] for s in sets} - {g for x in rows for g in x["matched_genes"].split(";") if g}),
        "by_group": {grp: stats([x for x in rows if grp in x["pathway_groups"].split(" | ")])
                     for grp in sorted({s["group_name"] for s in sets})},
        "by_confidence": {c: stats([x for x in rows if x["best_pathway_confidence"] == c]) for c in CONF_ORDER},
        "cln3_evidence_drugs": stats([x for x in rows if x["cln3_studies"]]),
        "cln3_evidence_drugs_patient": stats([x for x in rows if x["cln3_studies"] and
                                              set(x["cln3_evidence_levels"].split(";")) & {"trial", "case_series", "case_report"}]),
        "evidence_names_not_in_cln3_scores": sorted(k for k in ev if k not in {norm(r["drug"]) for r in ranks}),
    }
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    write_provenance(os.path.join(OUT, "summary.json"), inputs)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
