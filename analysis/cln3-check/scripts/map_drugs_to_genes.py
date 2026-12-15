#!/usr/bin/env python3
"""Map each drug in Every Cure's drug list to the human genes its curated ChEMBL
mechanisms act on.

Inputs:  ../data/chembl/*.json (from fetch_chembl.py); Every Cure's drug list,
         fetched from the Hugging Face rows API and cached to
         ../data/everycure_drug_list.json.
Output:  ../data/drug_gene_map.csv, one row per Every Cure drug:
         ec_id, name, chembl_id, match (how the name matched), genes (human
         gene symbols, ';'-separated), non_human_targets, mechanisms.

Matching is by normalized name: the Every Cure name, its synonyms and
aggregated_with entries against ChEMBL preferred names and synonyms. A salt or
form resolves to its ChEMBL parent. Every Cure ranks are not read here.

Usage: python3 map_drugs_to_genes.py
"""
import csv
import json
import os
import re
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CH = os.path.join(DATA, "chembl")
ROWS = "https://datasets-server.huggingface.co/rows"


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def drug_list():
    cache = os.path.join(DATA, "everycure_drug_list.json")
    if os.path.exists(cache):
        return json.load(open(cache))
    rows, off = [], 0
    while True:
        u = ROWS + "?" + urllib.parse.urlencode(dict(dataset="everycure/drug-list", config="default",
                                                     split="train", offset=off, length=100))
        for i in range(5):
            try:
                d = json.load(urllib.request.urlopen(u, timeout=60))
                break
            except Exception:
                time.sleep(5 * (i + 1))
        else:
            raise SystemExit(f"drug list fetch failed at offset {off}")
        got = [x["row"] for x in d["rows"]]
        rows += got
        off += len(got)
        if not got or off >= d["num_rows_total"]:
            break
    json.dump(rows, open(cache, "w"))
    return rows


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        return v
    v = str(v).strip()
    if v.startswith("["):
        try:
            return json.loads(v.replace("'", '"'))
        except Exception:
            return [x.strip(" '\"") for x in v.strip("[]").split(",")]
    return [x.strip() for x in re.split(r"[;|]", v) if x.strip()]


