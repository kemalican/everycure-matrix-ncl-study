#!/usr/bin/env python3
"""Pull the direct knowledge-graph links of the 17 other lysosomal diseases (and the parent entry
"Gaucher disease") for the graph-link audit (kg_audit.py). Uses pull() from the other-NCLs check's
scripts/kg_links.py; each raw pull is saved once under datasets/everycure/
(an existing file is reused, never rewritten). Usage: python3 kg_pull_lsd.py [--reverse]   (--reverse works from the end of the list, so two copies can run at once)
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "other-ncls-check", "scripts"))
import kg_links  # noqa: E402

LSD = ["GAUCHER1", "GAUCHER3", "FABRY", "POMPE", "NPC1", "NPB", "ASMD", "MPS1", "MPS2", "CYSTINOSIS", "KRABBE",
       "MLD", "TAYSACHS", "ML4", "AMANNOSIDOSIS", "LALD", "WOLMAN"]
todo = []
for lab in LSD:
    f = glob.glob(os.path.join(kg_links.RAW, f"EVERYCURE_2026-11-09_matrix-scores_{lab}_MONDO-*.csv"))[0]
    todo.append((lab, "MONDO:" + re.search(r"MONDO-(\d+)", f).group(1)))
todo.append(("GAUCHER-parent", "MONDO:0018150"))
if "--reverse" in sys.argv:
    todo.reverse()
for lab, mondo in todo:
    raw = os.path.join(kg_links.RAW, f"EVERYCURE_2026-11-09_kg-edges_{lab}_{mondo.replace(':', '-')}.json")
    if os.path.exists(raw):
        print(lab, "on file", flush=True)
        continue
    data = kg_links.pull(mondo)
    if os.path.exists(raw):          # another run finished it first; the file is never rewritten
        print(lab, "finished by the other copy", flush=True)
        continue
    json.dump(data, open(raw, "x"))
    print(lab, mondo, len(data["edges"]), "edges", flush=True)
