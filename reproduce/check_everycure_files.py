#!/usr/bin/env python3
"""
check_everycure_files.py

Recomputes, from Every Cure's own published files and nothing else, six findings
about the neuronal ceroid lipofuscinoses (NCLs, the Batten diseases) in Every
Cure's MATRIX scores, knowledge graph, drug list and indications list.

    pip install duckdb
    python check_everycure_files.py                  # download (6.5 GB), check, report
    python check_everycure_files.py --skip-download  # reuse files already in the cache
    python check_everycure_files.py --only 3         # one part (1 to 6)

It prints a plain-text report, writes results.json beside this script, and
compares every value with expected.json (the values our study report states).
Each line of the comparison says MATCH, DIFFERS or NEW (a value the study report
does not state). The exit code is 1 if any value differs, otherwise 0.

Inputs: six Hugging Face datasets of the organization "everycure", each pinned
to one revision (see DATASETS). The only input that is not an Every Cure file is
LYSOSOMAL_TERMS, a list of disease IDs used to pick which rows one table of
finding 2 prints.

Words used below, as the files define them:
  training example  a row of the scores file with is_known_positive or
                    is_known_negative set ("a confirmed drug-disease treatment
                    association in the training data", "a confirmed
                    non-treatment association in the training data").
  ranked row        a row of the scores file with a rank_drug ("Rank of this
                    pair among all drugs for the same disease (1 = top drug for
                    this disease)").
  on-label flag     ec_indications_list_on_label ("the pair appears as an
                    on-label indication in the Every Cure indications list").
The quoted definitions are from the matrix-scores dataset card at the pinned
revision.
"""

import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import sys
import time
import urllib.error
import urllib.request

try:
    import duckdb
except ImportError:
    sys.exit("This script needs the duckdb package:  pip install duckdb")


# ----------------------------------------------------------------------------
# What is read
# ----------------------------------------------------------------------------

HF = "https://huggingface.co"
ORG = "everycure"
USER_AGENT = "check_everycure_files/1.0 (python-urllib)"

# Dataset name -> (pinned revision, folder that holds its parquet files).
# matrix-scores, kg-nodes and kg-edges are the release of 9 Nov 2026
# ("Every Cure KG v0.15.0 + ARPA 5.5 proteomics edges").
DATASETS = {
    "indications-list": ("ac939696773dfcf2d3dd9801981bff2ca3fc8fcd", "data"),
    "drug-list": ("dc75f85084baf6f014bb8242cacf14e2b301715d", "data"),
    "disease-list": ("c302a048c4018c94c855635a14849ca4a848e95f", "data"),
    "matrix-scores": ("4a53314d0d354844464abd98409a406c42930691", "data/scores"),
    "kg-nodes": ("cc167d1c1e67aad2d78518c462cd1a72cad242e2", "data/nodes"),
    "kg-edges": ("77c5d5e331a19cceee24ceda6c4edc467718dae5", "data/edges"),
}

# The 13 NCLs with a known gene (there is no CLN9), by their MONDO disease ID.
NCL = {
    "CLN1": "MONDO:0009744", "CLN2": "MONDO:0008769", "CLN3": "MONDO:0008767",
    "CLN4": "MONDO:0008083", "CLN5": "MONDO:0009745", "CLN6": "MONDO:0011144",
    "CLN7": "MONDO:0012588", "CLN8": "MONDO:0010830", "CLN10": "MONDO:0012414",
    "CLN11": "MONDO:0013866", "CLN12": "MONDO:0017809", "CLN13": "MONDO:0014147",
    "CLN14": "MONDO:0012721",
}
# Other disease terms the findings use.
OTHER = {
    "NCL_group": "MONDO:0016295",            # the parent term "neuronal ceroid lipofuscinosis"
    "NCL8_northern_epilepsy": "MONDO:0012391",  # a subtype of CLN8
    "type_2_diabetes": "MONDO:0005148",
    "epilepsy": "MONDO:0005027",             # the generic term
    "Gaucher_type_1": "MONDO:0009265",
    "Fabry": "MONDO:0010526",
    "Dravet": "MONDO:0100135",
    "Niemann_Pick_C1": "MONDO:0009757",
    "Niemann_Pick_C": "MONDO:0018982",
    "Pompe": "MONDO:0009290",
    "asthma": "MONDO:0004979",
}
DISEASE = dict(NCL, **OTHER)
CLN3_GENE = "NCBIGene:1201"

# Finding 1 counts training examples for these; finding 3 correlates with these.
COUNT_FOR = list(NCL) + ["NCL_group", "NCL8_northern_epilepsy", "type_2_diabetes", "epilepsy", "Gaucher_type_1", "Fabry"]
COMPARE_WITH = ["Dravet", "Niemann_Pick_C1", "Pompe", "Fabry", "asthma", "Gaucher_type_1", "epilepsy"]

# "Lysosomal storage disease" (MONDO:0002561) and every term below it in the
# MONDO disease ontology, release 2026-11-03, read from the EBI Ontology Lookup
# Service: 185 terms, written here without the "MONDO:" prefix. Every Cure's
# disease list has no lysosomal category, and the "subclass of" links in its
# graph reach only 29 of these terms, so this list is the one input that is not
# an Every Cure file. It only selects which rows finding 2c prints.
LYSOSOMAL_TERMS = ["MONDO:" + number for number in """
0000155 0001586 0001982 0002561 0002615 0008045 0008083 0008601 0008602 0008705 0008767 0008768 0008769
0008830 0008948 0009064 0009066 0009218 0009254 0009260 0009261 0009262 0009265 0009266 0009267 0009268
0009290 0009296 0009499 0009561 0009562 0009590 0009591 0009647 0009650 0009652 0009653 0009655 0009656
0009657 0009658 0009659 0009660 0009661 0009662 0009737 0009738 0009744 0009745 0009756 0009757 0009940
0010006 0010017 0010027 0010028 0010088 0010099 0010100 0010155 0010281 0010526 0010674 0010830 0011093
0011144 0011449 0011758 0011759 0011760 0011871 0011873 0011945 0012188 0012221 0012222 0012391 0012414
0012517 0012545 0012588 0012719 0012720 0012721 0013342 0013866 0014147 0015611 0015674 0016089 0016090
0016091 0016239 0016295 0016306 0016307 0016308 0016309 0016310 0016315 0016316 0017171 0017172 0017694
0017719 0017720 0017721 0017722 0017723 0017724 0017725 0017726 0017728 0017729 0017730 0017731 0017732
0017733 0017734 0017736 0017737 0017738 0017779 0017809 0018129 0018149 0018150 0018467 0018485 0018868
0018931 0018937 0018938 0018982 0019148 0019149 0019245 0019246 0019248 0019249 0019251 0019255 0019260
0019261 0019262 0019264 0019346 0019366 0019681 0019682 0020143 0020384 0022424 0030524 0030947 0031422
0035423 0100122 0100151 0100464 0100517 0100524 0700393 0800449 0850001 0850058 0979259 0979339 0979340
0979341 0979342 0979343 0979344 0979345 0979346 0979347 0979348 0979349 0979350 0979367 0979368 0979370
0979371 0979372 0979373
""".split()]


# What Every Cure's two dataset cards say about the pairs that carry an
# indications-list flag, quoted word for word from the cards (README.md) at the
# pinned revisions. The cards are not downloaded by this script.
CARD_QUOTES = [
    ("matrix-scores card, under the heading 'Ground Truth Labels'",
     "These flags indicate whether a drug-disease pair appears in curated reference datasets used during model training and evaluation."),
    ("matrix-scores card, column is_known_positive",
     "`true` if this pair is a confirmed drug-disease treatment association in the training data"),
    ("matrix-scores card, column ec_indications_list_on_label",
     "`true` if the pair appears as an on-label indication in the Every Cure indications list"),
    ("indications-list card, summary",
     "The Every Cure Indications List is a manually curated list of on-label and off-label indications used by the MATRIX project for drug repurposing predictions."),
]
CARD_SILENCE = ("Neither card says whether the listed pairs are meant to be training examples, or are held out "
                "from training on purpose, for evaluation. The cards say nothing either way.")


# ----------------------------------------------------------------------------
# Download: whole files, one at a time, each checked against its sha256
# ----------------------------------------------------------------------------

