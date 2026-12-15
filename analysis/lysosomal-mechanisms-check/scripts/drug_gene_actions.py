#!/usr/bin/env python3
"""Add ChEMBL's action type to the CLN3 check's drug-to-gene map.

The CLN3 check's map (../../cln3-check/data/drug_gene_map.csv) says which human
genes each Every Cure drug acts on, but not what the drug does to them. This script
re-reads the same ChEMBL 37 tables and writes one row per drug and gene with the
action types ChEMBL records (INHIBITOR, AGONIST, ...) and a direction:
  inhibit   every recorded action lowers the protein's activity
  activate  every recorded action raises it (or supplies the protein)
  mixed     both kinds are recorded
  unknown   ChEMBL gives no action, or one that says neither (MODULATOR, BINDING AGENT)
The genes written are exactly those in the CLN3 check's map (broad "protein complex group"
targets stay excluded; the rapalog MTOR supplement is carried as INHIBITOR). The S1P receptor
modulators are read as functional antagonists of S1PR1 (see the comment in main()).
No Every Cure rank is read. Output: ../data/drug_gene_actions.csv
Usage: python3 drug_gene_actions.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
C1 = os.path.abspath(os.path.join(HERE, "..", "..", "cln3-check", "data"))
OUT = os.path.join(HERE, "..", "data", "drug_gene_actions.csv")

INHIBIT = {"FUNCTIONAL ANTAGONIST (supplement)", "INHIBITOR", "ANTAGONIST", "BLOCKER", "NEGATIVE ALLOSTERIC MODULATOR", "INVERSE AGONIST",
           "DEGRADER", "NEGATIVE MODULATOR", "ALLOSTERIC ANTAGONIST", "ANTISENSE INHIBITOR",
           "RNAI INHIBITOR", "SEQUESTERING AGENT", "GENE EDITING NEGATIVE MODULATOR"}
ACTIVATE = {"AGONIST", "PARTIAL AGONIST", "ACTIVATOR", "POSITIVE ALLOSTERIC MODULATOR", "OPENER",
            "POSITIVE MODULATOR", "STABILISER", "EXOGENOUS PROTEIN", "EXOGENOUS GENE"}


def write_provenance(out, inputs, params=None, notes=None):
    """Provenance hook. This repository records a checksum for every file in PROVENANCE.csv,
    so here it does nothing."""
    return None


def direction(actions):
    inh, act = bool(actions & INHIBIT), bool(actions & ACTIVATE)
    return "mixed" if inh and act else "inhibit" if inh else "activate" if act else "unknown"


def main():
    mech = json.load(open(os.path.join(C1, "chembl", "mechanisms.json")))
    mols = json.load(open(os.path.join(C1, "chembl", "molecules.json")))
    targets = {t["target_chembl_id"]: t for t in json.load(open(os.path.join(C1, "chembl", "targets.json")))}
    parent = {m["molecule_chembl_id"]: ((m.get("molecule_hierarchy") or {}).get("parent_chembl_id") or m["molecule_chembl_id"]) for m in mols}
    by_parent = {}
    for r in mech:
        cid = r.get("parent_molecule_chembl_id") or parent.get(r.get("molecule_chembl_id"), r.get("molecule_chembl_id"))
        by_parent.setdefault(cid, []).append(r)

    def genes_of(tid):
        t = targets.get(tid) or {}
        if t.get("organism") != "Homo sapiens" or t.get("target_type") == "PROTEIN COMPLEX GROUP":
            return set()
        return {s["component_synonym"].upper() for c in t.get("target_components") or []
                for s in c.get("target_component_synonyms") or [] if s.get("syn_type") == "GENE_SYMBOL"}

    rows, mismatch = [], 0
    for d in csv.DictReader(open(os.path.join(C1, "drug_gene_map.csv"))):
        want = {g for g in d["genes"].split(";") if g}
        acts = {}
        for cid in [c for c in d["chembl_id"].split(";") if c]:
            for r in by_parent.get(cid, []):
                for g in genes_of(r.get("target_chembl_id")):
                    acts.setdefault(g, set()).add(r.get("action_type") or "NONE")
        if "MTOR" in want and "MTOR" not in acts:
            acts["MTOR"] = {"INHIBITOR"}  # the CLN3 check's rapalog supplement (map_drugs_to_genes.py)
        if set(acts) != want:
            mismatch += 1
        for g in sorted(want):
            a = acts.get(g, {"NONE"})
            # Supplement: the approved S1P receptor
            # modulators (fingolimod, siponimod, ozanimod, ponesimod, etrasimod) are recorded by
            # ChEMBL as S1PR1 agonists or modulators, but they work by making the receptor
            # disappear from the cell surface, so in effect they switch S1PR1 signaling off.
            if g == "S1PR1" and a & {"AGONIST", "MODULATOR"}:
                a = {"FUNCTIONAL ANTAGONIST (supplement)"}
            rows.append({"ec_id": d["ec_id"], "name": d["name"], "gene": g,
                         "actions": ";".join(sorted(a)), "direction": direction(a)})
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["ec_id", "name", "gene", "actions", "direction"])
        w.writeheader()
        w.writerows(rows)
    chembl = "ChEMBL 37, fetched 26 Nov 2026 (cln3-check data/chembl/status.json)"
    write_provenance(OUT, [os.path.join(C1, "drug_gene_map.csv"), (os.path.join(C1, "chembl", "mechanisms.json"), chembl),
                           (os.path.join(C1, "chembl", "molecules.json"), chembl),
                           (os.path.join(C1, "chembl", "targets.json"), chembl)],
                     {"inhibit": sorted(INHIBIT), "activate": sorted(ACTIVATE),
                      "supplements": ["MTOR as INHIBITOR (CLN3 check rapalog supplement)",
                                      "S1PR1 AGONIST or MODULATOR read as FUNCTIONAL ANTAGONIST"]})
    import collections
    print(len(rows), "drug-gene rows;", len({r["ec_id"] for r in rows}), "drugs;",
          "drugs whose gene set differs from the CLN3 check's map:", mismatch)
    print(collections.Counter(r["direction"] for r in rows))


if __name__ == "__main__":
    main()
