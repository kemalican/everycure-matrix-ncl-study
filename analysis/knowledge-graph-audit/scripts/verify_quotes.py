#!/usr/bin/env python3
"""The mechanical quote check for the curated CLN3 edge set: every quote must occur word for word in its source.

read_text(path): the plain text of a saved full text, abstract, registry record or supplementary table. XML, HTML
    and PDF are read with the project's reader (scripts/read_fulltext.py); for a PDF the reader's text
    (pdftotext -layout, which interleaves the two columns of a journal page) is followed by the same PDF read in
    reading order (pdftotext without -layout), so a sentence that runs through one column is found in at least one
    of the two; .md and .txt are read as they are; a registry JSON record is flattened to its text fields; an .xlsx
    table is flattened to one line per row, sheet name first, cells separated by tabs (a quote of a table row is
    written with spaces for the tabs).
find_quote(quote, text): True when the quote occurs in the text verbatim, after both are folded the same way:
    all whitespace removed, Markdown emphasis markers (_ and *) removed, Unicode dashes and minus signs to '-',
    curly quotes to straight ones, soft hyphens and zero-width characters removed, NFKC normalization, and the
    private-use symbols that some publishers' PDF fonts use for ordinary characters mapped back (LEGACY below).
    Every other character must match, in order.

Usage: python3 verify_quotes.py <text file> "<quote>"     (prints FOUND or NOT FOUND)
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
READER = os.path.join(ROOT, "scripts", "read_fulltext.py")
DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−﹣－"), "-")
QUOTES = {ord("‘"): "'", ord("’"): "'", ord("“"): '"', ord("”"): '"', ord("′"): "'"}
DROP = dict.fromkeys(map(ord, "­​‌‍﻿_*"), None)
# Symbols that old Wiley and Elsevier PDF fonts (Annals of Neurology 2002, BBRC 2013) use for ordinary characters,
# as they come out of pdftotext. Mapped after NFKC; applied to the quote and the text alike. U+242E is the
# micro/mu sign, U+2B0D and U+2B0E are < and >, U+2AFE is the plus-or-minus sign, U+2AF9 is + and U+2AFA is the minus.
LEGACY = {0x242E: "\u03bc", 0x2B0D: "<", 0x2B0E: ">", 0x2AFE: "\u00b1", 0x2AF9: "+", 0x2AFA: "-"}


def fold(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(DASHES).translate(QUOTES).translate(DROP).translate(LEGACY)
    s = s.replace("∆", "Δ")  # increment sign used for Delta in some texts
    return re.sub(r"\s+", "", s)


def _strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)
    elif isinstance(x, str):
        yield x


def read_text(path):
    if not path or not os.path.exists(path):
        return ""
    ext = path.rsplit(".", 1)[-1].lower()
    if ext in ("md", "txt"):
        return open(path, encoding="utf-8", errors="replace").read()
    if ext == "json":
        return "\n".join(_strings(json.load(open(path))))
    if ext == "xlsx":
        return _xlsx_text(path)
    out = subprocess.run([sys.executable, READER, path], capture_output=True, text=True, cwd=ROOT).stdout
    if ext == "pdf":  # reading order as a second copy of the text (the reader's -layout copy interleaves columns)
        try:
            out += "\n" + subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, timeout=300).stdout
        except (OSError, subprocess.SubprocessError):
            pass
    return out


def _xlsx_text(path):
    """One line per row of every sheet: sheet name, then the cells separated by tabs (None as an empty cell)."""
    try:
        import openpyxl
    except ImportError:
        return ""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    lines = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            lines.append("\t".join([ws.title] + ["" if c is None else str(c) for c in row]))
    return "\n".join(lines)


def find_quote(quote, text):
    q = fold(quote)
    return bool(q) and q in fold(text)


if __name__ == "__main__":
    t = read_text(sys.argv[1])
    print("FOUND" if find_quote(sys.argv[2], t) else "NOT FOUND")
