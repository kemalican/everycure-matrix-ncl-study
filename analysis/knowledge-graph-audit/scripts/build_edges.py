#!/usr/bin/env python3
"""Knowledge-graph audit: build the curated CLN3 edge set (the CLN3 link set) from data/cln3_edges_curated.jsonl.

For every edge it:
  1. checks that each node ID is a node of Every Cure's graph (kg-nodes, release of 2026-11-09) or, if not, says so;
  2. looks up the source in PubMed (year, title, journal, DOI, PMCID) and writes a link that opens;
  3. finds the source's text on disk (a full text placed in full-texts/, an abstract in data/abstracts/,
     or a registry record in data/registry/) and checks that the quote, and any supporting quote, occur in it
     verbatim (scripts/verify_quotes.py). When a paper has more than one full text on disk (a
     preprint and the published paper, a dissertation and the journal article), an edge names the file to quote
     from in its optional field `quote_file` (and `supporting_file` for the supporting quote), a path relative to
     the project root, and `read_version` says in words which version that is. Without `quote_file` the build
     takes the first file in the order xml, html, md, pdf and then by name, and lists every such paper that has
     other copies under `multiple_copies` in out/build_log.json;
  4. checks whether Every Cure's graph already holds the edge (held_check): "exact" when the graph links the same two
     nodes with a predicate of the same family, "pair_only" when it links them (or the CLN3 node to a node whose
     name matches an alias in ALIASES) with another predicate, "no" otherwise.
Writes out/cln3_edges.csv, out/cln3_edges.jsonl (KGX-like edges, the layout of everycure/kg-edges plus curation
fields), out/cln3_nodes.jsonl (KGX-like nodes), out/id_check.json and out/build_log.json. Fails if a quote is not
found. Network: NCBI E-utilities and the Hugging Face datasets-server API, both cached in data/cache/.
"""
import collections
import csv
import glob
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, ".."))
ROOT = os.path.abspath(os.path.join(WS, "..", "..", "..", ".."))
DATA, OUT, CACHE = os.path.join(WS, "data"), os.path.join(WS, "out"), os.path.join(WS, "data", "cache")
RAW_EC = os.path.join(ROOT, "datasets", "everycure")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WS, "..", "other-ncls-check", "scripts"))
from verify_quotes import find_quote, read_text  # noqa: E402

CLN3_GENE, CLN3_DISEASE = "NCBIGene:1201", "MONDO:0008767"
FAMILIES = {
    "process": {"actively_involved_in", "enables", "has_participant", "participates_in", "capable_of", "related_to",
                "interacts_with", "catalyzes", "involved_in"},
    "location": {"located_in", "has_part", "part_of", "active_in"},
    "interaction": {"interacts_with", "physically_interacts_with", "directly_physically_interacts_with",
                    "genetically_interacts_with"},
    "effect": {"affects", "regulates", "disrupts"},
    "phenotype": {"has_phenotype", "manifestation_of"},
    "tested": {"treats_or_applied_or_studied_to_treat", "studied_to_treat", "in_clinical_trials_for",
               "in_preclinical_trials_for", "beneficial_in_models_for", "applied_to_treat", "treats"},
    "association": {"associated_with", "correlated_with", "biomarker_for", "positively_correlated_with",
                    "negatively_correlated_with", "coexists_with"},
}
FAMILY_OF_TYPE = {"gene_process": "process", "gene_location": "location", "gene_gene": None, "gene_chemical": "effect",
                  "chemical_gene": "effect", "disease_phenotype": "phenotype", "drug_tested": "tested",
                  "disease_chemical": "association"}
