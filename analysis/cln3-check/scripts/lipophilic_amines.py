#!/usr/bin/env python3
"""Exploratory test for the CLN3 check (the rule and the tests were fixed before any number was computed).

Question: do the approved drugs that worked in the two CLN3 drug screens (Soldati 2021, Petcherski 2019)
share one chemical property (a fat-soluble molecule with a basic amine, the kind that collects in
lysosomes), and how does Every Cure rank drugs with that property for CLN3?

Rule: molecular weight <= 900, Crippen logP >= 3.0 and at least one basic aliphatic amine nitrogen
(AMINE_SMARTS below), computed on the largest fragment of the ChEMBL structure.
Test A: Fisher's exact test (one-sided) of the screens' hits against all other scored drugs.
Test B: the median CLN3 rank of the drugs with the property against random groups of the same size, and
their CLN3 percentile minus their median percentile over 8 non-lysosomal brain diseases (BRAIN), against
random splits of the drugs (two-sided). 20,000 draws, seed 20261128.

Needs RDKit (python3 -m venv .venv && .venv/bin/pip install rdkit; run with .venv/bin/python).
Structures come from ChEMBL's public web service and are cached in data/chembl/structures.json.
Writes out/lipophilic_amines.json and out/lipophilic_amines.csv (one row per scored drug with a structure).
Usage: python3 lipophilic_amines.py
"""
import csv, glob, json, os, random, statistics, time, urllib.request
from math import comb
from rdkit import Chem, RDLogger
from rdkit.Chem import Crippen, Descriptors

RDLogger.DisableLog("rdApp.*")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..")
# the repository root: the first folder above this script that holds datasets/
ROOT = next(p for p in (os.path.abspath(os.path.join(HERE, *[".."] * k)) for k in range(1, 9))
            if os.path.isdir(os.path.join(p, "datasets")))
EV = os.path.join(ROOT, "datasets", "everycure")
CACHE = os.path.join(BASE, "data", "chembl", "structures.json")
BRAIN = ["ALZHEIMER", "DRAVET", "EPILEPSY", "HUNTINGTON", "MS", "PARKINSON", "RETT", "SMA2"]
AMINE_SMARTS = "[NX3;+0;!$(N-C=[O,S,N]);!$(N-[a]);!$(N-[S,P,O,N]);!$(N-C#N)]-[CX4]"
AMINE = Chem.MolFromSmarts(AMINE_SMARTS)
SOLDATI, PETCHERSKI = "34411438", "31783699"
REPS, SEED = 20000, 20261128


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def structures(ids):
    """SMILES per ChEMBL ID, cached. A batch reply can leave IDs out, so an ID is recorded as having no
    structure only when ChEMBL answers for it alone and gives none; a failed request records nothing."""
    have = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

    def ask(chunk):
        url = "https://www.ebi.ac.uk/chembl/api/data/molecule.json?limit=100&molecule_chembl_id__in=" + ",".join(chunk)
        for attempt in range(4):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "family-research-script"}), timeout=90))
                return {m["molecule_chembl_id"]: ((m.get("molecule_structures") or {}).get("canonical_smiles") or "") for m in d.get("molecules", [])}
            except Exception:
                time.sleep(3 * (attempt + 1))
        return None

    for size in (20, 5, 1):
        todo = [i for i in ids if i not in have]
        for k in range(0, len(todo), size):
            chunk = todo[k:k + size]
            got = ask(chunk)
            if got is None:
                continue
            for i in chunk:
                if i in got:
                    have[i] = got[i]
                elif size == 1:
                    have[i] = ""          # asked alone and not returned: ChEMBL has no such record
            json.dump(have, open(CACHE, "w"))
            time.sleep(0.25)
    missing = [i for i in ids if i not in have]
    if missing:
        raise SystemExit(f"{len(missing)} structures still not fetched; run again")
    return have


def classify(smiles):
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None:
        return None
    frags = Chem.GetMolFrags(mol, asMols=True)
    mol = max(frags, key=lambda m: m.GetNumHeavyAtoms())      # the drug, not its counter-ion
    mw, logp = Descriptors.MolWt(mol), Crippen.MolLogP(mol)
    amine = mol.HasSubstructMatch(AMINE)
    return {"mw": round(mw, 1), "logp": round(logp, 2), "basic_amine": amine, "lipophilic_amine": bool(mw <= 900 and logp >= 3.0 and amine)}