def main():
    mech = json.load(open(os.path.join(CH, "mechanisms.json")))
    mols = json.load(open(os.path.join(CH, "molecules.json")))
    targets = {t["target_chembl_id"]: t for t in json.load(open(os.path.join(CH, "targets.json")))}

    parent = {}
    name_index = {}  # normalized name -> set of parent ChEMBL ids
    for m in mols:
        cid = m["molecule_chembl_id"]
        h = m.get("molecule_hierarchy") or {}
        p = h.get("parent_chembl_id") or cid
        parent[cid] = p
        names = [m.get("pref_name")] + [s.get("molecule_synonym") for s in (m.get("molecule_synonyms") or [])]
        for n in names:
            if n:
                name_index.setdefault(norm(n), set()).add(p)

    def target_genes(tid):
        t = targets.get(tid) or {}
        human = (t.get("organism") == "Homo sapiens")
        broad = t.get("target_type") == "PROTEIN COMPLEX GROUP"
        genes = set()
        for c in t.get("target_components") or []:
            for s in c.get("target_component_synonyms") or []:
                if s.get("syn_type") == "GENE_SYMBOL":
                    genes.add(s["component_synonym"].upper())
        return human, broad, genes, t.get("pref_name") or tid

    by_parent = {}
    for r in mech:
        cid = r.get("parent_molecule_chembl_id") or parent.get(r.get("molecule_chembl_id"), r.get("molecule_chembl_id"))
        by_parent.setdefault(cid, []).append(r)

    search_cache_path = os.path.join(CH, "name_search.json")
    search_cache = json.load(open(search_cache_path)) if os.path.exists(search_cache_path) else {}

    def chembl_search(name):
        """Second pass for names not in the local index: ChEMBL free-text search,
        accepted only when a hit's preferred name or a synonym equals the name."""
        if name in search_cache:
            return set(search_cache[name])
        u = "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?" + urllib.parse.urlencode(
            {"q": name, "limit": 5, "only": "molecule_chembl_id,pref_name,molecule_synonyms,molecule_hierarchy"})
        hits = set()
        try:
            req = urllib.request.Request(u, headers={"Accept": "application/json"})
            for m in json.load(urllib.request.urlopen(req, timeout=60)).get("molecules", []):
                names = [m.get("pref_name")] + [s.get("molecule_synonym") for s in (m.get("molecule_synonyms") or [])]
                if norm(name) in {norm(x) for x in names if x}:
                    h = m.get("molecule_hierarchy") or {}
                    hits.add(h.get("parent_chembl_id") or m["molecule_chembl_id"])
        except Exception:
            return set()
        search_cache[name] = sorted(hits)
        return hits

    out = []
    for d in drug_list():
        cands, how = set(), ""
        for label, names in [("name", [d.get("name")]), ("synonym", as_list(d.get("synonyms"))),
                             ("aggregated_with", as_list(d.get("aggregated_with")))]:
            for n in names:
                hit = name_index.get(norm(n))
                if hit:
                    cands |= hit
                    how = how or label
            if cands:
                break
        if not cands:
            cands = chembl_search(d["name"])
            how = "chembl_search" if cands else ""
        genes, broad_genes, nonhuman, moas = set(), set(), set(), set()
        for cid in sorted(cands):
            for r in by_parent.get(cid, []):
                if r.get("mechanism_of_action"):
                    moas.add(r["mechanism_of_action"])
                if r.get("target_chembl_id"):
                    human, broad, g, tname = target_genes(r["target_chembl_id"])
                    # A "protein complex group" (for example all 26 voltage-gated calcium
                    # channel genes for gabapentin) is too loose to say which gene a drug
                    # acts on; those genes are kept apart and never count as a pathway match.
                    if not human:
                        nonhuman.add(tname)
                    elif broad:
                        broad_genes.update(g)
                    else:
                        genes.update(g)
        # Supplement, marked "[supplement]" in the mechanisms column: ChEMBL records rapalogs as FKBP1A
        # inhibitors; the drug-FKBP1A complex then inhibits mTORC1. Add MTOR only
        # where Every Cure's own curated drug_class says "mTOR inhibitor", so the
        # calcineurin inhibitors that also bind FKBP1A (tacrolimus, pimecrolimus)
        # are not tagged.
        if "FKBP1A" in genes and (d.get("drug_class") or "").strip().lower() == "mtor inhibitor":
            genes.add("MTOR")
            moas.add("[supplement] mTORC1 inhibition via FKBP1A complex (Every Cure drug_class: mTOR inhibitor)")
        out.append({"ec_id": d["id"], "name": d["name"], "chembl_id": ";".join(sorted(cands)),
                    "match": how or "none", "genes": ";".join(sorted(genes)), "broad_target_genes": ";".join(sorted(broad_genes - genes)),
                    "non_human_targets": ";".join(sorted(nonhuman)), "mechanisms": " | ".join(sorted(moas))})
    json.dump(search_cache, open(search_cache_path, "w"))
    path = os.path.join(DATA, "drug_gene_map.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    chembl = "ChEMBL 37, fetched 26 Nov 2026 (data/chembl/status.json)"
    write_provenance(path, [
        (os.path.join(DATA, "everycure_drug_list.json"), "Every Cure drug list (Hugging Face everycure/drug-list)"),
        (os.path.join(CH, "mechanisms.json"), chembl), (os.path.join(CH, "molecules.json"), chembl),
        (os.path.join(CH, "targets.json"), chembl),
        (search_cache_path, "cache of ChEMBL name searches written by this script"),
        {"url": "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json", "role": "names not in the cache"}])
    n = len(out)
    matched = sum(1 for r in out if r["chembl_id"])
    withmech = sum(1 for r in out if r["mechanisms"])
    withgene = sum(1 for r in out if r["genes"])
    print(f"{n} drugs; matched to ChEMBL {matched}; with a curated mechanism {withmech}; with a human gene {withgene}")


if __name__ == "__main__":
    main()