# Extra names under which Every Cure's graph may hold a node.
ALIASES = {"NCBIGene:7879": ["rab-7a", "rab7a"], "NCBIGene:3482": ["igf2r", "mannose-6-phosphate receptor", "mannose 6-phosphate receptor"],
           "NCBIGene:25": ["abl1", "c-abl"], "NCBIGene:1514": ["ctsl", "cathepsin l"], "NCBIGene:10413": ["yap1"],
           "NCBIGene:7942": ["tfeb"], "NCBIGene:1203": ["cln5"], "NCBIGene:23659": ["pla2g15"], "NCBIGene:196463": ["plbd2"],
           "CHEBI:55491": ["glycerophosphodiester", "glycerophospho"], "CHEBI:5457": ["glycerophosphoglycerol"],
           "CHEBI:36315": ["glycerophosphoinositol"], "CHEBI:60815": ["bis(monoacylglycero)phosphate", "lysobisphosphatidic"],
           "CHEBI:18313": ["globotriaosylceramide", "gb3"], "CHEBI:16113": ["cholesterol"], "CHEBI:71981": ["glucosylsphingosine"],
           "GO:0005254": ["chloride channel"], "GO:1902476": ["chloride transmembrane transport", "chloride transport"],
           "GO:0030644": ["chloride ion homeostasis"], "GO:0001407": ["glycerophosphodiester"],
           "GO:0042147": ["endosome to golgi"], "GO:0006622": ["protein targeting to lysosome"],
           "GO:2001312": ["lysobisphosphatidic acid biosynthetic"]}


def norm_id(x):
    m = re.match(r"^(GO|HP|HPO):(\d+)$", x or "")
    if m:
        pre = "HP" if m.group(1) in ("HP", "HPO") else "GO"
        return f"{pre}:{int(m.group(2)):07d}"
    return x


_SHA = {}


def sha256(path):
    """sha256 of the file a quote was checked in (recorded on the edge, so the check can be repeated on the same bytes)."""
    if path not in _SHA:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        _SHA[path] = h.hexdigest()
    return _SHA[path]


def http_json(url, tries=6):
    err = None
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kg-supplement/0.1"}), timeout=240))
        except Exception as e:  # rate limits and 503s
            err = e
            time.sleep(5 * (i + 1))
    raise err


def cached(name, fn):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name)
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    json.dump(v, open(p, "w"), indent=1)
    return v


def pubmed_meta(pmids):
    def fetch():
        out = {}
        for i in range(0, len(pmids), 100):
            d = http_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(pmids[i:i + 100]))
            for p in pmids[i:i + 100]:
                r = d["result"].get(p, {})
                ids = {a["idtype"]: a["value"] for a in r.get("articleids", [])}
                out[p] = {"year": (r.get("pubdate") or "")[:4], "title": r.get("title", ""), "journal": r.get("source", ""),
                          "first_author": (r.get("authors") or [{}])[0].get("name", ""), "doi": ids.get("doi", ""),
                          "pmcid": ids.get("pmc", "")}
            time.sleep(0.4)
        return out
    return cached("pubmed_meta.json", fetch)


def everycure_nodes(ids):
    def fetch():
        out = {}
        for i in range(0, len(ids), 40):
            w = " OR ".join(f"\"id\"='{x}'" for x in ids[i:i + 40])
            d = http_json("https://datasets-server.huggingface.co/filter?" + urllib.parse.urlencode(
                dict(dataset="everycure/kg-nodes", config="default", split="train", where=w, length=100)))
            for r in d["rows"]:
                out[r["row"]["id"]] = {"name": r["row"]["name"], "category": r["row"]["category"]}
        return out
    return cached("everycure_nodes.json", fetch)


def one_hop(node_id):
    """One-hop edges of the CLN3 gene or CLN3 disease in Every Cure's graph: the project's raw extracts."""
    if node_id == CLN3_GENE:
        return json.load(open(os.path.join(RAW_EC, "EVERYCURE_2026-11-09_kg-edges_CLN3-gene_NCBIGene-1201.json")))
    if node_id == CLN3_DISEASE:
        return json.load(open(os.path.join(RAW_EC, "EVERYCURE_2026-11-09_kg-edges_CLN3_MONDO-0008767.json")))
    raise ValueError(node_id)


def pair_edges(a, b):
    """Every edge of Every Cure's graph between two nodes, in either direction, through the datasets-server filter
    API (one query; cached in data/cache/). Used for the context edges that touch neither
    CLN3 node, because a full one-hop pull of PLA2G15 or CLN5 takes too long."""
    def fetch():
        w = (f"(\"subject\"='{a}' AND \"object\"='{b}') OR (\"subject\"='{b}' AND \"object\"='{a}')")
        d = http_json("https://datasets-server.huggingface.co/filter?" + urllib.parse.urlencode(
            dict(dataset="everycure/kg-edges", config="default", split="train", where=w, offset=0, length=100)))
        return {"edges": [r["row"] for r in d["rows"]], "nodes": {}, "num_rows_total": d.get("num_rows_total")}
    return cached(f"kg_pair_{a.replace(':', '-')}__{b.replace(':', '-')}.json", fetch)