class _DropTokenOnRedirect(urllib.request.HTTPRedirectHandler):
    """Hugging Face redirects a download to a storage host. The token is not sent there."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and not newurl.startswith(HF + "/"):
            new.headers.pop("Authorization", None)
            new.unredirected_hdrs.pop("Authorization", None)
        return new


_OPENER = urllib.request.build_opener(_DropTokenOnRedirect)


def _open(url, timeout=120):
    """Open a URL. If HF_TOKEN is set it is sent to huggingface.co only, and never printed."""
    headers = {"User-Agent": USER_AGENT}
    token = os.environ.get("HF_TOKEN")
    if token and url.startswith(HF + "/"):
        headers["Authorization"] = "Bearer " + token
    return _OPENER.open(urllib.request.Request(url, headers=headers), timeout=timeout)


def _with_retries(what, action, tries=8):
    """Run action(). On HTTP 429 wait as long as the server says (or 60 s); on other errors back off."""
    for attempt in range(1, tries + 1):
        try:
            return action()
        except urllib.error.HTTPError as err:
            if err.code == 429:
                wait = int(err.headers.get("Retry-After") or 60)
            elif err.code in (500, 502, 503, 504):
                wait = 15 * attempt
            else:
                raise
            reason = "HTTP %d" % err.code
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as err:
            wait, reason = 15 * attempt, repr(err)
        if attempt == tries:
            raise RuntimeError("gave up on %s after %d tries (%s)" % (what, tries, reason))
        print("    %s: %s, waiting %d s (try %d of %d)" % (what, reason, wait, attempt, tries), flush=True)
        time.sleep(wait)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def list_remote_files(name, revision, folder):
    """Ask Hugging Face which parquet files the pinned revision holds, with size and sha256."""
    url = "%s/api/datasets/%s/%s/tree/%s/%s" % (HF, ORG, name, revision, folder)
    listing = _with_retries("file list of " + name, lambda: json.load(_open(url)))
    files = [{"path": e["path"], "size": e["size"], "sha256": e["lfs"]["oid"]}
             for e in listing if e.get("type") == "file" and e["path"].endswith(".parquet")]
    return sorted(files, key=lambda f: f["path"])


def download_file(name, revision, entry, dest):
    """Download one whole file (no range requests) and keep it only if its sha256 is right."""
    url = "%s/datasets/%s/%s/resolve/%s/%s" % (HF, ORG, name, revision, entry["path"])
    part = dest + ".part"

    def fetch():
        digest = hashlib.sha256()
        with _open(url) as response, open(part, "wb") as out:
            for block in iter(lambda: response.read(1 << 20), b""):
                out.write(block)
                digest.update(block)
        return digest.hexdigest()

    got = _with_retries(entry["path"], fetch)
    if got != entry["sha256"]:
        os.remove(part)
        raise RuntimeError("sha256 of %s is %s, Hugging Face lists %s" % (entry["path"], got, entry["sha256"]))
    os.replace(part, dest)


def fetch_all(cache, skip_download):
    """
    Make sure every pinned file is in the cache and has the sha256 Hugging Face lists for it.
    Returns the manifest: dataset -> revision and files (path, size, sha256). The manifest is
    saved as manifest.json in the cache, and --skip-download reads it from there.
    """
    manifest_path = os.path.join(cache, "manifest.json")
    if skip_download:
        if not os.path.exists(manifest_path):
            sys.exit("No manifest.json in %s. Run once without --skip-download." % cache)
        with open(manifest_path) as handle:
            manifest = json.load(handle)
    else:
        os.makedirs(cache, exist_ok=True)
        manifest = {}
        for name, (revision, folder) in DATASETS.items():
            manifest[name] = {"revision": revision, "files": list_remote_files(name, revision, folder)}
        with open(manifest_path, "w") as handle:
            json.dump(manifest, handle, indent=1)
    for name, info in manifest.items():
        if info["revision"] != DATASETS[name][0]:
            sys.exit("manifest.json pins another revision of %s. Run without --skip-download." % name)
        for entry in info["files"]:
            dest = os.path.join(cache, name, entry["path"])
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.exists(dest) and os.path.getsize(dest) == entry["size"] and sha256_of(dest) == entry["sha256"]:
                continue
            if skip_download:
                sys.exit("Missing or changed file: %s. Run without --skip-download." % dest)
            started = time.time()
            download_file(name, info["revision"], entry, dest)
            print("  fetched %s/%s  %.0f MB in %.0f s" % (name, entry["path"], entry["size"] / 1e6, time.time() - started), flush=True)
            time.sleep(1)
        print("  %-17s %2d files, sha256 verified, revision %s" % (name, len(info["files"]), info["revision"]), flush=True)
    return manifest


# ----------------------------------------------------------------------------
# Small helpers: database, queries, printing, recording
# ----------------------------------------------------------------------------

def open_database(cache):
    """Open DuckDB in memory and name the parquet files as views. DuckDB reads them from disk."""
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=4")   # more threads read more of the files at once and need more memory
    con.execute("SET preserve_insertion_order=false")
    con.execute("SET temp_directory='%s'" % os.path.join(cache, "duckdb-tmp").replace("'", "''"))
    for view, name in [("scores", "matrix-scores"), ("kg_edges", "kg-edges"), ("kg_nodes", "kg-nodes"),
                       ("indications", "indications-list"), ("drugs", "drug-list"), ("diseases", "disease-list")]:
        pattern = os.path.join(cache, name, DATASETS[name][1], "*.parquet").replace("'", "''")
        con.execute("CREATE VIEW %s AS SELECT * FROM read_parquet('%s')" % (view, pattern))
    # The disease terms the findings use, as a table to join against.
    con.execute("CREATE TEMP TABLE focus_diseases(label VARCHAR, id VARCHAR)")
    con.executemany("INSERT INTO focus_diseases VALUES (?, ?)", list(DISEASE.items()))
    return con


def q(con, sql, params=None):
    """Run a query and return its rows as a list of dictionaries."""
    cursor = con.execute(sql, params or [])
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def id_table(con, table, ids):
    """Put a list of IDs in a temporary table with one column, id."""
    con.execute("CREATE OR REPLACE TEMP TABLE %s(id VARCHAR)" % table)
    con.executemany("INSERT INTO %s VALUES (?)" % table, [(i,) for i in ids])


def prepare_scores(con):
    """
    Three small tables cut from the 39.5 million rows of the scores file (made once):
      focus_scores  every row whose disease is one of the terms in DISEASE
      drug_ids      Every Cure drug ID (source_ec_id) -> the drug ID the scores use (source)
      training      every training example: source, target, y (1 known positive, 0 known negative)
    """
    if q(con, "SELECT count(*) AS n FROM duckdb_tables() WHERE table_name = 'training'")[0]["n"]:
        return
    con.execute("CREATE TEMP TABLE focus_scores AS SELECT f.label, s.* FROM scores s JOIN focus_diseases f ON f.id = s.target")
    con.execute("CREATE TEMP TABLE drug_ids AS SELECT DISTINCT source_ec_id AS ec_id, source FROM scores WHERE source_ec_id IS NOT NULL")
    con.execute("CREATE TEMP TABLE training AS SELECT source, target, y FROM scores WHERE is_known_positive OR is_known_negative")
    # A name for every drug ID the scores use: the drug-list name where the drug has
    # an Every Cure ID, otherwise the name of the graph node with that ID.
    con.execute("""
        CREATE TEMP TABLE source_names AS
        SELECT t.source, coalesce(l.name, n.name) AS name
        FROM (SELECT source FROM training UNION SELECT source FROM drug_ids) t
        LEFT JOIN drug_ids d ON d.source = t.source
        LEFT JOIN drugs l ON l.id = d.ec_id
        LEFT JOIN (SELECT id, name FROM kg_nodes WHERE id IN (SELECT source FROM training)) n ON n.id = t.source""")


def drug(con, name):
    """Look a drug up in Every Cure's drug list by its exact name; add the ID the scores use for it."""
    found = q(con, """SELECT l.id AS ec_id, l.name, l.synonyms, l.drugbank_id, l.translator_id, d.source AS scores_id
                      FROM drugs l LEFT JOIN drug_ids d ON d.ec_id = l.id WHERE lower(l.name) = lower(?)""", [name])
    if len(found) != 1:
        sys.exit("Expected one drug-list entry named %r, found %d" % (name, len(found)))
    return found[0]


class Report:
    """Prints the report as it goes, and keeps every value and record for results.json."""

    def __init__(self, expected):
        self.expected = expected      # key -> {"expected": ..., "decimals": ..., "from": ...}
        self.values = {}              # key -> value found
        self.comparison = {}          # key -> {"found", "expected", "status", ...}
        self.records = {}             # name -> rows, the exact records behind a finding
        self._pending = []

    def say(self, text=""):
        print(text, flush=True)

    def heading(self, text):
        self.say("\n" + "=" * 100 + "\n" + text + "\n" + "=" * 100)

    def value(self, key, found):
        """Record one value; it is compared with expected.json when the finding ends."""
        self.values[key] = found
        self._pending.append(key)

    def keep(self, name, rows):
        self.records[name] = rows

    def table(self, rows, columns, title=None, widest=70):
        """Print rows (dictionaries) as an aligned table. Long cells are cut for the screen only."""
        if title:
            self.say("\n" + title)
        if not rows:
            self.say("  (no rows)")
            return
        cells = [[show(row.get(c), 200 if c == "value" else widest) for c in columns] for row in rows]
        widths = [max(len(c), *(len(line[i]) for line in cells)) for i, c in enumerate(columns)]
        self.say("  " + "  ".join(c.ljust(w) for c, w in zip(columns, widths)))
        self.say("  " + "  ".join("-" * w for w in widths))
        for line in cells:
            self.say("  " + "  ".join(cell.ljust(w) for cell, w in zip(line, widths)))

    def compare(self):
        """Print found against reported for every value recorded since the last call."""
        lines = []
        for key in self._pending:
            found, spec = self.values[key], self.expected.get(key)
            if spec is None:
                status, reported = "NEW", ""
            else:
                reported = spec["expected"]
                status = "MATCH" if same(found, spec) else "DIFFERS"
            self.comparison[key] = {"found": found, "reported": reported if spec else None, "status": status}
            if spec and spec.get("from"):
                self.comparison[key]["reported_in"] = spec["from"]
            lines.append({"value": key, "found": found, "reported": reported, "status": status})
        self._pending = []
        self.table(lines, ["value", "found", "reported", "status"], "Found, against what the study report states:", widest=48)


def same(found, spec):
    """Is the value found the value reported? Rounded first if the report gives it rounded."""
    reported = spec["expected"]
    if "decimals" in spec:
        return found is not None and round(found, spec["decimals"]) == reported
    if "rel_tol" in spec:
        return found is not None and math.isclose(found, reported, rel_tol=spec["rel_tol"])
    return found == reported


