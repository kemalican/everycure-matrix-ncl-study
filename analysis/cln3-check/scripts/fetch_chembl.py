#!/usr/bin/env python3
"""Download the public ChEMBL tables the CLN3 check needs.

Fetches, from the ChEMBL REST API (https://www.ebi.ac.uk/chembl/api/data):
  - every curated drug mechanism (mechanism.json, about 7,600 rows),
  - names and synonyms of every approved molecule (max_phase=4),
  - gene symbols for every target named in a mechanism.
Writes JSON files to ../data/chembl/. Only drug, target and gene identifiers
are sent; nothing about any patient.

Usage: python3 fetch_chembl.py
"""
import json
import os
import time
import urllib.parse
import urllib.request

API = "https://www.ebi.ac.uk/chembl/api/data"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "chembl")


def get(path, params, tries=5):
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def paged(path, key, params):
    rows, off = [], 0
    while True:
        d = get(path, {**params, "limit": 1000, "offset": off})
        rows += d[key]
        off += 1000
        if off >= d["page_meta"]["total_count"]:
            return rows, d


def batched(path, key, id_field, ids, only, size=50):
    rows, ids = [], sorted(set(ids))
    for i in range(0, len(ids), size):
        chunk = ids[i:i + size]
        d = get(path, {f"{id_field}__in": ",".join(chunk), "only": only, "limit": 1000})
        rows += d[key]
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    status = get("status.json", {})
    mech, _ = paged("mechanism.json", "mechanisms", {})
    mols, _ = paged("molecule.json", "molecules",
                    {"max_phase": 4, "only": "molecule_chembl_id,pref_name,molecule_synonyms,molecule_hierarchy,max_phase,molecule_type"})
    # also fetch any mechanism molecule (or its parent) not in the approved set, so salts and parents resolve
    have = {m["molecule_chembl_id"] for m in mols}
    extra = {x for r in mech for x in (r.get("molecule_chembl_id"), r.get("parent_molecule_chembl_id")) if x and x not in have}
    mols += batched("molecule.json", "molecules", "molecule_chembl_id", extra,
                    "molecule_chembl_id,pref_name,molecule_synonyms,molecule_hierarchy,max_phase,molecule_type")
    tids = {r["target_chembl_id"] for r in mech if r.get("target_chembl_id")}
    targets = batched("target.json", "targets", "target_chembl_id", tids,
                      "target_chembl_id,pref_name,target_type,organism,target_components")
    for name, obj in [("status", status), ("mechanisms", mech), ("molecules", mols), ("targets", targets)]:
        with open(os.path.join(OUT, f"{name}.json"), "w") as f:
            json.dump(obj, f)
    print(f"ChEMBL {status.get('chembl_db_version')} ({status.get('chembl_release_date')}): "
          f"{len(mech)} mechanisms, {len(mols)} molecules, {len(targets)} targets")


if __name__ == "__main__":
    main()
