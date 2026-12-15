#!/usr/bin/env python3
"""Draw the figures of the front page from the repository's own result files.

  python3 figures/make_figures.py        (needs matplotlib)

Inputs: reproduce/results.json (values recomputed from Every Cure's files by
reproduce/check_everycure_files.py) and the graph-gap table (data/graph-gaps/gap_facts.csv).
Nothing is simulated or smoothed: every bar is a count or a correlation read from those files.
"""
import collections
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "reproduce", "results.json")
GAPS = next(p for p in (os.path.join(HERE, "..", "data", "graph-gaps", "gap_facts.csv"),
                        os.path.join(HERE, "..", "..", "knowledge-graph-audit", "out", "gap_facts.csv"))
            if os.path.isfile(p))
BLUE, ORANGE = "#257de0", "#f47230"          # two categorical slots, checked for color-blind separation
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID, "figure.dpi": 200})


def base(fig_w, fig_h, title, subtitle):
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.text(0.02, 0.975, title, fontsize=13.5, fontweight="bold", va="top", ha="left")
    fig.text(0.02, 0.975 - 0.42 / fig_h, subtitle, fontsize=10, color=MUTED, va="top", ha="left")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    return fig, ax


def save(fig, name, note):
    fig.text(0.02, 0.015, note, fontsize=8, color=MUTED, va="bottom", ha="left")
    fig.savefig(os.path.join(HERE, name), facecolor="white")
    plt.close(fig)
    print(name)


def similarity(c):
    rows = [("The other Batten diseases (78 pairs)", c["3.ncl.median"]["found"]),
            ("Dravet syndrome (a childhood epilepsy)", c["3.ncl_vs.Dravet.median_spearman"]["found"]),
            ("Niemann-Pick disease type C1 (lysosomal, brain)", c["3.ncl_vs.Niemann_Pick_C1.median_spearman"]["found"]),
            ("Pompe disease (lysosomal, muscle)", c["3.ncl_vs.Pompe.median_spearman"]["found"]),
            ("Fabry disease (lysosomal, body)", c["3.ncl_vs.Fabry.median_spearman"]["found"]),
            ("Asthma", c["3.ncl_vs.asthma.median_spearman"]["found"]),
            ("Gaucher disease type 1 (lysosomal, body)", c["3.ncl_vs.Gaucher_type_1.median_spearman"]["found"]),
            ("Epilepsy (the general term)", c["3.ncl_vs.epilepsy.median_spearman"]["found"])]
    fig, ax = base(9.2, 4.6, "The 13 Batten rankings resemble Dravet syndrome's as much as each other's",
                   "How alike two diseases' rankings of the same 1,748 drugs are: 1 means the same order, 0 means unrelated.\n"
                   "Each bar is the middle value over the 13 Batten diseases.")
    y = range(len(rows))[::-1]
    ax.barh(list(y), [v for _, v in rows], height=0.56, color=BLUE)
    for yi, (label, v) in zip(y, rows):
        ax.text(v + 0.012, yi, f"{v:.2f}", va="center", fontsize=10.5)
    ax.set_yticks(list(y), [r[0] for r in rows])
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Rank correlation (Spearman)")
    fig.subplots_adjust(left=0.44, right=0.97, top=0.76, bottom=0.17)
    save(fig, "ranking-similarity.png", "Source: Every Cure matrix-scores, release of 9 Nov 2026; recomputed by reproduce/check_everycure_files.py (reproduce check, part 3).")


