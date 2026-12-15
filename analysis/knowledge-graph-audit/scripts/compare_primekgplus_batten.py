"""Compare PrimeKG-Plus's Batten literature curation with the CLN3 edge set and the dated NCL facts
(benchmark track 3), by PMID. Descriptive only: it says which of their rows cite papers our sets do not, so
those rows can be read as candidate edges, each to be checked against its paper (quote check as in
build_edges.py) before any use.

  python3 scripts/compare_primekgplus_batten.py      (from knowledge-graph-audit/)

Input: curated/Batten_final.csv from the PrimeKG-Plus Zenodo bundle (doi:10.5281/zenodo.21346181, CC0),
extracted under lysosomal-benchmark/v0/data/primekg-plus/ (see its README.md).
Output: out/primekgplus_batten_overlap.csv (one row per curation row), with a sidecar.
"""
import csv, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from provenance import write_sidecar  # noqa: E402

BATTEN = os.path.join(ROOT, "workstreams/open-science/lysosomal-benchmark/v0/data/primekg-plus/extracted/PrimeKG-Plus_release/dataset/PrimeKG-Plus-RD/curated/Batten_final.csv")
EDGES = os.path.join(HERE, "out", "cln3_edges.csv")
FACTS = os.path.join(ROOT, "workstreams/open-science/lysosomal-benchmark/v0/data/track3/facts.csv")
OUTF = os.path.join(HERE, "out", "primekgplus_batten_overlap.csv")


def main():
    ours = {e["source"].split(":", 1)[1] for e in csv.DictReader(open(EDGES)) if e["source"].startswith("PMID:")}
    t3 = {f["source_pmid"] for f in csv.DictReader(open(FACTS)) if f["source_pmid"]}
    rows = []
    for b in csv.DictReader(open(BATTEN)):
        names = (b["entity1"] + " " + b["entity2"])
        rows.append({"primekgplus_row": b[""], "entity1": b["entity1"], "entity_type1": b["entity_type1"],
                     "relation": b["Relation"], "entity2": b["entity2"], "entity_type2": b["entity_type2"],
                     "pmid": b["PMID"], "pubmed_link": f"https://pubmed.ncbi.nlm.nih.gov/{b['PMID']}/" if b["PMID"] else "",
                     "names_cln3_or_juvenile": "CLN3" in names or "juvenile" in names.lower(),
                     "pmid_in_cln3_edge_set": b["PMID"] in ours, "pmid_in_track3": b["PMID"] in t3,
                     "evidence_label": "PrimeKG-Plus curation row (NotebookLM extraction with student and PhD review, per its preprint); not checked by this project"})
    with open(OUTF, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    write_sidecar(OUTF, [{"path": BATTEN, "release": "PrimeKG-Plus Zenodo 21346181 (2026-07-13), bundle md5 4663a89a47b2a17bad425e48f741e5bf"}, EDGES, FACTS],
                  os.path.abspath(__file__), "python3 scripts/compare_primekgplus_batten.py",
                  agent="deterministic script (written by the lead session, Claude Opus 5.5)")
    pm = {r["pmid"] for r in rows if r["pmid"]}
    print(len(rows), "rows;", len(pm), "PMIDs;", len(pm & ours), "in the CLN3 edge set;", len(pm & t3), "in track 3;",
          sum(1 for r in rows if r["names_cln3_or_juvenile"]), "rows name CLN3 or juvenile NCL;",
          len({r["pmid"] for r in rows if r["names_cln3_or_juvenile"] and r["pmid"] not in ours}), "of their PMIDs not in the edge set")


if __name__ == "__main__":
    main()
