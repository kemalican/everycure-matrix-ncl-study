#!/usr/bin/env python3
"""Main tests of the lysosomal-mechanisms check: do drugs acting on general lysosome-repair
mechanisms (one shared gene list) rank better for the NCLs than chance, and better than for
comparison diseases?

Method:
  * The unit is a TARGET CLUSTER, not a drug. Genes that are hit by exactly the same set of
    drugs (paralogs, subunits of one complex) are merged into one cluster, and each cluster
    counts once. Drugs that share a target have similar ranks, so counting each drug as an
    independent draw would make the p-values far too small.
  * Ranks become percentiles, (rank - 0.5) / N, before any subtraction between diseases,
    because diseases with many training-label drugs have shorter rank lists.
  * Tests are two-sided: p = min(1, 2 * (min(lower, upper) + 1) / (reps + 1)), with 20,000
    draws by default (--reps); each test's random generator is seeded from SEED (20261127)
    and the test's label.
  * Diseases are also tested as groups (one value per cluster: its median across the
    group), because the 13 NCL rankings are close copies of each other.
  * The other lysosomal diseases are split into brain-led, body-led and mixed.
  * Direction is strict: a drug counts only if it acts in the wanted direction on at least
    one listed gene and in the wrong direction on none.
  * Method controls: KEGG disease pathways, including brain diseases, and a second kind of
    control that needs no pathway database: the targets of a disease's own training-label drugs.
  * Benjamini-Hochberg q-values are given within each family of tests.
  * The main views of the CLN3 check and the other-NCLs check are re-tested at cluster level.

Inputs: the Every Cure score files (datasets/everycure/EVERYCURE_2026-11-09_matrix-scores_*),
the training-label file written by training_labels.py, and in ../data/: pathway_gene_sets.csv,
drug_gene_actions.csv, disputed_genes.csv, reviewer_suggested_genes.csv and kegg_gene_sets.csv
(written by kegg_sets.py); also the gene lists of the CLN3 check and the other-NCLs check.
Outputs in ../out/:
  cluster_tests.csv        every view x disease or disease group, against chance
  cluster_contrasts.csv    every view x pair of disease groups
  method_controls.csv      KEGG and training-label-target controls
  drug_level_medians.csv   plain medians per view and disease (description, no p-values)
  matched_drugs.csv        each listed drug with its percentile by disease group
  ncl_views_per_target.csv          the CLN3 check's and the other-NCLs check's main views at cluster level
  generic_ranking.csv      how closely each disease's ranking follows the typical ranking elsewhere
  lysosomal_tests.json          settings, cluster definitions, group membership
Usage: python3 lysosomal_tests.py [--reps 20000]
"""
import argparse
import csv
import glob
import json
import os
import re
import statistics
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(HERE, ".."))
OS_ = os.path.abspath(os.path.join(BASE, ".."))
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
RAW = os.path.join(ROOT, "datasets", "everycure")
SEED = 20261127
MIN_UNITS = 5

NCL = ["CLN1", "CLN2", "CLN3", "CLN4", "CLN5", "CLN6", "CLN7", "CLN8", "CLN10", "CLN11", "CLN12", "CLN13", "CLN14"]
# Split fixed on textbook grounds: is the disease mainly of the
# brain and nerves, mainly of body organs, or both / an entry covering forms of both kinds.
LSD_BRAIN = ["GAUCHER3", "KRABBE", "MLD", "TAYSACHS", "ML4", "NPC1"]
LSD_BODY = ["GAUCHER1", "FABRY", "POMPE", "NPB", "CYSTINOSIS", "LALD", "WOLMAN"]
LSD_MIXED = ["MPS1", "MPS2", "AMANNOSIDOSIS", "ASMD"]
CTRL_BRAIN = ["DRAVET", "RETT", "HUNTINGTON", "SMA2"]
CTRL_OTHER = ["ASTHMA", "T2D", "RA", "CF", "HYPERTENSION"]
BRAIN_EXTRA = ["PARKINSON", "EPILEPSY", "MS", "ALZHEIMER"]  # method controls only


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def tags(note):
    out = {}
    for k in ("level", "direction", "diseases"):
        m = re.search(rf"{k}=([^;]*)", note or "")
        out[k] = (m.group(1).strip() if m else "")
    return out