MULTIPLE = {}  # PMID -> {"used": path, "others": [paths]} for default picks among several full texts


def locate(source, qsrc, explicit=""):
    """The file to check a quote in. `explicit` is the edge's quote_file or supporting_file (relative to the project
    root); it wins over the default pick, which is the first of several full texts and is recorded in MULTIPLE."""
    if explicit:
        p = os.path.join(ROOT, explicit)
        return p if os.path.exists(p) else ""
    if qsrc == "registry":
        return os.path.join(DATA, "registry", source.split(":")[-1] + ".json")
    pmid = source.split(":")[-1]
    if qsrc == "abstract":
        return os.path.join(DATA, "abstracts", pmid + ".txt")
    cands = []
    for d in (os.path.join(ROOT, "full-texts"),):
        for f in glob.glob(os.path.join(d, f"PMID_{pmid}_*")):
            b = os.path.basename(f).lower()
            if "supplement" in b:
                continue
            ext = b.rsplit(".", 1)[-1]
            full = "fulltext" in b or "__" in b or (ext in ("xml", "pdf", "html") and os.path.getsize(f) > 20000)
            if full:
                cands.append(({"xml": 0, "html": 1, "md": 2, "pdf": 3}.get(ext, 4), f))
    if len(cands) > 1:
        ordered = [f for _, f in sorted(cands)]
        MULTIPLE[pmid] = {"used": os.path.relpath(ordered[0], ROOT), "others": [os.path.relpath(f, ROOT) for f in ordered[1:]]}
    return sorted(cands)[0][1] if cands else ""


def held_check(edge, hop_cache, ec_nodes):
    s, o, p = edge["subject"], edge["object"], edge["predicate"].replace("biolink:", "")
    anchor = CLN3_GENE if CLN3_GENE in (s, o) else CLN3_DISEASE if CLN3_DISEASE in (s, o) else None
    if anchor is None:  # context edge: query the pair directly (no name matching)
        anchor, other = s, o
        g = pair_edges(s, o)
    else:
        other = o if s == anchor else s
        if anchor not in hop_cache:
            hop_cache[anchor] = one_hop(anchor)
        g = hop_cache[anchor]
    nodes = g.get("nodes", {})
    fam = FAMILY_OF_TYPE.get(edge["edge_type"])
    if edge["edge_type"] == "gene_gene":
        fam = "interaction" if "interacts" in p else "effect"
    exact, pair, names = [], [], []
    targets = [a.lower() for a in ALIASES.get(other, [])]
    for e in g["edges"]:
        a, b = norm_id(e["subject"]), norm_id(e["object"])
        if anchor not in (a, b):
            continue
        nb = b if a == anchor else a
        pr = e["predicate"].replace("biolink:", "")
        src = (e.get("primary_knowledge_source") or "").replace("infores:", "")
        if nb == other:
            (exact if fam and pr in FAMILIES[fam] else pair).append(f"{pr} [{src}]")
        elif targets:
            nm = (nodes.get(e["subject"] if a != anchor else e["object"], {}) or {}).get("name") or ""
            nml = nm.lower()
            if any(re.search(r"(^|[^a-z0-9])" + re.escape(t) + r"($|[^a-z0-9])", nml) for t in targets):
                names.append(f"name_match: {nb} '{nm}' {pr} [{src}]")
    if exact:
        return "exact", "; ".join(sorted(set(exact)))
    if pair:
        return "pair_only", "; ".join(sorted(set(pair)))
    if names:
        return "pair_only", "; ".join(sorted(set(names)))
    return "no", ""