def fisher_greater(a, b, c, d):
    """P(at least a of the a+b hits have the property) under the hypergeometric null."""
    n, K, N = a + b, a + c, a + b + c + d
    return sum(comb(K, x) * comb(N - K, n - x) for x in range(a, min(n, K) + 1)) / comb(N, n)


def main():
    gmap = {r["ec_id"]: r for r in csv.DictReader(open(os.path.join(BASE, "data", "drug_gene_map.csv")))}
    cln3_file = glob.glob(os.path.join(EV, "*matrix-scores_CLN3_MONDO-*.csv"))[0]
    cln3 = list(csv.DictReader(open(cln3_file)))
    score_files = [(cln3_file, "Every Cure MATRIX scores, 9 Nov 2026 release")]
    N = len(cln3)
    smi = structures(sorted({gmap[r["ec_id"]]["chembl_id"] for r in cln3 if gmap.get(r["ec_id"], {}).get("chembl_id")}))
    brain = {}
    for b in BRAIN:
        bfile = glob.glob(os.path.join(EV, f"*matrix-scores_{b}_MONDO-*.csv"))[0]
        score_files.append((bfile, "Every Cure MATRIX scores, 9 Nov 2026 release"))
        rows = list(csv.DictReader(open(bfile)))
        brain[b] = {r["ec_id"]: int(r["rank_drug"]) / len(rows) for r in rows}
    ev = collections_by_drug()
    out = []
    for r in cln3:
        cid = gmap.get(r["ec_id"], {}).get("chembl_id", "")
        c = classify(smi.get(cid, ""))
        if c is None:
            continue
        pct = int(r["rank_drug"]) / N
        others = [brain[b][r["ec_id"]] for b in BRAIN if r["ec_id"] in brain[b]]
        key = "".join(ch for ch in r["drug"].lower() if ch.isalnum())
        out.append({"rank": int(r["rank_drug"]), "drug": r["drug"], "drug_class": r["drug_class"], "chembl_id": cid, **c,
                    "cln3_percentile": round(pct, 4), "brain_median_percentile": round(statistics.median(others), 4) if others else "",
                    "cln3_minus_brain": round(pct - statistics.median(others), 4) if others else "",
                    "soldati_hit": key in ev[SOLDATI], "petcherski_hit": key in ev[PETCHERSKI]})
    with open(os.path.join(BASE, "out", "lipophilic_amines.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    inputs = [os.path.join(BASE, "data", "drug_gene_map.csv"), os.path.join(BASE, "data", "drug_evidence.csv"),
              (CACHE, "ChEMBL structures (canonical SMILES) cached from the ChEMBL web service")] + score_files
    params = {"reps": REPS, "seed": SEED, "brain_diseases": BRAIN, "amine_smarts": AMINE_SMARTS,
              "rule": "MW <= 900 and Crippen logP >= 3.0 and a basic amine", "screens": [SOLDATI, PETCHERSKI]}
    write_provenance(os.path.join(BASE, "out", "lipophilic_amines.csv"), inputs, params)

    la = [x for x in out if x["lipophilic_amine"]]
    rest = [x for x in out if not x["lipophilic_amine"]]
    res = {"rule": "MW <= 900, Crippen logP >= 3.0, at least one basic aliphatic amine nitrogen (RDKit SMARTS in the script)",
           "scored_drugs": N, "with_structure": len(out), "lipophilic_amines": len(la), "share": round(len(la) / len(out), 3)}

    def test_a(flag):
        hits = [x for x in out if x[flag]]
        a = sum(x["lipophilic_amine"] for x in hits); b = len(hits) - a
        c = len(la) - a; d = len(out) - len(hits) - c
        return {"hits_scored_with_structure": len(hits), "hits_that_are_lipophilic_amines": a,
                "share_among_hits": round(a / len(hits), 3) if hits else None, "share_among_all_others": round(c / (c + d), 3),
                "p_fisher_one_sided": round(fisher_greater(a, b, c, d), 5),
                "hits": sorted(f'{x["drug"]} ({"yes" if x["lipophilic_amine"] else "no"}; logP {x["logp"]})' for x in hits)}
    res["test_A_soldati_2021"] = test_a("soldati_hit")
    res["test_A_petcherski_2019"] = test_a("petcherski_hit")
    both = [x for x in out if x["soldati_hit"] or x["petcherski_hit"]]
    a = sum(x["lipophilic_amine"] for x in both)
    res["test_A_both_screens"] = {"hits": len(both), "lipophilic_amines": a,
                                  "p_fisher_one_sided": round(fisher_greater(a, len(both) - a, len(la) - a, len(out) - len(both) - (len(la) - a)), 5)}

    # Post hoc sensitivity result, reported separately: clomiphene, a hit of Petcherski 2019,
    # is scored by Every Cure but ChEMBL holds no structure for the record it maps to (a mixture of two
    # forms), so the rule above leaves it out. Its structure is given here by hand.
    clo = classify("CCN(CC)CCOc1ccc(cc1)C(=C(Cl)c1ccccc1)c1ccccc1")
    if clo and not any(x["drug"].lower() == "clomifene" for x in out):
        k = 1 if clo["lipophilic_amine"] else 0
        pet = [x for x in out if x["petcherski_hit"]]
        a = sum(x["lipophilic_amine"] for x in pet) + k
        n_hits, n_la, n_all = len(pet) + 1, len(la) + k, len(out) + 1
        a2 = sum(x["lipophilic_amine"] for x in both) + k
        res["sensitivity_with_clomiphene"] = {
            "note": "post hoc; clomiphene's structure entered by hand because ChEMBL has none for its mapped record",
            "clomiphene": clo,
            "petcherski_hits": n_hits, "petcherski_lipophilic_amines": a,
            "p_fisher_one_sided_petcherski": round(fisher_greater(a, n_hits - a, n_la - a, n_all - n_hits - (n_la - a)), 5),
            "both_screens_hits": len(both) + 1, "both_screens_lipophilic_amines": a2,
            "p_fisher_one_sided_both": round(fisher_greater(a2, len(both) + 1 - a2, n_la - a2, n_all - len(both) - 1 - (n_la - a2)), 5)}

    rng = random.Random(SEED)
    med = statistics.median(x["rank"] for x in la)
    sims = [statistics.median(rng.sample(range(1, N + 1), len(la))) for _ in range(REPS)]
    res["test_B_rank_for_CLN3"] = {"n": len(la), "median_rank": med, "p_better_or_equal": sum(s <= med for s in sims) / REPS,
                                   "median_rank_all_other_drugs": statistics.median(x["rank"] for x in rest)}
    d_la = [x["cln3_minus_brain"] for x in la if x["cln3_minus_brain"] != ""]
    d_rest = [x["cln3_minus_brain"] for x in rest if x["cln3_minus_brain"] != ""]
    obs = statistics.median(d_la) - statistics.median(d_rest)
    pool, k = d_la + d_rest, len(d_la)
    le = ge = 0
    for _ in range(REPS):
        rng.shuffle(pool)
        v = statistics.median(pool[:k]) - statistics.median(pool[k:])
        le += v <= obs; ge += v >= obs
    res["test_B_specific_to_CLN3"] = {
        "meaning": "percentile for CLN3 minus median percentile across 8 non-lysosomal brain diseases; negative = ranked better for CLN3",
        "median_lipophilic_amines": round(statistics.median(d_la), 4), "median_all_other_drugs": round(statistics.median(d_rest), 4),
        "difference": round(obs, 4), "p_two_sided": round(min(1.0, 2 * (min(le, ge) + 1) / (REPS + 1)), 4),
        "median_brain_percentile_lipophilic_amines": round(statistics.median(x["brain_median_percentile"] for x in la if x["brain_median_percentile"] != ""), 4),
        "median_brain_percentile_all_other_drugs": round(statistics.median(x["brain_median_percentile"] for x in rest if x["brain_median_percentile"] != ""), 4)}
    with open(os.path.join(BASE, "out", "lipophilic_amines.json"), "w") as f:
        json.dump(res, f, indent=2)
    write_provenance(os.path.join(BASE, "out", "lipophilic_amines.json"), inputs, params)
    print(json.dumps(res, indent=2))


def collections_by_drug():
    """Drug names (normalized) marked improved in the evidence table, by the PubMed ID of the screen."""
    alias = {"clomiphene": "clomifene"}
    ev = {SOLDATI: set(), PETCHERSKI: set()}
    for r in csv.DictReader(open(os.path.join(BASE, "data", "drug_evidence.csv"))):
        if r["pmid_or_nct"] in ev and r["outcome_direction"] == "improved":
            k = "".join(ch for ch in r["drug"].lower() if ch.isalnum())
            ev[r["pmid_or_nct"]].add(alias.get(k, k))
    return ev


if __name__ == "__main__":
    main()