def load():
    R = {}
    for f in sorted(glob.glob(os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_*_MONDO-*.csv"))):
        name = re.search(r"scores_(.+?)_MONDO", f).group(1)
        rows = list(csv.DictReader(open(f)))
        n = len(rows)
        R[name] = {"pct": {r["ec_id"]: (int(r["rank_drug"]) - 0.5) / n for r in rows},
                   "rank": {r["ec_id"]: int(r["rank_drug"]) for r in rows},
                   "names": {r["ec_id"]: r["drug"] for r in rows}, "N": n, "file": os.path.basename(f)}
    return R


def two_sided(values, pool, reps, label):
    """Median of values against random same-size sets from pool. Returns the median, the
    two-sided p (with the +1 correction) and which side the group falls on."""
    n = len(values)
    if n < MIN_UNITS or n >= len(pool):
        return {"n": n}
    obs = float(np.median(values))
    pool = np.asarray(pool, dtype=float)
    rng = np.random.default_rng(SEED + zlib.crc32(label.encode()))
    le = ge = done = 0
    while done < reps:
        k = min(2000, reps - done)
        idx = np.argpartition(rng.random((k, len(pool))), n - 1, axis=1)[:, :n]
        med = np.median(pool[idx], axis=1)
        le += int((med <= obs).sum())
        ge += int((med >= obs).sum())
        done += k
    p = min(1.0, 2 * (min(le, ge) + 1) / (reps + 1))
    return {"n": n, "median": obs, "pool_median": float(np.median(pool)), "p_two_sided": p,
            "side": "better" if le < ge else "worse"}


def bh(rows, key="p_two_sided", out="q"):
    idx = [i for i, r in enumerate(rows) if isinstance(r.get(key), float)]
    idx.sort(key=lambda i: rows[i][key])
    m, prev = len(idx), 1.0
    for rank in range(m, 0, -1):
        i = idx[rank - 1]
        prev = min(prev, rows[i][key] * m / rank)
        rows[i][out] = prev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=20000)
    a = ap.parse_args()
    R = load()
    present = lambda names: [n for n in names if n in R]
    G = {"NCL": present(NCL), "LSD_BRAIN": present(LSD_BRAIN), "LSD_BODY": present(LSD_BODY),
         "LSD_MIXED": present(LSD_MIXED), "CTRL_BRAIN": present(CTRL_BRAIN), "CTRL_OTHER": present(CTRL_OTHER)}
    G["LSD_ALL"] = G["LSD_BRAIN"] + G["LSD_BODY"] + G["LSD_MIXED"]
    G["CTRL_ALL"] = G["CTRL_BRAIN"] + G["CTRL_OTHER"]
    extra = present(BRAIN_EXTRA)
    singles = G["NCL"] + G["LSD_ALL"] + G["CTRL_ALL"] + extra
    cls = {}
    for g in ("NCL", "LSD_BRAIN", "LSD_BODY", "LSD_MIXED", "CTRL_BRAIN", "CTRL_OTHER"):
        for n in G[g]:
            cls[n] = g
    for n in extra:
        cls[n] = "BRAIN_EXTRA"
    all_drugs = sorted(set().union(*[set(R[n]["rank"]) for n in R]))
    ranked_anywhere = set(all_drugs)

    # drug -> {gene: direction}; only drugs ranked in at least one disease
    act = {}
    for r in csv.DictReader(open(os.path.join(BASE, "data", "drug_gene_actions.csv"))):
        if r["ec_id"] in ranked_anywhere:
            act.setdefault(r["ec_id"], {})[r["gene"]] = r["direction"]
    gene_drugs = {}
    for ec in sorted(act):
        for g in act[ec]:
            gene_drugs.setdefault(g, set()).add(ec)
    # target clusters: genes with exactly the same drug set
    by_set = {}
    for g in sorted(gene_drugs):
        by_set.setdefault(frozenset(gene_drugs[g]), []).append(g)
    clusters = [{"id": "+".join(gs), "genes": set(gs), "drugs": sorted(ds)} for ds, gs in
                sorted(by_set.items(), key=lambda kv: kv[1][0])]
    gene_cluster = {g: i for i, c in enumerate(clusters) for g in c["genes"]}

    def cscore(drugs, names):
        """Median over diseases of the median percentile of these drugs."""
        per = []
        for n in names:
            xs = [R[n]["pct"][e] for e in drugs if e in R[n]["pct"]]
            if xs:
                per.append(statistics.median(xs))
        return statistics.median(per) if per else None

    targets = {n: [n] for n in singles}
    targets.update({f"GROUP:{g}": G[g] for g in G})
    U = {t: [cscore(c["drugs"], names) for c in clusters] for t, names in targets.items()}  # universe scores

    # --- the list and its views
    sets = list(csv.DictReader(open(os.path.join(BASE, "data", "pathway_gene_sets.csv"))))
    for s in sets:
        s.update(tags(s["note"]))
        s["gene"] = s["gene_symbol"].strip().upper()
    want = {}
    for s in sets:
        d = s["direction"] if s["direction"] in ("inhibit", "activate") else "either"
        want[s["gene"]] = d if want.get(s["gene"], d) == d else "either"
    listed = {s["gene"] for s in sets}
    ev = {s["gene"] for s in sets if s["confidence"] != "hypothesis"}
    disputed = {r["gene_symbol"] for r in csv.DictReader(open(os.path.join(BASE, "data", "disputed_genes.csv")))}
    suggested = {r["gene_symbol"] for r in csv.DictReader(open(os.path.join(BASE, "data", "reviewer_suggested_genes.csv")))}
    group_names = {s["group_id"]: s["group_name"] for s in sets}

    def strict_ok(ec):
        """Right direction on at least one listed gene, wrong direction on none."""
        good = bad = False
        for g, d in act[ec].items():
            if g not in listed or d not in ("inhibit", "activate"):
                continue
            if want[g] in ("either", d):
                good = True
            else:
                bad = True
        return good and not bad

    strict = {ec for ec in act if strict_ok(ec)}
    conflicted = sorted(ec for ec in act if set(act[ec]) & listed and not strict_ok(ec))

    def view(genes, drug_filter=None):
        """clusters holding a listed gene -> {cluster index: drugs that count}"""
        out = {}
        for g in genes:
            i = gene_cluster.get(g)
            if i is None:
                continue
            ds = [e for e in clusters[i]["drugs"] if drug_filter is None or e in drug_filter]
            if ds:
                out[i] = ds
        return out

    V = {"evidence": view(ev), "evidence_strict_direction": view(ev, strict),
         "undisputed_strict_direction": view(ev - disputed, strict),
         "not_drug_informed_strict_direction": view({s["gene"] for s in sets if "drug" not in s["level"] and s["confidence"] != "hypothesis"}, strict),
         "evidence_plus_reviewer_suggested": view(ev | suggested)}
    for gid in sorted(group_names):
        V[f"group:{gid}"] = view({s["gene"] for s in sets if s["group_id"] == gid})
        V[f"evidence_without:{gid}"] = view(ev - {s["gene"] for s in sets if s["group_id"] == gid})
    kegg = list(csv.DictReader(open(os.path.join(BASE, "data", "kegg_gene_sets.csv"))))
    kegg_names = {k["set_id"]: k["set_name"] for k in kegg}
    kegg_ctrl = {k["set_id"]: k["control_disease"] for k in kegg if k["role"] == "method_control"}
    for sid in sorted(kegg_names):
        V[f"kegg:{sid}"] = view({k["gene_symbol"] for k in kegg if k["set_id"] == sid})
    V["kegg:nets_union"] = view({k["gene_symbol"] for k in kegg if k["set_id"] not in kegg_ctrl})

    def vscores(v, names):
        return [(i, cscore(ds, names)) for i, ds in sorted(V[v].items())]

    # --- against chance
    tests = []
    for v in V:
        for t, names in targets.items():
            pool = [x for x in U[t] if x is not None]
            vals = [x for _, x in vscores(v, names) if x is not None]
            r = two_sided(vals, pool, a.reps, f"chance|{v}|{t}")
            tests.append({"view": v, "target": t, "class": cls.get(t, "group"), "clusters": r["n"],
                          "drugs": len({e for ds in V[v].values() for e in ds if any(e in R[n]["pct"] for n in names)}),
                          "median_percentile": r.get("median", ""), "universe_median": r.get("pool_median", ""),
                          "p_two_sided": r.get("p_two_sided", ""), "side": r.get("side", "")})
    fam = [t for t in tests if t["view"] == "evidence" and not t["target"].startswith("GROUP:") and cls.get(t["target"]) != "BRAIN_EXTRA"]
    bh(fam)
    fam = [t for t in tests if t["view"] == "evidence" and t["target"].startswith("GROUP:") and t["target"] not in ("GROUP:LSD_ALL", "GROUP:CTRL_ALL")]
    bh(fam)

    # --- between disease groups
    pairs = [("NCL", "CTRL_BRAIN"), ("NCL", "CTRL_OTHER"), ("NCL", "CTRL_ALL"), ("NCL", "LSD_BRAIN"),
             ("NCL", "LSD_BODY"), ("NCL", "LSD_ALL"), ("LSD_BRAIN", "CTRL_BRAIN"), ("LSD_BODY", "CTRL_OTHER"),
             ("LSD_BODY", "CTRL_BRAIN"), ("LSD_BRAIN", "LSD_BODY"), ("LSD_ALL", "CTRL_ALL")]
    contrasts = []
    for A, B in pairs:
        ua, ub = U[f"GROUP:{A}"], U[f"GROUP:{B}"]
        pool = [x - y for x, y in zip(ua, ub) if x is not None and y is not None]
        for v in V:
            vals = []
            for i, ds in sorted(V[v].items()):
                x, y = cscore(ds, G[A]), cscore(ds, G[B])
                if x is not None and y is not None:
                    vals.append(x - y)
            r = two_sided(vals, pool, a.reps, f"contrast|{v}|{A}-{B}")
            contrasts.append({"view": v, "group_a": A, "group_b": B, "clusters": r["n"],
                              "median_percentile_difference": r.get("median", ""),
                              "universe_median_difference": r.get("pool_median", ""),
                              "excess_over_universe": (r["median"] - r["pool_median"]) if "median" in r else "",
                              "places_of_1748": round((r["median"] - r["pool_median"]) * 1748) if "median" in r else "",
                              "p_two_sided": r.get("p_two_sided", ""),
                              "side_for_group_a": r.get("side", "")})
    bh([c for c in contrasts if c["view"] == "evidence"])

    # --- method controls
    # Each control is tested (a) against chance, (b) against the same clusters in all other
    # diseases, and (c) against the same clusters in other diseases of the same kind only
    # (other non-lysosomal brain diseases for a brain disease, other body controls for a body
    # disease). (c) is needed because a brain disease's targets can beat the all-disease
    # comparison simply because brain drugs rank high for every brain disease.
    brain_ref = G["CTRL_BRAIN"] + extra
    body_ref = G["CTRL_OTHER"]

    def same_kind(dis):
        if dis in brain_ref:
            return [n for n in brain_ref if n != dis]
        if dis in body_ref:
            return [n for n in body_ref if n != dis]
        return []

    def specific(vw, dis, ref, label):
        """Own disease minus reference diseases, for the view's clusters against all clusters.
        Both sides use only drugs that carry a rank for the disease, in the view and in the
        universe alike."""
        if not ref:
            return {"n": 0}
        pool, vals = [], []
        for c in clusters:
            ds = [e for e in c["drugs"] if e in R[dis]["rank"]]
            x, y = cscore(ds, [dis]), cscore(ds, ref)
            if x is not None and y is not None:
                pool.append(x - y)
        for i, ds in sorted(vw.items()):
            ds = [e for e in ds if e in R[dis]["rank"]]
            x, y = cscore(ds, [dis]), cscore(ds, ref)
            if x is not None and y is not None:
                vals.append(x - y)
        return two_sided(vals, pool, a.reps, label)

    def control_row(name, setdesc, dis, vw):
        row = {"control": name, "set": setdesc, "disease": dis, "class": cls.get(dis, ""), "clusters": len(vw),
               "drugs": len({e for ds in vw.values() for e in ds})}
        if len(vw) >= MIN_UNITS:
            own = [x for x in (cscore(ds, [dis]) for i, ds in sorted(vw.items())) if x is not None]
            r = two_sided(own, [x for x in U[dis] if x is not None], a.reps, f"ctrl|{name}|{dis}")
            r2 = specific(vw, dis, [n for n in singles if n != dis], f"ctrl-all|{name}|{dis}")
            r3 = specific(vw, dis, same_kind(dis), f"ctrl-kind|{name}|{dis}")
            row.update({"median_percentile_own_disease": r.get("median", ""), "position_of_1748": round(r["median"] * 1748) if "median" in r else "",
                        "p_vs_chance": r.get("p_two_sided", ""), "side": r.get("side", ""),
                        "own_minus_all_other_diseases": r2.get("median", ""), "p_specific_all": r2.get("p_two_sided", ""), "side_specific_all": r2.get("side", ""),
                        "own_minus_same_kind_diseases": r3.get("median", ""), "p_specific_same_kind": r3.get("p_two_sided", ""), "side_specific_same_kind": r3.get("side", ""),
                        "same_kind_reference": ";".join(same_kind(dis)),
                        "position_of_same_clusters_for_NCLs": (lambda v: round(statistics.median(v) * 1748) if v else "")(
                            [x for x in (cscore(ds, G["NCL"]) for i, ds in sorted(vw.items())) if x is not None]),
                        "typical_cluster_position_for_NCLs": round(statistics.median([x for x in U["GROUP:NCL"] if x is not None]) * 1748)})
        return row

    controls = []
    # (1) KEGG disease pathway against its own disease
    for sid, dis in sorted(kegg_ctrl.items()):
        if dis in R:
            controls.append(control_row("KEGG pathway", f"{sid} {kegg_names[sid]}", dis, dict(V[f"kegg:{sid}"])))
    # (2) targets of the disease's own training-label drugs (those carry no rank): known
    # treatments, and separately known non-treatments. The labels come from
    # scripts/training_labels.py (a drug's absence from a ranking does not say which kind).
    # "same direction" keeps only drugs acting on the target in the direction a known
    # treatment does (a dopamine blocker does not count as sharing the target of a dopamine
    # activator).
    labels = {}
    lp = os.path.join(RAW, "EVERYCURE_2026-11-09_matrix-scores_training-labels.csv")
    for r in csv.DictReader(open(lp)):
        if r["ec_id"]:
            kind = "known treatments" if r["is_known_positive"] == "True" else "known non-treatments"
            labels.setdefault((r["disease"], kind), set()).add(r["ec_id"])
    for kind, directed in (("known treatments", False), ("known treatments", True), ("known non-treatments", False)):
        for dis in singles:
            lab = labels.get((dis, kind), set())
            if not lab:
                continue
            positives = sorted(e for e in lab if e in act)
            wanted = {}
            for e in positives:
                for g, d in act[e].items():
                    wanted.setdefault(g, set()).add(d)
            vw = {}
            for g in sorted(wanted):
                i = gene_cluster.get(g)
                if i is None:
                    continue
                ds = [e for e in clusters[i]["drugs"] if e in R[dis]["rank"]]
                if directed:
                    dirs = wanted[g] & {"inhibit", "activate"}
                    ds = [e for e in ds if act[e].get(g) in dirs]
                if ds:
                    vw[i] = sorted(set(vw.get(i, [])) | set(ds))
            name = f"targets of {kind}" + (", same direction" if directed else "")
            controls.append(control_row(name, f"{len(lab)} labeled drugs on the drug list, {len(positives)} with mapped targets", dis, vw))

    # --- plain drug-level medians (description only)
    dl = []
    for v in ("evidence", "evidence_strict_direction", "undisputed_strict_direction"):
        drugs = sorted({e for ds in V[v].values() for e in ds})
        for n in singles:
            xs = [R[n]["rank"][e] for e in drugs if e in R[n]["rank"]]
            dl.append({"view": v, "disease": n, "class": cls[n], "drugs": len(xs),
                       "median_rank": statistics.median(xs) if xs else "", "N": R[n]["N"]})

    # --- drug table
    med_pct = lambda ec, names: (lambda xs: round(statistics.median(xs), 4) if xs else "")([R[n]["pct"][ec] for n in names if ec in R[n]["pct"]])
    panel = G["NCL"] + G["LSD_ALL"] + G["CTRL_ALL"]
    gene_groups = {}
    for s in sets:
        gene_groups.setdefault(s["gene"], set()).add(s["group_id"])
    drows = []
    for ec in sorted({e for ds in view(listed).values() for e in ds}):
        hit = sorted(set(act[ec]) & listed)
        name = next((R[n]["names"][ec] for n in R if ec in R[n]["names"]), ec)
        drows.append({"ec_id": ec, "drug": name, "matched_genes": ";".join(hit),
                      "drug_action": ";".join(f"{g}:{act[ec][g]}" for g in hit),
                      "wanted_direction": ";".join(f"{g}:{want[g]}" for g in hit),
                      "groups": ";".join(sorted({x for g in hit for x in gene_groups[g]})),
                      "strict_direction_ok": ec in strict, "hits_a_disputed_gene_only": all(g in disputed for g in hit),
                      "typical_rank_NCL": round(med_pct(ec, G["NCL"]) * 1748) if med_pct(ec, G["NCL"]) != "" else "",
                      "typical_rank_lysosomal_brain_led": round(med_pct(ec, G["LSD_BRAIN"]) * 1748) if med_pct(ec, G["LSD_BRAIN"]) != "" else "",
                      "typical_rank_lysosomal_body_led": round(med_pct(ec, G["LSD_BODY"]) * 1748) if med_pct(ec, G["LSD_BODY"]) != "" else "",
                      "typical_rank_brain_controls": round(med_pct(ec, G["CTRL_BRAIN"]) * 1748) if med_pct(ec, G["CTRL_BRAIN"]) != "" else "",
                      "typical_rank_other_controls": round(med_pct(ec, G["CTRL_OTHER"]) * 1748) if med_pct(ec, G["CTRL_OTHER"]) != "" else "",
                      "typical_rank_all_39_diseases": round(med_pct(ec, panel) * 1748) if med_pct(ec, panel) != "" else "",
                      "rank_CLN3": R["CLN3"]["rank"].get(ec, "")})
    drows.sort(key=lambda r: (r["typical_rank_NCL"] == "", r["typical_rank_NCL"] or 0))

    # --- the CLN3 check's and the other-NCLs check's gene lists at cluster level
    recheck = []
    lists = [("CLN3", os.path.join(OS_, "cln3-check", "data", "pathway_gene_sets.csv"))]
    lists += [(os.path.basename(os.path.dirname(os.path.dirname(p))).upper(), p) for p in
              sorted(glob.glob(os.path.join(OS_, "other-ncls-check", "diseases", "cln*", "data", "pathway_gene_sets.csv")),
                     key=lambda p: int(re.sub(r"\D", "", os.path.basename(os.path.dirname(os.path.dirname(p))))))]
    for dis, path in lists:
        rows = list(csv.DictReader(open(path)))
        gv = {"A_all": {s["gene_symbol"].strip().upper() for s in rows},
              "B_not_drug_informed": {s["gene_symbol"].strip().upper() for s in rows if "drug" not in tags(s["note"])["level"]},
              "C_disease_evidence": {s["gene_symbol"].strip().upper() for s in rows if s["confidence"] in ("disease evidence", "CLN3 evidence")}}
        others = [n for n in G["NCL"] if n != dis]
        for vn, genes in gv.items():
            vw = view(genes)
            own = [cscore(ds, [dis]) for i, ds in sorted(vw.items())]
            own = [x for x in own if x is not None]
            r = two_sided(own, [x for x in U[dis] if x is not None], a.reps, f"recheck|{dis}|{vn}")
            pool, vals = [], []
            for i, c in enumerate(clusters):
                x, y = U[dis][i], cscore(c["drugs"], others)
                if x is not None and y is not None:
                    pool.append(x - y)
            for i, ds in sorted(vw.items()):
                x, y = cscore(ds, [dis]), cscore(ds, others)
                if x is not None and y is not None:
                    vals.append(x - y)
            r2 = two_sided(vals, pool, a.reps, f"recheck-spec|{dis}|{vn}")
            recheck.append({"disease": dis, "view": vn, "clusters": len(own),
                            "median_percentile": r.get("median", ""), "p_vs_chance": r.get("p_two_sided", ""), "side": r.get("side", ""),
                            "own_minus_sibling_NCLs": r2.get("median", ""), "universe_own_minus_siblings": r2.get("pool_median", ""),
                            "p_specific": r2.get("p_two_sided", ""), "side_specific": r2.get("side", "")})

    out = os.path.join(BASE, "out")

    def write(name, rows):
        keys = []
        for r in rows:
            keys += [k for k in r if k not in keys]
        with open(os.path.join(out, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

    write("cluster_tests.csv", tests)
    write("cluster_contrasts.csv", contrasts)
    write("method_controls.csv", controls)
    write("drug_level_medians.csv", dl)
    write("matched_drugs.csv", drows)
    write("ncl_views_per_target.csv", recheck)
    # How closely does a disease's ranking follow the model's typical ranking for brain
    # diseases, and for body diseases? Reference panels hold only non-lysosomal diseases
    # (8 brain: the four brain controls and the four extra brain diseases; 5 body controls),
    # never the disease itself, so the 13 near-identical NCLs cannot outvote the rest.
    def spearman(x, y):
        def rk(v):
            v = np.asarray(v, dtype=float)
            order = np.argsort(v, kind="mergesort")
            r = np.empty(len(v))
            r[order] = np.arange(len(v), dtype=float)
            # average ranks over ties
            sv = v[order]
            start = 0
            for k in range(1, len(v) + 1):
                if k == len(v) or sv[k] != sv[start]:
                    r[order[start:k]] = (start + k - 1) / 2.0
                    start = k
            return r
        return float(np.corrcoef(rk(x), rk(y))[0, 1])

    def agreement(n, ref):
        ref = [m for m in ref if m != n]
        xs, ys = [], []
        for e in sorted(R[n]["pct"]):
            v = [R[m]["pct"][e] for m in ref if e in R[m]["pct"]]
            if len(v) >= max(2, len(ref) // 2):
                xs.append(R[n]["pct"][e]); ys.append(statistics.median(v))
        return round(spearman(xs, ys), 3)

    nlab = {}
    for (d, kind), ecs in labels.items():
        nlab.setdefault(d, {})[kind] = len(ecs)
    pop = []
    for n in panel + extra:
        pop.append({"disease": n, "class": cls[n],
                    "known_treatments_on_list": nlab.get(n, {}).get("known treatments", 0),
                    "known_non_treatments_on_list": nlab.get(n, {}).get("known non-treatments", 0),
                    "ranked_drugs": R[n]["N"],
                    "agreement_with_typical_brain_disease_ranking": agreement(n, brain_ref),
                    "agreement_with_typical_body_disease_ranking": agreement(n, body_ref)})
    write("generic_ranking.csv", pop)
    inputs = [(os.path.join(RAW, R[n]["file"]), "Every Cure MATRIX scores, 9 Nov 2026 release") for n in sorted(R)]
    inputs += [(lp, "Every Cure MATRIX training labels, 9 Nov 2026 release (training_labels.py)")]
    inputs += [os.path.join(BASE, "data", x) for x in ("drug_gene_actions.csv", "pathway_gene_sets.csv",
                                                       "disputed_genes.csv", "reviewer_suggested_genes.csv",
                                                       "kegg_gene_sets.csv")]
    inputs += [p for _, p in lists]
    params = {"seed": SEED, "reps": a.reps, "min_units": MIN_UNITS, "groups": G, "brain_extra": extra}
    for name in ("cluster_tests.csv", "cluster_contrasts.csv", "method_controls.csv", "drug_level_medians.csv",
                 "matched_drugs.csv", "ncl_views_per_target.csv", "generic_ranking.csv"):
        write_provenance(os.path.join(out, name), inputs, params)
    summary = {"seed": SEED, "reps": a.reps, "groups": G, "brain_extra": extra,
               "universe_clusters": len(clusters), "universe_genes": len(gene_drugs), "mapped_ranked_drugs": len(act),
               "listed_genes": len(listed), "listed_genes_with_a_drug": len(listed & set(gene_drugs)),
               "view_clusters": {v: len(x) for v, x in V.items()},
               "view_drugs": {v: len({e for ds in x.values() for e in ds}) for v, x in V.items()},
               "evidence_clusters": [clusters[i]["id"] + f" ({len(ds)} drugs)" for i, ds in sorted(V["evidence"].items())],
               "strict_direction_drugs": len(strict & {e for ds in V["evidence"].values() for e in ds}),
               "conflicted_or_unknown_direction_drugs": [next((R[n]["names"][e] for n in R if e in R[n]["names"]), e) for e in conflicted],
               "files": {n: R[n]["file"] for n in sorted(R)}}
    with open(os.path.join(out, "lysosomal_tests.json"), "w") as f:
        json.dump(summary, f, indent=1)
    write_provenance(os.path.join(out, "lysosomal_tests.json"), inputs, params)
    print(json.dumps({k: summary[k] for k in ("universe_clusters", "universe_genes", "listed_genes_with_a_drug", "view_clusters", "view_drugs", "strict_direction_drugs")}, indent=1))


if __name__ == "__main__":
    main()
