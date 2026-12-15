#!/usr/bin/env python3
"""Download the third-party files the studies read, into datasets/ (ignored by git).

  python3 tools/fetch_datasets.py                 everything missing
  python3 tools/fetch_datasets.py --list          show what would be fetched; downloads nothing
  python3 tools/fetch_datasets.py CLN3 PARKINSON  only these disease labels
  python3 tools/fetch_datasets.py --help

Reads datasets/extracts.tsv (the list of downloads the studies used) and fetches:
  - one Every Cure matrix-scores extract per disease, through tools/everycure_scores.py
    (Hugging Face datasets-server API; a few minutes per disease, no full download);
  - the KEGG pathway files, from https://rest.kegg.jp;
  - the Open Targets Platform genetic-evidence extracts (release 26.09) that the lysosomal-mechanisms
    check's brain-matched controls read (scripts/brain_controls.py): for each disease, the first
    200 associated targets ordered by genetic-association score, from the Open Targets
    GraphQL API. Open Targets Platform data is CC0 1.0
    (https://platform-docs.opentargets.org/licence).
A file that already exists is never overwritten. After each download the file is compared
with the one the studies used:
  - Every Cure and KEGG: by the checksum recorded in extracts.tsv. A difference usually
    means a newer release than the one the studies used (see datasets/README.md).
  - Open Targets: by the genes the study reads from the file (the top 100 targets with a
    genetic-association score above zero), because the API returns rows with equal scores
    in no fixed order and the file records its fetch date, so the bytes never repeat.
Other downloads (training labels, knowledge-graph links, ChEMBL) are made by the study
scripts named in datasets/README.md.
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

SCORES = re.compile(r"^EVERYCURE_\d{4}-\d{2}-\d{2}_matrix-scores_([A-Za-z0-9-]+)_MONDO-(\d+)\.csv$")
KEGG = re.compile(r"^KEGG_\d{4}-\d{2}-\d{2}_pathway_([a-z]+\d+)\.txt$")
OPENTARGETS = re.compile(r"^OPENTARGETS_(\d{2}\.\d{2})_genetic-association-targets_([A-Za-z0-9-]+)_((?:MONDO|EFO)_\d+)\.json$")

# Open Targets Platform (CC0 1.0). The API serves only the current release; the release
# the studies used stays downloadable in bulk from the archive below.
OT_API = "https://api.platform.opentargets.org/api/v4/graphql"
OT_LICENSE = "CC0 1.0, https://platform-docs.opentargets.org/licence"
OT_ARCHIVE = "https://ftp.ebi.ac.uk/pub/databases/opentargets/platform/{release}/output/association_by_datatype_indirect/"
OT_QUERY = ("query($id:String!,$i:Int!){disease(efoId:$id){id name associatedTargets(enableIndirect:true, "
            "orderByScore:\"genetic_association\", page:{index:$i,size:200}){count rows{score target{id approvedSymbol} "
            "datatypeScores{id score}}}}}")
OT_TOP_N = 100   # scripts/brain_controls.py, TOP_N
OT_NOTES = {
    "EFO_0803536": "Open Targets 26.09 has no entry for multiple sclerosis as a whole (MONDO_0005301 and EFO_0003885 "
                   "return nothing); this entry is the parent of all its MS subtypes and holds the MS GWAS genes. The "
                   "relapsing-remitting entry (MONDO_0005314, file beside this one) has no genetic evidence.",
}
# Fingerprint of the genes the study read from each file: first 16 characters of the sha256
# of the sorted gene symbols joined by commas (an empty list for MONDO_0005314).
OT_GENES_SHA16 = {
    "OPENTARGETS_26.09_genetic-association-targets_ALZHEIMER_MONDO_0004975.json": "fe9a3be133046c5a",   # 100 genes
    "OPENTARGETS_26.09_genetic-association-targets_DRAVET_MONDO_0100135.json": "43bddbbeb631af68",      # 13 genes
    "OPENTARGETS_26.09_genetic-association-targets_EPILEPSY_MONDO_0005027.json": "ccd2f645c2347301",    # 100 genes
    "OPENTARGETS_26.09_genetic-association-targets_HUNTINGTON_MONDO_0007739.json": "30953731a146e585",  # 5 genes
    "OPENTARGETS_26.09_genetic-association-targets_MS_EFO_0803536.json": "70475de943488041",            # 100 genes
    "OPENTARGETS_26.09_genetic-association-targets_MS_MONDO_0005314.json": "e3b0c44298fc1c14",          # 0 genes
    "OPENTARGETS_26.09_genetic-association-targets_PARKINSON_MONDO_0005180.json": "e489e7927cfbade5",   # 100 genes
    "OPENTARGETS_26.09_genetic-association-targets_RETT_MONDO_0010726.json": "22b2c1d9eeadae53",        # 9 genes
    "OPENTARGETS_26.09_genetic-association-targets_SMA2_MONDO_0009673.json": "66f0648cc4b727f0",        # 3 genes
}


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def ot_post(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(OT_API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        out = json.load(resp)
    if out.get("errors"):
        raise RuntimeError(f"Open Targets API error: {out['errors']}")
    return out["data"]


def ot_release():
    v = ot_post("{meta{dataVersion{year month}}}", {})["meta"]["dataVersion"]
    return f"{v['year']}.{v['month']}"


def ot_study_genes(rows):
    """The genes scripts/brain_controls.py reads from one file (ot_genes there)."""
    ga = [(r["target"]["approvedSymbol"].upper(),
           next((t["score"] for t in r["datatypeScores"] if t["id"] == "genetic_association"), 0.0)) for r in rows]
    return [g for g, _ in sorted([g for g in ga if g[1] > 0], key=lambda g: (-g[1], g[0]))[:OT_TOP_N]]


def ot_fetch(path, disease_id, release):
    d = ot_post(OT_QUERY, {"id": disease_id, "i": 0})["disease"]
    if d is None:
        raise RuntimeError(f"Open Targets has no entry {disease_id} in the release it now serves")
    rec = {"source": f"Open Targets Platform GraphQL API, release {release}, fetched {datetime.date.today().isoformat()}"}
    if disease_id in OT_NOTES:
        rec["note"] = OT_NOTES[disease_id]
    rec.update({"query": OT_QUERY, "variables": {"id": disease_id, "i": 0},
                "disease": {"id": d["id"], "name": d["name"]},
                "count_all_associated": d["associatedTargets"]["count"],
                "rows": d["associatedTargets"]["rows"]})
    with open(path, "w") as f:
        json.dump(rec, f)
    return rec["rows"]


def main():
    ap = argparse.ArgumentParser(description="Download the third-party files listed in datasets/extracts.tsv.",
                                 epilog="Open Targets data: " + OT_LICENSE + ". Every Cure, KEGG and ChEMBL terms: LICENSE-DATA.md.")
    ap.add_argument("labels", nargs="*", help="only these disease labels (for example CLN3, PARKINSON); KEGG files are fetched only when no label is given")
    ap.add_argument("--list", action="store_true", help="show what would be fetched and download nothing")
    ap.add_argument("--any-release", action="store_true",
                    help="fetch Open Targets files even if the API now serves a release other than the one in the file name (results may then differ)")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(os.path.join(ROOT, "datasets", "extracts.tsv")), delimiter="\t"))
    jobs, other = [], []
    for r in rows:
        path = os.path.join(ROOT, r["folder"], r["file"])
        m, k, o = SCORES.match(r["file"]), KEGG.match(r["file"]), OPENTARGETS.match(r["file"])
        if m:
            if not a.labels or m.group(1) in a.labels:
                jobs.append(("scores", path, f"MONDO:{m.group(2)}", r))
        elif k:
            if not a.labels:
                jobs.append(("kegg", path, k.group(1), r))
        elif o:
            if not a.labels or o.group(2) in a.labels:
                jobs.append(("ot", path, o.group(3), r))
        else:
            other.append(r["file"])
    todo = [j for j in jobs if not os.path.exists(j[1])]
    print(f"{len(jobs)} files listed, {len(jobs) - len(todo)} already present, {len(todo)} to fetch")
    if a.list:
        for kind, path, key, _ in todo:
            print(f"  {kind:6} {key:14} -> {os.path.relpath(path, ROOT)}")
        if any(j[0] == "ot" for j in todo):
            print("Open Targets files are fetched from " + OT_API + " (" + OT_LICENSE + ").")
        print("Made by study scripts instead (see datasets/README.md):")
        for f in other:
            print("  " + f)
        return

    scores_mod, served = None, None
    for kind, path, key, r in todo:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if kind == "kegg":
            with urllib.request.urlopen(f"https://rest.kegg.jp/get/{key}", timeout=60) as resp:
                data = resp.read()
            with open(path, "wb") as f:
                f.write(data)
        elif kind == "ot":
            wanted = OPENTARGETS.match(r["file"]).group(1)
            if served is None:
                served = ot_release()
                print(f"Open Targets Platform: the API serves release {served}; data license {OT_LICENSE}")
            if served != wanted and not a.any_release:
                print(f"SKIPPED {r['file']}: the studies used release {wanted}, the API now serves {served}. "
                      f"Release {wanted} stays available in bulk at {OT_ARCHIVE.format(release=wanted)} "
                      f"(Parquet files, not this extract's layout); or rerun with --any-release and expect different numbers.")
                continue
            got = ot_study_genes(ot_fetch(path, key, served))
            want = OT_GENES_SHA16.get(r["file"])
            fp = hashlib.sha256(",".join(sorted(got)).encode()).hexdigest()[:16]
            verdict = "no recorded gene list for" if want is None else ("same genes as" if fp == want else "DIFFERENT genes from")
            print(f"{verdict} the file the studies used ({len(got)} genes): {os.path.relpath(path, ROOT)}")
            continue
        else:
            if scores_mod is None:
                import everycure_scores as scores_mod
                print("Every Cure matrix-scores:", scores_mod.info())
                names = scores_mod.drug_list()          # fetch the drug names once
                scores_mod.drug_list = lambda: names
            sys.argv = ["everycure_scores.py", path, key]
            scores_mod.main()
        same = sha16(path) == r["sha256_16"]
        print(f"{'same as' if same else 'DIFFERS from'} the file the studies used: {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    main()