def show(value, widest=70):
    """A value as text for the screen."""
    if value is None:
        return ""
    if isinstance(value, float):
        text = "%.4g" % value if abs(value) < 0.001 or abs(value) >= 1e6 else ("%.4f" % value).rstrip("0").rstrip(".")
    elif isinstance(value, (list, tuple)):
        text = "; ".join(str(v) for v in value)
    else:
        text = str(value)
    return text if len(text) <= widest else text[: widest - 3] + "..."


# ----------------------------------------------------------------------------
# Finding 1
# ----------------------------------------------------------------------------

def finding_1_training_examples(con, out):
    """
    Does the model have a training example for any NCL?

    Counts, for each NCL disease term and for a few well-known diseases, the rows of
    the scores file, the rows with a rank, the known positives and the known negatives.
    Then the same totals over the whole file.
    Columns: target, rank_drug, is_known_positive, is_known_negative, y, source.
    """
    out.heading("PART 1. Training examples for the NCLs")
    prepare_scores(con)

    total = q(con, """
        SELECT count(*) AS rows,
               count(*) FILTER (WHERE is_known_positive OR is_known_negative) AS training_examples,
               count(*) FILTER (WHERE is_known_positive) AS known_positives,
               count(*) FILTER (WHERE is_known_negative) AS known_negatives,
               count(*) FILTER (WHERE is_known_positive AND is_known_negative) AS both_flags,
               count(rank_drug) AS ranked_rows,
               count(*) FILTER (WHERE (is_known_positive OR is_known_negative) AND rank_drug IS NOT NULL) AS training_examples_with_rank,
               count(*) FILTER (WHERE NOT (is_known_positive OR is_known_negative) AND rank_drug IS NULL) AS rows_neither_ranked_nor_training,
               count(*) FILTER (WHERE (is_known_positive OR is_known_negative) AND source_ec_id IS NOT NULL) AS training_examples_with_ec_drug_id,
               count(*) FILTER (WHERE (is_known_positive OR is_known_negative) AND untransformed_treat_score IS NOT NULL) AS training_examples_with_score,
               count(*) FILTER (WHERE (is_known_positive OR is_known_negative) AND ec_indications_list IS NOT NULL) AS training_examples_with_indications_flag,
               count(DISTINCT target) AS diseases,
               count(DISTINCT target) FILTER (WHERE rank_drug IS NOT NULL) AS diseases_with_ranked_rows,
               count(DISTINCT source) AS drug_ids,
               count(DISTINCT source_ec_id) AS ranked_drugs
        FROM scores""")[0]
    out.say("\nThe whole scores file:")
    for key, found in total.items():
        out.say("  %-44s %s" % (key, found))
        out.value("1.file." + key, found)
    out.say("""
  How the file is laid out, as these counts show: a training example is a row of its own.
  It carries the drug ID, the disease ID and the label (y = 1 or 0) and nothing else: no
  Every Cure drug ID, no score, no rank, and no value in the indications-list columns.
  Every other row is a ranked row, and no ranked row is a training example. So a pair
  that was a training example is absent from its disease's ranking.
  The dataset card says y = 2 marks an unknown pair; in the file y is empty on those rows.""")

    per_disease = q(con, """
        SELECT f.label, f.id AS disease_id, d.name AS disease_name,
               count(s.target) AS rows,
               count(s.rank_drug) AS ranked,
               count(*) FILTER (WHERE s.is_known_positive) AS known_positives,
               count(*) FILTER (WHERE s.is_known_negative) AS known_negatives
        FROM focus_diseases f LEFT JOIN focus_scores s ON s.target = f.id LEFT JOIN diseases d ON d.id = f.id
        GROUP BY f.label, f.id, d.name""")
    per_disease = sorted((r for r in per_disease if r["label"] in COUNT_FOR), key=lambda r: COUNT_FOR.index(r["label"]))
    for row in per_disease:
        row["training_examples"] = row["known_positives"] + row["known_negatives"]
        for column in ("rows", "ranked", "known_positives", "known_negatives", "training_examples"):
            out.value("1.%s.%s" % (row["label"], column), row[column])
    out.table(per_disease, ["label", "disease_id", "disease_name", "rows", "ranked", "known_positives", "known_negatives"],
              "Per disease term (rows = ranked rows + training examples):")
    out.keep("1.per_disease", per_disease)
    out.value("1.ncl13.with_a_training_example", sum(1 for r in per_disease if r["label"] in NCL and r["training_examples"]))

    labels = q(con, """
        SELECT f.label, t.target AS disease_id, t.source AS drug_id, n.name AS drug_name,
               CASE t.y WHEN 1 THEN 'known positive' ELSE 'known negative' END AS label_given
        FROM training t JOIN focus_diseases f ON f.id = t.target LEFT JOIN source_names n ON n.source = t.source
        WHERE f.label IN ('NCL8_northern_epilepsy', 'Gaucher_type_1', 'Fabry')
        ORDER BY f.label, t.y DESC, n.name""")
    out.table(labels, ["label", "disease_id", "drug_id", "drug_name", "label_given"],
              "The training examples of the NCL subtype term, and of Gaucher type 1 and Fabry disease for scale:")
    out.keep("1.training_rows_listed", labels)
    subtype = [r for r in labels if r["label"] == "NCL8_northern_epilepsy"]
    out.value("1.NCL8_northern_epilepsy.known_positive_drugs", sorted(r["drug_name"].lower() for r in subtype if r["label_given"] == "known positive"))
    out.value("1.NCL8_northern_epilepsy.known_negative_drugs", sorted(r["drug_name"].lower() for r in subtype if r["label_given"] == "known negative"))
    out.say("\n  The scores file has no column that says where a label came from.")
    out.compare()


# ----------------------------------------------------------------------------
# Finding 2
# ----------------------------------------------------------------------------

def scored_row(con, ec_id, disease_id):
    """The ranked row of one drug (by Every Cure drug ID) for one disease, with every column."""
    found = q(con, "SELECT * FROM focus_scores WHERE source_ec_id = ? AND target = ?", [ec_id, disease_id])
    return found[0] if found else None


def training_rows_for_pair(con, drug_entry, disease_id):
    """Training examples for this drug and disease, under either ID the drug goes by."""
    return q(con, "SELECT source, target, y FROM training WHERE target = ? AND source IN (?, ?)",
             [disease_id, drug_entry["scores_id"], drug_entry["translator_id"]])


