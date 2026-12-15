"""Follow-up analysis B4: how many approved lysosomal-disease drugs match no gene on the lysosomal-mechanisms
check's 84-gene shared lysosomal list, so that a drug-to-gene join cannot see them?

  python3 -I scripts/untargeted_lsd_drugs.py [--fetch]          (from follow-up-analyses/)

Approved here means ChEMBL max_phase_for_ind = 4 for an indication whose MeSH heading names a lysosomal storage
disease (search terms below; ChEMBL 37 REST API, fetched into data/chembl/ with --fetch). Drug targets come from
the lysosomal-mechanisms check's data/drug_gene_actions.csv (the table that check joined), matched by drug name;
drugs missing from that table are listed as "not in the check's drug table". Salt forms are merged into one row
per drug. No Every Cure rank or score is read. Writes out/untargeted_lsd_drugs.csv.
"""
import csv, hashlib, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
CHECK3 = HERE.parent / "lysosomal-mechanisms-check" / "data"
CHEMBL = HERE / "data" / "chembl"
API = "https://www.ebi.ac.uk/chembl/api/data/"
SALTS = r"\s+(hydrochloride|citrate|tartrate|bitartrate|sodium|acetate|mesylate|sulfate|phosphate)$"
TERMS = ["Gaucher", "Fabry", "Glycogen Storage Disease Type II", "Niemann-Pick", "Mucopolysaccharidos",
         "Neuronal Ceroid", "Lipofuscinoses", "Cystinosis", "Mannosidosis", "Wolman", "Cholesterol Ester Storage",
         "Leukodystrophy, Metachromatic", "Leukodystrophy, Globoid", "Tay-Sachs", "Sandhoff", "Fucosidosis",
         "Sialic Acid Storage", "Mucolipidos", "Lysosomal", "Sphingolipidoses", "Gangliosidos"]


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "research-script"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def fetch():
    CHEMBL.mkdir(parents=True, exist_ok=True)
    for t in TERMS:
        d = get(API + "drug_indication.json?max_phase_for_ind=4&limit=500&mesh_heading__icontains=" + urllib.parse.quote(t))
        (CHEMBL / f"indications_{t.replace(' ', '_').replace(',', '')}.json").write_text(json.dumps(d, indent=1))
        time.sleep(0.5)
    ids = sorted({i["molecule_chembl_id"] for f in CHEMBL.glob("indications_*.json")
                  for i in json.loads(f.read_text())["drug_indications"]})
    mols = get(API + "molecule.json?limit=500&molecule_chembl_id__in=" + ",".join(ids))
    (CHEMBL / "molecules.json").write_text(json.dumps(mols, indent=1))
    mech = get(API + "mechanism.json?limit=1000&molecule_chembl_id__in=" + ",".join(ids))
    (CHEMBL / "mechanisms.json").write_text(json.dumps(mech, indent=1))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    if "--fetch" in sys.argv:
        fetch()
    inds = {}
    for f in sorted(CHEMBL.glob("indications_*.json")):
        for i in json.loads(f.read_text())["drug_indications"]:
            inds.setdefault(i["molecule_chembl_id"], set()).add(i["mesh_heading"])
    mols = {m["molecule_chembl_id"]: m for m in json.loads((CHEMBL / "molecules.json").read_text())["molecules"]}
    mech = {}
    for m in json.loads((CHEMBL / "mechanisms.json").read_text())["mechanisms"]:
        mech.setdefault(m["molecule_chembl_id"], []).append(f"{m.get('action_type')}: {m.get('mechanism_of_action')}")
    listgenes = {r["gene_symbol"] for r in csv.DictReader(open(CHECK3 / "pathway_gene_sets.csv"))}
    actions = {}
    for r in csv.DictReader(open(CHECK3 / "drug_gene_actions.csv")):
        actions.setdefault(r["name"].lower(), set()).add(r["gene"])
    rows = []
    for cid, heads in sorted(inds.items(), key=lambda kv: (mols.get(kv[0], {}).get("pref_name") or kv[0])):
        m = mols.get(cid, {})
        name = (m.get("pref_name") or cid).lower()
        syn = {name} | {s["molecule_synonym"].lower() for s in m.get("molecule_synonyms") or []}
        syn |= {re.sub(SALTS, "", x).strip() for x in syn}   # migalastat hydrochloride -> migalastat
        genes = set().union(*[actions[s] for s in syn if s in actions]) if any(s in actions for s in syn) else None
        on_list = sorted(genes & listgenes) if genes else []
        status = ("not in the check's drug table" if genes is None else
                  "has gene targets, one on the list" if on_list else "has gene targets, none on the list")
        rows.append({"chembl_id": cid, "drug": m.get("pref_name") or cid, "molecule_type": m.get("molecule_type") or "",
                     "lysosomal_indications": "; ".join(sorted(heads)), "chembl_mechanisms": " | ".join(mech.get(cid, [])),
                     "shared_list_genes": "; ".join(sorted(genes or [])), "genes_on_84_list": "; ".join(on_list),
                     "status": status, "source": f"https://www.ebi.ac.uk/chembl/compound_report_card/{cid}/",
                     "evidence": "ChEMBL drug_indication max_phase_for_ind=4; lysosomal-mechanisms check drug_gene_actions.csv"})
    merged = {}
    for r in rows:   # one row per drug: salt forms join their parent (cysteamine bitartrate and hydrochloride)
        k = re.sub(SALTS, "", r["drug"].lower()).strip()
        if k in merged:
            m0 = merged[k]
            m0["chembl_id"] += "; " + r["chembl_id"]
            for f in ("lysosomal_indications", "chembl_mechanisms", "shared_list_genes", "genes_on_84_list"):
                vals = [v for v in (m0[f].split("; ") + r[f].split("; ")) if v]
                m0[f] = "; ".join(dict.fromkeys(vals))
            if r["status"] != "not in the check's drug table":
                m0["status"] = r["status"]
        else:
            merged[k] = dict(r, drug=k.upper() if k != r["drug"].lower() else r["drug"])
    rows = list(merged.values())
    out = HERE / "out" / "untargeted_lsd_drugs.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(json.dumps({"drugs": len(rows), **counts}, indent=1))
    inputs = [CHECK3 / "pathway_gene_sets.csv", CHECK3 / "drug_gene_actions.csv"] + sorted(CHEMBL.glob("*.json"))
    side = {"file": out.name, "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "script": {"path": "scripts/untargeted_lsd_drugs.py", "sha256": sha(Path(__file__))},
            "command": "python3 -I scripts/untargeted_lsd_drugs.py " + " ".join(sys.argv[1:]),
            "inputs": [{"path": str(p.relative_to(HERE.parent)), "sha256": sha(p)} for p in inputs],
            "source_versions": {"chembl": "ChEMBL REST API (release served on the fetch date)",
                                "check3": "84-gene shared lysosomal list"},
            "parameters": {"terms": TERMS, "max_phase_for_ind": 4},
            "agent": "lead session, Claude Opus 5.5", "counts": counts}
    (out.parent / (out.name + ".provenance.json")).write_text(json.dumps(side, indent=1))


if __name__ == "__main__":
    main()