def approved_not_taught(c, r):
    """The point first: cerliponase alfa, and approved lysosomal treatments as a group, rank far below the
    yardstick, which is all approved pairs that are not training examples (most of which rank high)."""
    import statistics
    hist = r["records"]["2c.on_label_not_taught.rank_histogram"]
    n = sum(b["pairs"] for b in hist)
    median_all = c["2c.on_label_not_taught.rank.median"]["found"]
    cer = c["2c.on_label_not_taught.at_or_worse_than.cerliponase_alfa_CLN2.share"]["found"]
    lyso = [x for x in r["records"]["2c.lysosomal_on_label_pairs"] if x["status"] == "ranked, not a training example"]
    ranks = sorted(x["rank_drug"] for x in lyso)
    median_lyso = statistics.median(ranks)

    fig = plt.figure(figsize=(9.2, 6.0))
    fig.text(0.02, 0.975, f"Most approved treatments the model was not trained on rank high;\n"
                          f"cerliponase alfa for CLN2 ranks below {1 - cer:.0%} of them",
             fontsize=13.5, fontweight="bold", va="top", ha="left", linespacing=1.3)
    fig.text(0.02, 0.865,
             f"Top: all {n:,} drug-disease pairs, for every disease Every Cure scores, that it lists as approved and\n"
             f"that are not training examples. Bottom: the {len(ranks)} of them that treat a lysosomal disease, one dot each.",
             fontsize=10, color=MUTED, va="top", ha="left")
    top_ax = fig.add_axes([0.08, 0.42, 0.89, 0.30])
    strip = fig.add_axes([0.08, 0.12, 0.89, 0.17], sharex=top_ax)
    for a in (top_ax, strip):
        for side in ("top", "right", "left"):
            a.spines[side].set_visible(False)
        a.tick_params(length=0)

    top_ax.bar([b["from"] + 49.5 for b in hist], [b["pairs"] for b in hist], width=92, color=BLUE)
    peak = max(b["pairs"] for b in hist)
    top_ax.axvline(median_all, color=INK, linewidth=1.2, linestyle=(0, (4, 3)))
    top_ax.text(median_all + 20, peak * 0.92, f"Half rank in the top {median_all:,.0f}", fontsize=10, va="top")
    top_ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    top_ax.set_axisbelow(True)
    top_ax.set_ylabel("Pairs per bar")
    top_ax.tick_params(labelbottom=False)
    top_ax.set_title(f"All {n:,} approved pairs, across all diseases", loc="left", fontsize=11, color=BLUE, fontweight="bold", pad=8)

    # 19 dots; a dot closer than 40 ranks to the one before it moves up a row, so none hides another
    rows, last = [], {}
    for x in ranks:
        row = 0
        while row in last and x - last[row] < 25:
            row += 1
        last[row] = x
        rows.append(row)
    named = {}
    for drug in ("cerliponase", "levacetylleucine"):
        named[drug] = next(v["rank_drug"] for v in lyso if drug in v["drug_name"].lower())
    edge = [INK if x in named.values() else "white" for x in ranks]
    strip.scatter(ranks, rows, s=52, color=ORANGE, edgecolor=edge, linewidth=1.3, zorder=3)
    strip.axvline(median_lyso, color=INK, linewidth=1.2, linestyle=(0, (4, 3)))
    strip.text(median_lyso - 15, max(rows) + 1.6, f"Middle rank {median_lyso:,.0f}", fontsize=10, ha="right", va="center")
    for drug, label, tx, ty in (("cerliponase", "Cerliponase alfa for CLN2: 1,335", 1290, max(rows) + 1.6),
                                ("levacetylleucine", "Levacetylleucine for Niemann-Pick C: 915", 1110, -2.0)):
        x = named[drug]
        y = rows[ranks.index(x)]
        strip.annotate(label, (x, y), xytext=(tx, ty), fontsize=9.5, va="center", ha="left" if drug == "cerliponase" else "center",
                       arrowprops=dict(arrowstyle="-", color=INK, linewidth=0.8, shrinkA=2, shrinkB=4))
    strip.set_ylim(-2.8, max(rows) + 2.4)
    strip.set_yticks([])
    strip.set_title(f"The {len(ranks)} approved treatments for lysosomal diseases", loc="left", fontsize=11, color=ORANGE,
                    fontweight="bold", pad=8)
    strip.set_xlim(0, 1760)
    strip.set_xticks([1, 250, 500, 750, 1000, 1250, 1500, 1748])
    strip.set_xlabel("Rank within each disease's own list (1 is the model's top suggestion; bars are 100 ranks wide)")
    save(fig, "approved-not-taught-ranks.png", "Source: Every Cure matrix-scores and indications-list; recomputed by reproduce/check_everycure_files.py (reproduce check, part 2).")


def graph_by_year():
    bins = ["to 2009", "2010-2017", "2018-2021", "2022 on"]
    names = ["Published up to 2009", "2010 to 2017", "2018 to 2021", "2022 and later"]
    n = collections.Counter()
    with open(GAPS, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n[(row["year_bin"], row["status"])] += 1
    fig, ax = base(9.2, 3.9, "Every Cure's knowledge graph holds few of these facts, and fewest of the newest",
                   "Facts about the 13 Batten diseases (mostly gene-to-disease links from our gene lists), grouped by the year\n"
                   "of the paper behind each. A fact counts as held if the graph links the two things in any way.")
    y = range(len(bins))[::-1]
    for yi, b in zip(y, bins):
        held, lack = n[(b, "held")], n[(b, "lacking")]
        ax.barh(yi, held, height=0.54, color=BLUE, edgecolor="white", linewidth=2)
        ax.barh(yi, lack, left=held, height=0.54, color=ORANGE, edgecolor="white", linewidth=2)
        ax.text(held / 2, yi, str(held), ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
        ax.text(held + lack / 2, yi, str(lack), ha="center", va="center", color=INK, fontsize=10.5)
        ax.text(held + lack + 1.2, yi, f"{held} of {held + lack} held ({held / (held + lack):.0%})", va="center", fontsize=10, color=MUTED)
    ax.set_yticks(list(y), names)
    ax.set_xlim(0, 96)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Facts")
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)]
    ax.legend(handles, ["In the graph", "Not in the graph"], loc="lower right", frameon=False, fontsize=10, ncols=2,
              bbox_to_anchor=(1.0, 1.0))
    fig.subplots_adjust(left=0.2, right=0.97, top=0.68, bottom=0.2)
    other = n[("year unknown", "held")] + n[("year unknown", "lacking")]
    save(fig, "graph-coverage-by-year.png",
         f"Source: data/graph-gaps/gap_facts.csv (graph release of 9 Nov 2026). Not shown: {other} facts with no dated source and "
         f"{n[('2022 on', 'not_checkable')]} that could not be checked.")


def main():
    r = json.load(open(RESULTS, encoding="utf-8"))
    c = r["comparison"]
    similarity(c)
    graph_by_year()
    try:
        approved_not_taught(c, r)
    except KeyError as e:
        print("approved-not-taught figure skipped: results.json has no", e)


if __name__ == "__main__":
    main()