def finding_2_approved_treatments_not_taught(con, out):
    """
    Approved treatments that are on Every Cure's own indications list and still are
    not training examples.

    (a) cerliponase alfa for CLN2, (b) levacetylleucine for Niemann-Pick disease type C,
    (c) the whole indications list joined to the scores file, pair by pair.
    Columns: scores source_ec_id, source, target, rank_drug, the three scores and every
    flag; indications list ec_id, translator_id, target, on_label, off_label.
    """
    out.heading("PART 2. Approved treatments that are not training examples")
    prepare_scores(con)
    ranked = {r["label"]: r["n"] for r in q(con, "SELECT label, count(rank_drug) AS n FROM focus_scores GROUP BY label")}

    # ---- (a) cerliponase alfa
    cerliponase = drug(con, "Cerliponase alfa")
    out.say("\n(a) Cerliponase alfa: drug list %(ec_id)s, the scores call it %(scores_id)s" % cerliponase)
    for label in ("CLN2", "CLN3"):
        row = scored_row(con, cerliponase["ec_id"], DISEASE[label])
        out.say("\n  Its row for %s (%s), every column:" % (label, DISEASE[label]))
        for column, found in row.items():
            if column != "label":
                out.say("    %-32s %s" % (column, found))
        out.keep("2a.cerliponase_alfa.%s.row" % label, row)
        out.value("2a.%s.cerliponase_alfa.rank_drug" % label, row["rank_drug"])
        out.value("2a.%s.drugs_ranked" % label, ranked[label])
        if label == "CLN2":
            out.value("2a.CLN2.cerliponase_alfa.treat_score", row["untransformed_treat_score"])
            out.value("2a.CLN2.cerliponase_alfa.not_treat_score", row["not treat score"])
            out.value("2a.CLN2.cerliponase_alfa.unknown_score", row["unknown score"])
            for flag in ("ec_indications_list_on_label", "ec_indications_list", "is_known_positive", "is_known_negative"):
                out.value("2a.CLN2.cerliponase_alfa." + flag, row[flag])
            out.value("2a.CLN2.cerliponase_alfa.other_flags_set", sorted(
                f for f in ("trial_sig_better", "trial_non_sig_better", "trial_sig_worse", "trial_non_sig_worse",
                            "off_label", "ec_indications_list_off_label") if row[f]))
            out.value("2a.CLN2.cerliponase_alfa.training_rows_for_pair", len(training_rows_for_pair(con, cerliponase, DISEASE[label])))
    listed = q(con, "SELECT * FROM indications WHERE ec_id = ?", [cerliponase["ec_id"]])
    out.table(listed, ["ec_id", "drug_name", "target", "disease_name", "on_label", "off_label"], "  Its rows in the indications list:")
    out.keep("2a.cerliponase_alfa.indications_rows", listed)
    out.value("2a.indications_list.rows_for_any_of_the_13_ncls",
              q(con, "SELECT count(*) AS n FROM indications WHERE target IN (SELECT id FROM focus_diseases WHERE label LIKE 'CLN%')")[0]["n"])
    out.value("2a.indications_list.rows_naming_ceroid_lipofuscinosis",
              q(con, "SELECT count(*) AS n FROM indications WHERE disease_name ILIKE '%ceroid%'")[0]["n"])
    out.value("2a.indications_list.rows_for_CLN3",
              q(con, "SELECT count(*) AS n FROM indications WHERE target = ?", [DISEASE["CLN3"]])[0]["n"])

    # ---- (b) levacetylleucine, with arimoclomol and miglustat beside it
    out.say("\n(b) Levacetylleucine for Niemann-Pick disease type C (%s) and type C1 (%s),\n    with arimoclomol and miglustat for contrast:"
            % (DISEASE["Niemann_Pick_C"], DISEASE["Niemann_Pick_C1"]))
    lines = []
    for name in ("Levacetylleucine", "Arimoclomol", "Miglustat"):
        entry = drug(con, name)
        for label in ("Niemann_Pick_C", "Niemann_Pick_C1"):
            row = scored_row(con, entry["ec_id"], DISEASE[label]) or {}
            taught = training_rows_for_pair(con, entry, DISEASE[label])
            on_list = q(con, "SELECT on_label, off_label FROM indications WHERE ec_id = ? AND target = ?", [entry["ec_id"], DISEASE[label]])
            lines.append({
                "drug": name, "ec_id": entry["ec_id"], "scores_id": entry["scores_id"], "disease": label,
                "rank_drug": row.get("rank_drug"), "of": ranked[label],
                "treat_score": row.get("untransformed_treat_score"),
                "on_label_flag": row.get("ec_indications_list_on_label"),
                "indications_list": ("on-label" if on_list[0]["on_label"] else "off-label") if on_list else "no row",
                "training_example": {1: "known positive", 0: "known negative"}[taught[0]["y"]] if taught else "no",
            })
            key = "2b.%s.%s." % (label, name.lower())
            out.value(key + "rank_drug", row.get("rank_drug"))
            if name == "Levacetylleucine":
                out.value(key + "on_label_flag", row.get("ec_indications_list_on_label"))
                out.value(key + "training_rows_for_pair", len(taught))
    for label in ("Niemann_Pick_C", "Niemann_Pick_C1"):
        out.value("2b.%s.drugs_ranked" % label, ranked[label])
    out.table(lines, ["drug", "ec_id", "scores_id", "disease", "rank_drug", "of", "treat_score", "on_label_flag", "indications_list", "training_example"])
    out.keep("2b.niemann_pick_rows", lines)
    taught = q(con, """SELECT t.target AS disease_id, t.source AS drug_id, n.name AS drug_name,
                              CASE t.y WHEN 1 THEN 'known positive' ELSE 'known negative' END AS label_given
                       FROM training t LEFT JOIN source_names n ON n.source = t.source
                       WHERE t.target IN (?, ?) ORDER BY t.target, t.y DESC, n.name""",
               [DISEASE["Niemann_Pick_C"], DISEASE["Niemann_Pick_C1"]])
    out.table(taught, ["disease_id", "drug_id", "drug_name", "label_given"], "  Every training example of these two disease terms:")
    out.keep("2b.niemann_pick_training_rows", taught)

    # ---- (c) the whole indications list against the whole scores file
    out.say("""
(c) The whole file. The indications-list flags sit on ranked rows only (finding 1), so
    counting flags on training rows would always give zero. The question "which listed
    indications are training examples" is answered by joining the indications list
    itself to the scores file, pair by pair.""")
    flags = q(con, """
        SELECT count(*) FILTER (WHERE ec_indications_list_on_label) AS on_label_flag,
               count(*) FILTER (WHERE ec_indications_list_off_label) AS off_label_flag,
               count(*) FILTER (WHERE ec_indications_list) AS either_flag,
               count(*) FILTER (WHERE ec_indications_list_on_label AND ec_indications_list_off_label) AS both_flags,
               count(*) FILTER (WHERE ec_indications_list_on_label AND is_known_positive) AS on_label_flag_and_known_positive,
               count(*) FILTER (WHERE ec_indications_list_on_label AND is_known_negative) AS on_label_flag_and_known_negative,
               count(*) FILTER (WHERE ec_indications_list_off_label AND is_known_positive) AS off_label_flag_and_known_positive,
               count(*) FILTER (WHERE ec_indications_list_off_label AND is_known_negative) AS off_label_flag_and_known_negative
        FROM scores""")[0]
    out.say("\n  Rows of the scores file by flag:")
    for key, found in flags.items():
        out.say("    %-40s %s" % (key, found))
        out.value("2c.scores." + key, found)

    # One row per indications-list pair: is it ranked, and is it a training example?
    # A drug is matched by its Every Cure ID to ranked rows, and by the ID the scores use
    # for it (or the list's own translator_id) to training rows, which carry no Every Cure ID.
    con.execute("""
        CREATE OR REPLACE TEMP TABLE listed AS
        SELECT i.__index_level_0__ AS list_row, i.ec_id, i.drug_name, i.translator_id, d.source AS scores_id,
               i.target, i.disease_name, i.on_label, i.off_label
        FROM indications i LEFT JOIN drug_ids d ON d.ec_id = i.ec_id""")
    con.execute("""
        CREATE OR REPLACE TEMP TABLE listed_ranked AS
        SELECT l.list_row, s.rank_drug, s.ec_indications_list_on_label AS on_flag, s.ec_indications_list_off_label AS off_flag
        FROM scores s JOIN listed l ON s.source_ec_id = l.ec_id AND s.target = l.target""")
    con.execute("""
        CREATE OR REPLACE TEMP TABLE listed_taught AS
        SELECT l.list_row, min(t.y) AS y_min, max(t.y) AS y_max
        FROM listed l JOIN training t ON t.target = l.target AND t.source IN (l.translator_id, l.scores_id)
        GROUP BY l.list_row""")
    con.execute("""
        CREATE OR REPLACE TEMP TABLE listed_status AS
        SELECT l.*, r.rank_drug, r.on_flag, r.off_flag, t.y_max AS y,
               CASE WHEN t.y_max = 1 THEN 'known positive'
                    WHEN t.y_max = 0 THEN 'known negative'
                    WHEN r.list_row IS NOT NULL THEN 'ranked, not a training example'
                    WHEN l.scores_id IS NULL THEN 'absent: the drug has no row in the scores file'
                    ELSE 'absent: the drug is scored, this pair is not in the file' END AS status
        FROM listed l LEFT JOIN listed_ranked r ON r.list_row = l.list_row LEFT JOIN listed_taught t ON t.list_row = l.list_row""")
    sanity = q(con, """
        SELECT count(*) AS rows, count(DISTINCT list_row) AS distinct_rows,
               count(*) FILTER (WHERE on_label) AS on_label_rows, count(*) FILTER (WHERE off_label) AS off_label_rows,
               count(*) FILTER (WHERE on_label AND off_label) AS marked_both, count(*) FILTER (WHERE NOT on_label AND NOT off_label) AS marked_neither,
               count(*) FILTER (WHERE y IS NOT NULL AND rank_drug IS NOT NULL) AS both_ranked_and_training_example,
               count(*) FILTER (WHERE rank_drug IS NOT NULL AND on_label AND NOT on_flag) AS on_label_ranked_without_the_flag,
               count(*) FILTER (WHERE rank_drug IS NOT NULL AND off_label AND NOT off_flag) AS off_label_ranked_without_the_flag
        FROM listed_status""")[0]
    sanity["conflicting_labels"] = q(con, "SELECT count(*) AS n FROM listed_taught WHERE y_min <> y_max")[0]["n"]
    sanity["flagged_rows_with_no_list_row"] = q(con, """
        SELECT count(*) AS n FROM scores s WHERE s.ec_indications_list
          AND NOT EXISTS (SELECT 1 FROM listed l WHERE l.ec_id = s.source_ec_id AND l.target = s.target)""")[0]["n"]
    out.say("\n  The indications list, and whether the flags and the list agree:")
    for key, found in sanity.items():
        out.say("    %-40s %s" % (key, found))
        out.value("2c.list." + key, found)

    counts = q(con, """
        SELECT CASE WHEN on_label THEN 'on-label' ELSE 'off-label' END AS marked, status, count(*) AS pairs
        FROM listed_status GROUP BY 1, 2 ORDER BY 1 DESC, 3 DESC""")
    out.table(counts, ["marked", "status", "pairs"], "  Every indications-list pair, by what the scores file holds for it:")
    out.keep("2c.list_by_status", counts)
    short = {"known positive": "known_positive", "known negative": "known_negative",
             "ranked, not a training example": "ranked_not_training_example",
             "absent: the drug has no row in the scores file": "absent_drug_not_scored",
             "absent: the drug is scored, this pair is not in the file": "absent_pair_not_in_file"}
    for marked in ("on-label", "off-label"):
        for status, name in short.items():
            pairs = [r["pairs"] for r in counts if r["marked"] == marked and r["status"] == status]
            out.value("2c.%s.%s" % (marked.replace("-", "_"), name), pairs[0] if pairs else 0)

    spread = q(con, """
        SELECT count(*) AS pairs, min(rank_drug) AS best, quantile_cont(rank_drug, 0.25) AS quartile_1,
               median(rank_drug) AS median, quantile_cont(rank_drug, 0.75) AS quartile_3, max(rank_drug) AS worst,
               count(*) FILTER (WHERE rank_drug <= 100) AS in_top_100,
               count(*) FILTER (WHERE rank_drug > 874) AS in_bottom_half
        FROM listed_status WHERE on_label AND status = 'ranked, not a training example'""")[0]
    out.say("\n  Where the model ranks the on-label pairs it was not taught (rank among about 1,748 drugs):")
    for key, found in spread.items():
        out.say("    %-40s %s" % (key, show(found)))
        out.value("2c.on_label_not_taught.rank." + key, found)

    # The same ranks as a histogram in bins of 100 (1-100, 101-200, ...; the last bin ends at
    # the highest rank any disease has, which is the number of ranked drugs).
    last_rank = q(con, "SELECT max(rank_drug) AS n FROM scores")[0]["n"]
    in_bin = {r["bin"]: r["pairs"] for r in q(con, """
        SELECT (rank_drug - 1) // 100 AS bin, count(*) AS pairs
        FROM listed_status WHERE on_label AND status = 'ranked, not a training example' GROUP BY 1""")}
    histogram = [{"from": b * 100 + 1, "to": min(b * 100 + 100, last_rank), "pairs": in_bin.get(b, 0)}
                 for b in range((last_rank - 1) // 100 + 1)]
    out.say("\n  The same ranks in bins of 100:")
    for line in histogram:
        out.say("    %4d-%-4d  %4d  %s" % (line["from"], line["to"], line["pairs"], "#" * round(line["pairs"] / 5)))
    out.keep("2c.on_label_not_taught.rank_histogram", histogram)
    out.value("2c.on_label_not_taught.rank_histogram.pairs_in_all_bins", sum(line["pairs"] for line in histogram))
    out.value("2c.on_label_not_taught.rank_histogram.pairs_in_first_bin", histogram[0]["pairs"])

    # Three approved lysosomal treatments against that spread: how many of the pairs rank
    # at that rank or worse. (A pair that is itself one of them is counted.)
    reference = []
    for name, label in (("Cerliponase alfa", "CLN2"), ("Levacetylleucine", "Niemann_Pick_C"), ("Levacetylleucine", "Niemann_Pick_C1")):
        row = scored_row(con, drug(con, name)["ec_id"], DISEASE[label])
        at_or_worse = q(con, """SELECT count(*) AS n FROM listed_status
                                WHERE on_label AND status = 'ranked, not a training example' AND rank_drug >= ?""", [row["rank_drug"]])[0]["n"]
        line = {"drug": name, "disease": label, "disease_id": DISEASE[label], "rank_drug": row["rank_drug"],
                "is_itself_one_of_the_pairs": bool(row["ec_indications_list_on_label"]),
                "pairs_at_this_rank_or_worse": at_or_worse, "of_pairs": spread["pairs"],
                "share": at_or_worse / spread["pairs"]}
        reference.append(line)
        key = "2c.on_label_not_taught.at_or_worse_than.%s_%s." % (name.lower().replace(" ", "_"), label)
        for column in ("rank_drug", "is_itself_one_of_the_pairs", "pairs_at_this_rank_or_worse", "share"):
            out.value(key + column, line[column])
    out.table(reference, ["drug", "disease", "disease_id", "rank_drug", "is_itself_one_of_the_pairs", "pairs_at_this_rank_or_worse", "of_pairs", "share"],
              "  Three approved lysosomal treatments against that spread:")
    out.keep("2c.on_label_not_taught.reference_ranks", reference)

    out.say("\n  What Every Cure's dataset cards say these flagged pairs are for (quoted from the cards):")
    for where, quote in CARD_QUOTES:
        out.say("    %s:\n      \"%s\"" % (where, quote))
    out.say("    " + CARD_SILENCE)
    out.keep("2c.what_the_dataset_cards_say", {"quotes": [{"where": w, "quote": t} for w, t in CARD_QUOTES], "summary": CARD_SILENCE})

    negatives = q(con, """SELECT list_row, ec_id, drug_name, scores_id, target, disease_name,
                                 CASE WHEN on_label THEN 'on-label' ELSE 'off-label' END AS marked, status
                          FROM listed_status WHERE status = 'known negative' ORDER BY on_label DESC, drug_name""")
    out.table(negatives, ["list_row", "ec_id", "drug_name", "scores_id", "target", "disease_name", "marked", "status"],
              "  Pairs on the indications list that the scores file labels a known NEGATIVE:")
    out.keep("2c.listed_pairs_labeled_known_negative", negatives)

    # Lysosomal storage diseases: the on-label pairs and what the scores file holds for each.
    id_table(con, "lysosomal", LYSOSOMAL_TERMS)
    terms = q(con, """
        SELECT count(*) AS terms,
               count(*) FILTER (WHERE EXISTS (SELECT 1 FROM diseases d WHERE d.id = l.id)) AS in_disease_list
        FROM lysosomal l""")[0]
    scored_terms = q(con, """
        SELECT count(DISTINCT s.target) FILTER (WHERE s.rank_drug IS NOT NULL) AS with_ranked_rows,
               count(DISTINCT s.target) FILTER (WHERE s.is_known_positive) AS with_a_known_positive,
               count(DISTINCT s.target) FILTER (WHERE s.is_known_positive OR s.is_known_negative) AS with_a_training_example
        FROM scores s JOIN lysosomal l ON l.id = s.target""")[0]
    for key, found in list(terms.items()) + list(scored_terms.items()):
        out.value("2c.lysosomal_terms." + key, found)
    lysosomal = q(con, """
        SELECT s.list_row, s.ec_id, s.drug_name, s.target, s.disease_name, s.status, s.rank_drug
        FROM listed_status s JOIN lysosomal l ON l.id = s.target WHERE s.on_label
        ORDER BY s.status DESC, s.disease_name, s.drug_name""")
    out.table(lysosomal, ["list_row", "ec_id", "drug_name", "target", "disease_name", "status", "rank_drug"],
              "  On-label pairs for lysosomal storage diseases (%d terms, %d with ranked rows, %d with a known positive):"
              % (terms["terms"], scored_terms["with_ranked_rows"], scored_terms["with_a_known_positive"]))
    out.keep("2c.lysosomal_on_label_pairs", lysosomal)
    out.value("2c.lysosomal.on_label_pairs", len(lysosomal))
    out.value("2c.lysosomal.on_label_pairs_known_positive", sum(1 for r in lysosomal if r["status"] == "known positive"))
    out.value("2c.lysosomal.on_label_pairs_not_known_positive", sum(1 for r in lysosomal if r["status"] != "known positive"))
    out.compare()


# ----------------------------------------------------------------------------
# Finding 3
# ----------------------------------------------------------------------------

def finding_3_ncl_rankings_alike(con, out):
    """
    How alike are the 13 NCL drug rankings, and how close are they to other diseases?

    Spearman rank correlation of rank_drug between two diseases, over the drugs ranked
    for both (drugs matched by source_ec_id; ranks re-ranked within the shared drugs).
    The study report used the plain correlation of the two rank_drug columns over the
    shared drugs without re-ranking; both are computed. They are identical when both
    diseases rank the same drugs, and differ slightly otherwise.
    Columns: target, source_ec_id, rank_drug.
    """
    out.heading("PART 3. How alike the NCL rankings are")
    prepare_scores(con)
    ties = q(con, """SELECT count(*) AS n FROM (SELECT label FROM focus_scores WHERE rank_drug IS NOT NULL
                     GROUP BY label, rank_drug HAVING count(*) > 1)""")[0]["n"]
    out.value("3.tied_ranks_within_a_disease", ties)
    pairs = q(con, """
        WITH r AS (SELECT label, source_ec_id AS drug, rank_drug FROM focus_scores WHERE rank_drug IS NOT NULL),
             p AS (SELECT a.label AS a, b.label AS b, a.rank_drug AS rank_a, b.rank_drug AS rank_b,
                          rank() OVER (PARTITION BY a.label, b.label ORDER BY a.rank_drug) AS shared_rank_a,
                          rank() OVER (PARTITION BY a.label, b.label ORDER BY b.rank_drug) AS shared_rank_b
                   FROM r a JOIN r b ON a.drug = b.drug AND a.label < b.label)
        SELECT a, b, count(*) AS shared_drugs, corr(shared_rank_a, shared_rank_b) AS spearman, corr(rank_a, rank_b) AS report_rule
        FROM p GROUP BY a, b""")
    by_pair = {}
    for row in pairs:
        by_pair[(row["a"], row["b"])] = by_pair[(row["b"], row["a"])] = row

    names = list(NCL)
    ncl_pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
    values = {pair: by_pair[pair]["spearman"] for pair in ncl_pairs}
    lowest, highest = min(values, key=values.get), max(values, key=values.get)
    out.value("3.ncl.pairs", len(ncl_pairs))
    out.value("3.ncl.min", values[lowest])
    out.value("3.ncl.median", statistics.median(values.values()))
    out.value("3.ncl.max", values[highest])
    out.value("3.ncl.min_pair", "%s|%s" % lowest)
    out.value("3.ncl.max_pair", "%s|%s" % highest)
    out.value("3.ncl.largest_gap_between_the_two_rules", max(abs(by_pair[p]["spearman"] - by_pair[p]["report_rule"]) for p in ncl_pairs))

    out.say("\nSpearman correlation between each pair of the 13 NCL rankings (78 pairs):\n")
    out.say("        " + "".join("%-7s" % n for n in names))
    for a in names:
        out.say("  %-6s" % a + "".join(("%-7s" % ("%.3f" % by_pair[(a, b)]["spearman"])) if a != b else "%-7s" % "." for b in names))
    out.keep("3.ncl_pairs", [{"a": a, "b": b, "shared_drugs": by_pair[(a, b)]["shared_drugs"],
                              "spearman": by_pair[(a, b)]["spearman"], "report_rule": by_pair[(a, b)]["report_rule"]} for a, b in ncl_pairs])

    lines = []
    for other in COMPARE_WITH + ["NCL_group", "Niemann_Pick_C", "type_2_diabetes"]:
        with_ncl = [by_pair[(n, other)] for n in names]
        line = {"compared_with": other, "disease_id": DISEASE[other],
                "shared_drugs": "%d to %d" % (min(r["shared_drugs"] for r in with_ncl), max(r["shared_drugs"] for r in with_ncl)),
                "median_spearman": statistics.median(r["spearman"] for r in with_ncl),
                "lowest": min(r["spearman"] for r in with_ncl), "highest": max(r["spearman"] for r in with_ncl),
                "median_report_rule": statistics.median(r["report_rule"] for r in with_ncl)}
        lines.append(line)
        out.value("3.ncl_vs.%s.median_spearman" % other, line["median_spearman"])
        out.value("3.ncl_vs.%s.median_report_rule" % other, line["median_report_rule"])
    out.table(lines, ["compared_with", "disease_id", "shared_drugs", "median_spearman", "lowest", "highest", "median_report_rule"],
              "Each of the 13 NCL rankings against another disease's ranking (median, lowest, highest of the 13):")
    out.keep("3.ncl_vs_other", lines)

    top = q(con, """SELECT s.rank_drug, l.name AS drug_name, s.source_ec_id AS ec_id, s.untransformed_treat_score AS treat_score
                    FROM focus_scores s LEFT JOIN drugs l ON l.id = s.source_ec_id
                    WHERE s.label = 'CLN3' AND s.rank_drug <= 15 ORDER BY s.rank_drug""")
    out.table(top, ["rank_drug", "drug_name", "ec_id", "treat_score"], "The first 15 drugs of the CLN3 ranking:")
    out.keep("3.cln3_first_15", top)
    out.value("3.cln3.first_15", [r["drug_name"] for r in top])
    out.compare()


# ----------------------------------------------------------------------------
# The graph: helpers shared by findings 4 and 5
# ----------------------------------------------------------------------------

EDGE_COLUMNS = ["subject", "subject_name", "predicate", "object", "object_name", "primary_knowledge_source",
                "upstream_data_source", "knowledge_level", "agent_type", "publications"]


def graph_nodes_for_drug(con, entry):
    """
    Every graph node that is this drug: the node whose ID the scores use, any node with the
    same name as the drug-list entry or one of its synonyms, and any node that lists the
    drug-list entry's DrugBank ID among its equivalent identifiers.
    Columns: kg-nodes id, name, category, equivalent_identifiers, upstream_data_source.
    """
    names = [entry["name"].lower()] + [s.lower() for s in (entry["synonyms"] or [])]
    id_table(con, "wanted_names", names)
    drugbank = "DRUGBANK:" + (entry["drugbank_id"] or "none")
    scored = q(con, "SELECT equivalent_identifiers FROM kg_nodes WHERE id = ?", [entry["scores_id"]])
    id_table(con, "scored_equivalents", sorted(set(scored[0]["equivalent_identifiers"] or [])) if scored else [])
    return q(con, """
        SELECT n.id, n.name, n.category, n.upstream_data_source, len(n.equivalent_identifiers) AS equivalent_ids,
               n.id = ? AS the_node_scored,
               list_contains(n.equivalent_identifiers, ?) AS has_the_drugbank_id,
               n.id IN (SELECT id FROM scored_equivalents) AS listed_as_equivalent_by_scored_node
        FROM kg_nodes n
        WHERE n.id = ? OR lower(n.name) IN (SELECT id FROM wanted_names) OR list_contains(n.equivalent_identifiers, ?)
        ORDER BY the_node_scored DESC, n.id""", [entry["scores_id"], drugbank, entry["scores_id"], drugbank])


def pull_links(con, table, node_ids):
    """
    Copy into a small table every link (edge) of the graph that has one of these nodes at
    either end. Two passes over the edge files: links that start at one of the nodes, then
    links that end at one and do not start at one (so no link is taken twice).
    """
    id_table(con, "wanted_nodes", node_ids)
    con.execute("""
        CREATE OR REPLACE TEMP TABLE %s AS
        SELECT * FROM kg_edges WHERE subject IN (SELECT id FROM wanted_nodes)
        UNION ALL
        SELECT * FROM kg_edges WHERE object IN (SELECT id FROM wanted_nodes)
                                 AND (subject IS NULL OR subject NOT IN (SELECT id FROM wanted_nodes))""" % table)


def links_touching(con, node_ids):
    """Every link of the graph with one of these nodes at either end, with the names of both ends."""
    pull_links(con, "wanted_links", node_ids)
    con.execute("""CREATE OR REPLACE TEMP TABLE link_names AS
                   SELECT id, name FROM kg_nodes WHERE id IN (SELECT subject FROM wanted_links UNION SELECT object FROM wanted_links)""")
    return q(con, """SELECT e.*, s.name AS subject_name, o.name AS object_name
                     FROM wanted_links e LEFT JOIN link_names s ON s.id = e.subject LEFT JOIN link_names o ON o.id = e.object
                     ORDER BY e.subject, e.predicate, e.object""")


def between(links, some_ids, other_ids):
    """The links that join a node of the first group to a node of the second, in either direction."""
    some_ids, other_ids = set(some_ids), set(other_ids)
    return [e for e in links if (e["subject"] in some_ids and e["object"] in other_ids)
            or (e["object"] in some_ids and e["subject"] in other_ids)]


# ----------------------------------------------------------------------------
# Finding 4
# ----------------------------------------------------------------------------

def finding_4_records_that_look_wrong(con, out):
    """
    Four records that look like errors, each printed in full so that it can be found.

    (a) graph links between cerliponase alfa and CLN3 (kg-edges: subject, predicate, object,
        primary_knowledge_source, upstream_data_source, publications), CLN2 for contrast;
    (b) cycloserine as a known positive for Gaucher disease (scores: source, target, y);
    (c) the drug-list entry for agalsidase alfa and beta (id, name, synonyms, aggregated_with);
    (d) the indications-list rows of olipudase alfa and pegunigalsidase alfa (all columns),
        checked against the treatment links Every Cure's graph holds from DrugCentral.
    """
    out.heading("PART 4. Records that look like errors")
    prepare_scores(con)

    # ---- (a) cerliponase alfa and CLN3 in the graph
    cerliponase = drug(con, "Cerliponase alfa")
    nodes = graph_nodes_for_drug(con, cerliponase)
    out.table(nodes, ["id", "name", "category", "upstream_data_source", "equivalent_ids", "the_node_scored",
                      "has_the_drugbank_id", "listed_as_equivalent_by_scored_node"],
              "(a) Graph nodes for cerliponase alfa (drug list %(ec_id)s, DrugBank %(drugbank_id)s):" % cerliponase)
    out.keep("4a.cerliponase_alfa.nodes", nodes)
    out.value("4a.cerliponase_alfa.nodes", len(nodes))
    node_ids = [n["id"] for n in nodes]
    links = links_touching(con, node_ids)
    for label in ("CLN3", "CLN2"):
        found = between(links, node_ids, [DISEASE[label]])
        out.table(found, EDGE_COLUMNS, "  Links between a cerliponase alfa node and the %s disease node (%s):" % (label, DISEASE[label]), widest=48)
        out.keep("4a.cerliponase_alfa.links_to_%s" % label, found)
        out.value("4a.cerliponase_alfa.links_to_%s" % label, len(found))
        out.value("4a.cerliponase_alfa.links_to_%s.sources" % label, sorted({e["primary_knowledge_source"] for e in found}))
    cln3 = between(links, node_ids, [DISEASE["CLN3"]])
    out.value("4a.cerliponase_alfa.links_to_CLN3.predicates", sorted({e["predicate"] for e in cln3}))
    out.value("4a.cerliponase_alfa.links_to_CLN3.on_the_node_scored", len(between(cln3, [cerliponase["scores_id"]], [DISEASE["CLN3"]])))
    cln2 = between(links, node_ids, [DISEASE["CLN2"]])
    out.value("4a.cerliponase_alfa.drugcentral_applied_to_treat_CLN2", sum(
        1 for e in cln2 if e["primary_knowledge_source"] == "infores:drugcentral" and e["predicate"] == "biolink:applied_to_treat"))
    # Every disease a "treats" link ties to a cerliponase alfa node, per node.
    treats = {}
    for e in links:
        if e["predicate"] == "biolink:treats":
            drug_end, other, other_name = (e["subject"], e["object"], e["object_name"]) if e["subject"] in node_ids else (e["object"], e["subject"], e["subject_name"])
            entry = treats.setdefault((drug_end, other), {"drug_node": drug_end, "disease_id": other, "disease_name": other_name,
                                                          "links": 0, "sources": set()})
            entry["links"] += 1
            entry["sources"].add(e["primary_knowledge_source"])
    treats = sorted(({**t, "sources": sorted(t["sources"])} for t in treats.values()), key=lambda t: (t["drug_node"], t["disease_id"]))
    labels = {v: k for k, v in DISEASE.items()}
    for t in treats:
        t["our_label"] = labels.get(t["disease_id"], "")
    out.table(treats, ["drug_node", "disease_id", "disease_name", "our_label", "links", "sources"],
              "  Every 'biolink:treats' link of a cerliponase alfa node, by disease (links counts both directions):")
    out.keep("4a.cerliponase_alfa.treats_links_by_disease", treats)
    out.value("4a.cerliponase_alfa.diseases_with_a_treats_link", len({t["disease_id"] for t in treats}))
    out.value("4a.cerliponase_alfa.of_the_13_ncls_with_a_treats_link", sorted(
        (t["our_label"] for t in treats if t["our_label"] in NCL), key=list(NCL).index))

    # ---- (b) cycloserine as a known positive for Gaucher disease
    cycloserine = drug(con, "Cycloserine")
    positives = q(con, """WITH mine AS (SELECT source, target, y FROM training WHERE source = ? AND y = 1),
                               node_names AS (SELECT id, name FROM kg_nodes WHERE id IN (SELECT target FROM mine))
                          SELECT t.source AS drug_id, t.target AS disease_id, coalesce(d.name, n.name) AS disease_name, t.y,
                                 coalesce(d.name, n.name) ILIKE '%gaucher%' AS is_a_gaucher_term
                          FROM mine t LEFT JOIN diseases d ON d.id = t.target LEFT JOIN node_names n ON n.id = t.target
                          ORDER BY is_a_gaucher_term DESC, t.target""", [cycloserine["scores_id"]])
    out.table(positives, ["drug_id", "disease_id", "disease_name", "y", "is_a_gaucher_term"],
              "(b) Every known positive of cycloserine (drug list %(ec_id)s, the scores call it %(scores_id)s):" % cycloserine)
    out.keep("4b.cycloserine.known_positives", positives)
    gaucher = [r for r in positives if r["is_a_gaucher_term"]]
    out.value("4b.cycloserine.known_positive_for_gaucher_terms", len(gaucher))
    out.value("4b.cycloserine.gaucher_terms", [r["disease_id"] for r in gaucher])
    out.value("4b.cycloserine.known_positive_for_gaucher_type_1", any(r["disease_id"] == DISEASE["Gaucher_type_1"] for r in gaucher))
    out.value("4b.gaucher_terms_in_disease_list", q(con, "SELECT count(*) AS n FROM diseases WHERE name ILIKE '%gaucher%'")[0]["n"])
    out.say("  The scores file has no column that says where a label came from.")

    # ---- (c) agalsidase alfa and agalsidase beta in the drug list
    entries = q(con, """SELECT l.id, l.name, l.translator_id, l.drugbank_id, l.synonyms, l.aggregated_with, l.approved_usa,
                               l.deleted, l.deleted_reason, l.new_id, d.source AS scores_id
                        FROM drugs l LEFT JOIN drug_ids d ON d.ec_id = l.id
                        WHERE l.name ILIKE '%agalsidase%' OR array_to_string(l.synonyms, '|') ILIKE '%agalsidase%'
                           OR array_to_string(l.aggregated_with, '|') ILIKE '%agalsidase%'""")
    out.say("\n(c) Drug-list entries whose name, synonyms or aggregated_with mention agalsidase:")
    for entry in entries:
        for column, found in entry.items():
            out.say("    %-18s %s" % (column, found))
    out.keep("4c.agalsidase.drug_list_entries", entries)
    out.value("4c.drug_list.entries_mentioning_agalsidase", len(entries))
    out.value("4c.drug_list.entries_named_agalsidase_beta", sum(1 for e in entries if e["name"].lower() == "agalsidase beta"))
    out.value("4c.drug_list.entry_with_both.id", entries[0]["id"] if len(entries) == 1 else None)
    out.value("4c.drug_list.entry_with_both.name", entries[0]["name"] if len(entries) == 1 else None)
    out.value("4c.drug_list.entry_with_both.synonyms", entries[0]["synonyms"] if len(entries) == 1 else None)
    out.value("4c.drug_list.entry_with_both.aggregated_with", entries[0]["aggregated_with"] if len(entries) == 1 else None)
    out.value("4c.drug_list.entry_with_both.approved_usa", entries[0]["approved_usa"] if len(entries) == 1 else None)
    listed = q(con, "SELECT * FROM indications WHERE drug_name ILIKE '%agalsidase%' OR ec_id IN (SELECT id FROM drugs WHERE name ILIKE '%agalsidase%')")
    out.table(listed, ["__index_level_0__", "ec_id", "translator_id", "drugbank_id", "drug_name", "target", "disease_name", "on_label", "off_label"],
              "  Its rows in the indications list (note the drug name used there):")
    out.keep("4c.agalsidase.indications_rows", listed)
    out.value("4c.indications_list.drug_names_for_that_entry", sorted({r["drug_name"] for r in listed}))

    # ---- (d) indications-list rows of two enzyme treatments
    out.say("\n(d) Indications-list rows of olipudase alfa and pegunigalsidase alfa, beside the diseases that")
    out.say("    Every Cure's graph says each drug treats (links whose primary source is DrugCentral).")
    suspects = []
    for name in ("Olipudase alfa", "Pegunigalsidase alfa"):
        entry = drug(con, name)
        key = "4d." + name.lower().replace(" ", "_")
        rows = q(con, "SELECT * FROM indications WHERE ec_id = ? OR lower(drug_name) = lower(?) ORDER BY __index_level_0__", [entry["ec_id"], name])
        treated = [e for e in links_touching(con, [entry["scores_id"]])
                   if e["subject"] == entry["scores_id"] and e["primary_knowledge_source"] == "infores:drugcentral"
                   and e["predicate"] in ("biolink:treats", "biolink:applied_to_treat")]
        treated_ids = sorted({e["object"] for e in treated})
        for row in rows:
            row["graph_drugcentral_treats"] = ["%s %s" % (e["object"], e["object_name"]) for e in treated]
            row["disease_is_one_the_graph_says_it_treats"] = row["target"] in treated_ids
            if not row["disease_is_one_the_graph_says_it_treats"]:
                suspects.append(row["target"])
        out.table(rows, ["__index_level_0__", "ec_id", "translator_id", "drugbank_id", "drug_name", "target", "disease_name", "on_label", "off_label",
                         "disease_is_one_the_graph_says_it_treats"], "  %s (%s, the scores call it %s):" % (name, entry["ec_id"], entry["scores_id"]))
        out.table(treated, EDGE_COLUMNS[:7], "  The graph's DrugCentral treatment links for it:", widest=48)
        out.keep(key + ".indications_rows", rows)
        out.keep(key + ".graph_drugcentral_treatment_links", treated)
        out.value(key + ".indications_rows", len(rows))
        out.value(key + ".listed_diseases", [r["disease_name"] for r in rows])
        out.value(key + ".rows_whose_disease_the_graph_does_not_say_it_treats", sum(1 for r in rows if not r["disease_is_one_the_graph_says_it_treats"]))
        out.value(key + ".graph_says_it_treats", sorted({e["object_name"] for e in treated}))
        id_table(con, "treated_diseases", treated_ids)
        how_ranked = q(con, """SELECT s.target AS disease_id, d.name AS disease_name, s.rank_drug, s.ec_indications_list_on_label AS on_label_flag
                               FROM scores s LEFT JOIN diseases d ON d.id = s.target
                               WHERE s.source_ec_id = ? AND (s.ec_indications_list OR s.target IN (SELECT id FROM treated_diseases))
                               ORDER BY s.rank_drug""", [entry["ec_id"]])
        out.table(how_ranked, ["disease_id", "disease_name", "rank_drug", "on_label_flag"], "  How the scores file treats these pairs:")
        out.keep(key + ".scores_rows", how_ranked)
    shared = q(con, "SELECT * FROM indications WHERE target IN (%s) ORDER BY target, __index_level_0__" % ", ".join("?" for _ in suspects), suspects) if suspects else []
    out.table(shared, ["__index_level_0__", "ec_id", "drug_name", "target", "disease_name", "on_label", "off_label"],
              "  Every indications-list row with one of those two diseases (other rows that may share the fault):")
    out.keep("4d.rows_sharing_the_suspect_diseases", shared)
    out.value("4d.rows_sharing_the_suspect_diseases", len(shared))
    out.compare()


# ----------------------------------------------------------------------------
# Finding 5
# ----------------------------------------------------------------------------

def finding_5_levacetylleucine_in_graph(con, out):
    """
    What does the graph hold about levacetylleucine, approved for Niemann-Pick disease type C?

    Finds its node or nodes (by the ID the scores use, by name and synonym, by DrugBank ID),
    lists every link of each, and says whether any link joins it to the type C or type C1
    disease node. Arimoclomol and miglustat are shown for contrast.
    Columns: kg-nodes id, name, equivalent_identifiers; kg-edges subject, predicate, object,
    primary_knowledge_source, upstream_data_source, publications.
    """
    out.heading("PART 5. Levacetylleucine in the graph")
    prepare_scores(con)
    diseases = {"Niemann_Pick_C": DISEASE["Niemann_Pick_C"], "Niemann_Pick_C1": DISEASE["Niemann_Pick_C1"]}
    summary = []
    for name in ("Levacetylleucine", "Arimoclomol", "Miglustat"):
        entry = drug(con, name)
        nodes = graph_nodes_for_drug(con, entry)
        links = links_touching(con, [n["id"] for n in nodes])
        key = "5." + name.lower()
        out.value(key + ".nodes", len(nodes))
        out.keep(key + ".nodes", nodes)
        if name == "Levacetylleucine":
            out.table(nodes, ["id", "name", "category", "upstream_data_source", "equivalent_ids", "the_node_scored", "has_the_drugbank_id"],
                      "Graph nodes for levacetylleucine (drug list %(ec_id)s, DrugBank %(drugbank_id)s, synonyms %(synonyms)s):" % entry)
        for node in nodes:
            own = [e for e in links if node["id"] in (e["subject"], e["object"])]
            line = {"drug": name, "node": node["id"], "node_name": node["name"], "the_node_scored": node["the_node_scored"], "links": len(own)}
            for label, disease_id in diseases.items():
                joined = between(own, [node["id"]], [disease_id])
                line["links_to_" + label] = len(joined)
                line["how_" + label] = sorted({"%s (%s)" % (e["predicate"].replace("biolink:", ""), e["primary_knowledge_source"].replace("infores:", "")) for e in joined})
                out.keep("%s.%s.links_to_%s" % (key, node["id"], label), joined)
            summary.append(line)
            role = "scored_node" if node["the_node_scored"] else "other_node." + node["id"]
            out.value("%s.%s.links" % (key, role), len(own))
            for label in diseases:
                out.value("%s.%s.links_to_%s" % (key, role, label), line["links_to_" + label])
            if name == "Levacetylleucine":
                out.table(own, EDGE_COLUMNS[:7] + ["publications"], "\nEvery link of node %s (%s):" % (node["id"], node["name"]), widest=44)
                out.keep("%s.%s.all_links" % (key, node["id"]), own)
    out.table(summary, ["drug", "node", "node_name", "the_node_scored", "links", "links_to_Niemann_Pick_C", "how_Niemann_Pick_C",
                        "links_to_Niemann_Pick_C1", "how_Niemann_Pick_C1"],
              "\nLinks to Niemann-Pick disease type C (%s) and type C1 (%s), per drug node:" % tuple(diseases.values()), widest=90)
    out.keep("5.summary", summary)
    out.compare()


# ----------------------------------------------------------------------------
# Finding 6
# ----------------------------------------------------------------------------

def finding_6_newest_literature(con, out):
    """
    How recent is the literature the graph cites around these diseases?

    For every link touching each of the 13 NCL disease nodes and the CLN3 gene node, reads
    the publications field and reports the highest PubMed ID (entries written "PMID:<number>").
    PubMed numbers papers in the order it adds them, so the highest number is the newest
    paper cited. The field also holds PubMed Central IDs ("PMC:<number>"); their highest is
    shown too, without being compared. Nothing is looked up on the web.
    Columns: kg-edges subject, object, publications.
    """
    out.heading("PART 6. The newest paper cited around each NCL node")
    nodes = dict(NCL, CLN3_gene=CLN3_GENE)
    pull_links(con, "ncl_links", list(nodes.values()))
    counts = {r["node"]: r for r in q(con, """
        SELECT w.id AS node, count(*) AS links, count(*) FILTER (WHERE len(e.publications) > 0) AS links_citing_a_paper
        FROM wanted_nodes w JOIN ncl_links e ON e.subject = w.id OR e.object = w.id GROUP BY w.id""")}
    newest = {r["node"]: r for r in q(con, """
        SELECT node, max(try_cast(substr(p, 6) AS BIGINT)) FILTER (WHERE p LIKE 'PMID:%') AS highest_pmid,
               count(DISTINCT p) FILTER (WHERE p LIKE 'PMID:%') AS distinct_pmids,
               max(try_cast(substr(p, 5) AS BIGINT)) FILTER (WHERE p LIKE 'PMC:%') AS highest_pmc_number
        FROM (SELECT w.id AS node, unnest(e.publications) AS p
              FROM wanted_nodes w JOIN ncl_links e ON e.subject = w.id OR e.object = w.id)
        GROUP BY node""")}
    lines = []
    for label, node in nodes.items():
        line = {"label": label, "node": node, "links": counts.get(node, {}).get("links", 0),
                "links_citing_a_paper": counts.get(node, {}).get("links_citing_a_paper", 0),
                "distinct_pmids": newest.get(node, {}).get("distinct_pmids", 0),
                "highest_pmid": newest.get(node, {}).get("highest_pmid"),
                "highest_pmc_number": newest.get(node, {}).get("highest_pmc_number")}
        if line["highest_pmid"]:
            carrier = q(con, """SELECT subject, predicate, object, primary_knowledge_source FROM ncl_links
                                WHERE (subject = ? OR object = ?) AND list_contains(publications, ?) ORDER BY 1, 2, 3""",
                        [node, node, "PMID:%d" % line["highest_pmid"]])
            line["on_the_link"] = "%s %s %s (%s)" % (carrier[0]["subject"], carrier[0]["predicate"].replace("biolink:", ""),
                                                      carrier[0]["object"], carrier[0]["primary_knowledge_source"].replace("infores:", ""))
            line["links_with_it"] = len(carrier)
        lines.append(line)
        out.value("6.%s.links" % label, line["links"])
        out.value("6.%s.highest_pmid" % label, line["highest_pmid"])
    out.table(lines, ["label", "node", "links", "links_citing_a_paper", "distinct_pmids", "highest_pmid", "highest_pmc_number", "on_the_link"],
              "Per node (a link from a node to itself is counted once):", widest=80)
    out.keep("6.per_node", lines)
    overall = max(lines, key=lambda l: l["highest_pmid"] or 0)
    out.value("6.highest_pmid_over_the_14_nodes", overall["highest_pmid"])
    out.value("6.node_with_the_highest_pmid", overall["label"])
    out.compare()


FINDINGS = {
    1: finding_1_training_examples,
    2: finding_2_approved_treatments_not_taught,
    3: finding_3_ncl_rankings_alike,
    4: finding_4_records_that_look_wrong,
    5: finding_5_levacetylleucine_in_graph,
    6: finding_6_newest_literature,
}


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def plain(value):
    """Make a value safe for JSON (sets and tuples become lists)."""
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [plain(v) for v in value]
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    return value


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(description="Recompute six findings from Every Cure's published files.")
    parser.add_argument("--cache", default="./everycure-cache", help="folder for the downloaded files (default ./everycure-cache)")
    parser.add_argument("--skip-download", action="store_true", help="use the files already in the cache; do not contact Hugging Face")
    parser.add_argument("--only", type=int, choices=sorted(FINDINGS), help="run one part (1 to 6)")
    parser.add_argument("--expected", default=os.path.join(here, "expected.json"), help="the values the study report states")
    parser.add_argument("--out", default=None, help="where to write the results (default results.json beside this script)")
    args = parser.parse_args()
    started = time.time()
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    with open(args.expected) as handle:
        expected_file = json.load(handle)
    expected = expected_file["values"]
    out = Report(expected)

    out.heading("FILES")
    manifest = fetch_all(args.cache, args.skip_download)
    files_checked = files_as_recorded = 0
    for name, info in manifest.items():
        for entry in info["files"]:
            files_checked += 1
            files_as_recorded += expected_file.get("files", {}).get("%s/%s" % (name, entry["path"])) == entry["sha256"]
    out.say("  %d files in all; %d have the sha256 recorded in expected.json." % (files_checked, files_as_recorded))

    con = open_database(args.cache)
    wanted = [args.only] if args.only else sorted(FINDINGS)
    for number in wanted:
        FINDINGS[number](con, out)

    # Values the study report states that this run did not compute (only on a full run).
    not_computed = [] if args.only else sorted(k for k in expected if k not in out.values)
    statuses = [c["status"] for c in out.comparison.values()]
    differs = sorted(k for k, c in out.comparison.items() if c["status"] == "DIFFERS")
    summary = {"match": statuses.count("MATCH"), "differs": len(differs), "new": statuses.count("NEW"),
               "reported_but_not_computed": len(not_computed), "files_checked": files_checked,
               "files_with_recorded_sha256": files_as_recorded}

    out.heading("SUMMARY")
    out.say("  Values that match the study report:   %d" % summary["match"])
    out.say("  Values that differ:                   %d" % summary["differs"])
    out.say("  Values the study report does not state (new): %d" % summary["new"])
    for key in differs:
        note = expected[key].get("note")
        out.say("  DIFFERS  %s: found %s, reported %s%s" % (key, show(out.values[key]), show(expected[key]["expected"]), ("  [" + note + "]") if note else ""))
    for key in not_computed:
        out.say("  NOT COMPUTED  %s" % key)
    if files_as_recorded != files_checked:
        out.say("  %d files do not have the sha256 recorded in expected.json." % (files_checked - files_as_recorded))
    seconds = round(time.time() - started, 1)
    out.say("  Run time: %.0f s" % seconds)

    with open(os.path.abspath(__file__), "rb") as handle:
        script_sha256 = hashlib.sha256(handle.read()).hexdigest()
    results = {
        "about": "Output of check_everycure_files.py: values recomputed from Every Cure's published files.",
        "run": {"started": started_at, "seconds": seconds, "findings_run": wanted, "skip_download": args.skip_download,
                "script_sha256": script_sha256, "python": platform.python_version(), "duckdb": duckdb.__version__,
                "platform": platform.platform()},
        "files": manifest,
        "summary": summary,
        "differs": differs,
        "reported_but_not_computed": not_computed,
        "comparison": out.comparison,
        "records": out.records,
    }
    target = args.out or os.path.join(here, "results.json" if not args.only else "results.only-%d.json" % args.only)
    with open(target, "w") as handle:
        json.dump(plain(results), handle, indent=1, default=str)
        handle.write("\n")
    out.say("  Results written to %s" % target)
    sys.exit(1 if differs or not_computed or files_as_recorded != files_checked else 0)


if __name__ == "__main__":
    main()