def main():
    edges = [json.loads(l) for l in open(os.path.join(DATA, "cln3_edges_curated.jsonl"))]
    mynodes = {r["id"]: r for r in csv.DictReader(open(os.path.join(DATA, "nodes.csv")))}
    ids = sorted({x for e in edges for x in (e["subject"], e["object"], e.get("combination_with")) if x})
    missing_node_rows = [x for x in ids if x not in mynodes]
    if missing_node_rows:
        sys.exit(f"nodes.csv lacks: {missing_node_rows}")
    ec_nodes = everycure_nodes(ids)
    pmids = sorted({x.split(":")[1] for e in edges for x in (e["source"], e.get("supporting_source")) if x and x.startswith("PMID:")})
    meta = pubmed_meta(pmids)
    text_cache, hop_cache, fails, log = {}, {}, [], collections.Counter()
    rows, kgx = [], []
    for e in edges:
        qfile = locate(e["source"], e["quote_source"], e.get("quote_file", ""))
        if not qfile or not os.path.exists(qfile):
            fails.append((e["edge_id"], "no text file for " + e["source"]))
            continue
        if qfile not in text_cache:
            text_cache[qfile] = read_text(qfile)
        ok = find_quote(e["quote"], text_cache[qfile])
        sup_ok = ""
        if e.get("supporting_source"):
            sfile = locate(e["supporting_source"], "fulltext", e.get("supporting_file", ""))
            if sfile not in text_cache:
                text_cache[sfile] = read_text(sfile) if sfile else ""
            sup_ok = "yes" if find_quote(e["supporting_quote"], text_cache[sfile]) else "NOT FOUND"
            if sup_ok != "yes":
                fails.append((e["edge_id"], "supporting quote not found in " + str(sfile)))
        if not ok:
            fails.append((e["edge_id"], "quote not found in " + os.path.relpath(qfile, ROOT)))
        held, match = held_check(e, hop_cache, ec_nodes)
        src = e["source"]
        if src.startswith("PMID:"):
            m = meta.get(src[5:], {})
            link = f"https://pmc.ncbi.nlm.nih.gov/articles/{m['pmcid']}/" if m.get("pmcid") else f"https://pubmed.ncbi.nlm.nih.gov/{src[5:]}/"
            year, cite = m.get("year", ""), f"{m.get('first_author', '')} {m.get('year', '')}, {m.get('journal', '')}".strip()
        else:
            link, year, cite = f"https://clinicaltrials.gov/study/{src.split(':')[-1]}", "2022", "ClinicalTrials.gov registry record"
        if e.get("read_version"):  # which version the quote was read in, when it is not the published paper (per edge)
            cite += f" (read: {e['read_version']})"
        sn, on = mynodes[e["subject"]], mynodes[e["object"]]
        r = {"edge_id": e["edge_id"], "edge_type": e["edge_type"], "scope": e["scope"],
             "subject": e["subject"], "subject_name": sn["name"], "subject_category": sn["category"],
             "predicate": e["predicate"],
             "object": e["object"], "object_name": on["name"], "object_category": on["category"],
             "subject_aspect_qualifier": e["qualifiers"].get("subject_aspect_qualifier", ""),
             "object_aspect_qualifier": e["qualifiers"].get("object_aspect_qualifier", ""),
             "object_direction_qualifier": e["qualifiers"].get("object_direction_qualifier", ""),
             "finding_direction": e["finding_direction"], "tested_effect_direction": e["tested_effect_direction"],
             "max_research_phase": ("pre_clinical_research_phase" if e["edge_type"] == "drug_tested" and e["model_type"] != "patient"
                                    else "clinical_trial_phase_2" if e["source"] == "NCT:NCT05174039"
                                    else "not_provided" if e["edge_type"] == "drug_tested" else ""),
             "not_a_treats_claim": "true" if e["edge_type"] == "drug_tested" else "",
             "combination_with": e.get("combination_with", ""),
             "source": src, "source_link": link, "source_citation": cite, "year": year,
             "quote": e["quote"], "quote_location": e["quote_location"], "quote_source": e["quote_source"],
             "quote_file": os.path.relpath(qfile, ROOT), "quote_file_sha256": sha256(qfile),
             "quote_verified": "yes" if ok else "NOT FOUND",
             "fulltext_checked": "yes" if e["quote_source"] == "fulltext" else ("registry record" if e["quote_source"] == "registry" else "no"),
             "evidence_label": e["evidence_label"], "model_type": e["model_type"], "model_detail": e["model_detail"],
             "supporting_source": e.get("supporting_source", ""), "supporting_quote": e.get("supporting_quote", ""),
             "supporting_file": os.path.relpath(sfile, ROOT) if e.get("supporting_source") and sfile else "",
             "supporting_quote_verified": sup_ok,
             "everycure_held": held, "everycure_match": match,
             "subject_in_everycure_graph": "yes" if e["subject"] in ec_nodes else "no",
             "object_in_everycure_graph": "yes" if e["object"] in ec_nodes else "no",
             "knowledge_level": "knowledge_assertion", "agent_type": "automated_agent",
             "primary_knowledge_source": "infores:cln3-curated-supplement", "notes": e.get("notes", "")}
        rows.append(r)
        log["type:" + r["edge_type"]] += 1
        log["held:" + held] += 1
        log[f"held:{r['edge_type']}:{held}"] += 1
        log["evidence:" + r["evidence_label"]] += 1
        k = {"subject": r["subject"], "predicate": r["predicate"], "object": r["object"],
             "primary_knowledge_source": r["primary_knowledge_source"], "knowledge_level": r["knowledge_level"],
             "agent_type": r["agent_type"], "publications": [src.replace("NCT:", "clinicaltrials:")] +
             ([r["supporting_source"]] if r["supporting_source"] else []),
             "object_aspect_qualifier": r["object_aspect_qualifier"] or None,
             "object_direction_qualifier": r["object_direction_qualifier"] or None,
             "id": r["edge_id"], "edge_type": r["edge_type"], "evidence_label": r["evidence_label"],
             "model_type": r["model_type"], "finding_direction": r["finding_direction"] or None,
             "tested_effect_direction": r["tested_effect_direction"] or None,
             "max_research_phase": r["max_research_phase"] or None,
             "not_a_treats_claim": True if r["not_a_treats_claim"] else None,
             "combination_with": r["combination_with"] or None,
             "supporting_text": r["quote"], "quote_location": r["quote_location"], "fulltext_checked": r["fulltext_checked"],
             "everycure_held": held}
        kgx.append({a: b for a, b in k.items() if b is not None})
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "cln3_edges.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(OUT, "cln3_edges.jsonl"), "w") as fh:
        for k in kgx:
            fh.write(json.dumps(k, ensure_ascii=False) + "\n")
    used = sorted({x for r in rows for x in (r["subject"], r["object"], r["combination_with"]) if x})
    with open(os.path.join(OUT, "cln3_nodes.jsonl"), "w") as fh:
        for x in used:
            n = mynodes[x]
            fh.write(json.dumps({"id": x, "name": n["name"], "category": n["category"],
                                 "equivalent_identifiers": [y for y in [x, ("CHEMBL.COMPOUND:" + n["xref"]) if n["xref"].startswith("CHEMBL") else n["xref"]] if y],
                                 "in_everycure_graph": x in ec_nodes,
                                 "everycure_name": ec_nodes.get(x, {}).get("name")}, ensure_ascii=False) + "\n")
    json.dump({x: {"in_everycure_graph": x in ec_nodes, "everycure_name": ec_nodes.get(x, {}).get("name"),
                   "everycure_category": ec_nodes.get(x, {}).get("category"), "our_name": mynodes[x]["name"]} for x in used},
              open(os.path.join(OUT, "id_check.json"), "w"), indent=1)
    log["edges"] = len(rows)
    log["quote_failures"] = len(fails)
    json.dump({"counts": dict(sorted(log.items())), "failures": fails, "multiple_copies": dict(sorted(MULTIPLE.items())),
               "text_files": {k: os.path.relpath(k, ROOT) for k in text_cache if k}}, open(os.path.join(OUT, "build_log.json"), "w"), indent=1)
    # provenance sidecars
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    from provenance import write_sidecar
    ins = [os.path.join(DATA, "cln3_edges_curated.jsonl"), os.path.join(DATA, "nodes.csv"),
           (os.path.join(RAW_EC, "EVERYCURE_2026-11-09_kg-edges_CLN3-gene_NCBIGene-1201.json"), "Every Cure KG 2026-11-09"),
           (os.path.join(RAW_EC, "EVERYCURE_2026-11-09_kg-edges_CLN3_MONDO-0008767.json"), "Every Cure KG 2026-11-09"),
           {"path": CACHE, "role": "cached look-ups (Every Cure node list, pair queries, ontology checks)"}]
    ins += [{"path": k, "role": "quote file"} for k in sorted(text_cache) if k and os.path.exists(k)]
    for f in ("cln3_edges.csv", "cln3_edges.jsonl", "cln3_nodes.jsonl", "id_check.json", "build_log.json"):
        write_sidecar(os.path.join(OUT, f), ins, os.path.abspath(__file__), "python3 scripts/build_edges.py",
                      agent="deterministic script")
    print(json.dumps(dict(sorted(log.items())), indent=0))
    for f in fails:
        print("FAIL", f)
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
