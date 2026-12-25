"""One picture for the README."""
from __future__ import annotations

from pathlib import Path

from .pick import RULES


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = sorted(RULES, key=lambda k: s["totals"][k])
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    ax.barh(range(len(rows)), [s["totals"][k] for k in rows], height=0.6, color=["#0b6e5f" if k == "biggest" else "#c3cfcc" for k in rows])
    for i, k in enumerate(rows):
        ax.text(s["totals"][k] + 700, i, f"{s['totals'][k]:,}", va="center", fontsize=11, color="#12312c")
    ax.axvline(s["totals"]["best"], color="#12312c", lw=1, ls=(0, (3, 3)), ymax=0.93)
    ax.text(s["totals"]["best"] + 700, len(rows) - 0.42, "best possible", fontsize=9, color="#4d6963", va="bottom")
    ax.set_xlim(0, s["totals"]["best"] * 1.16)
    ax.set_yticks(range(len(rows)), [RULES[k] for k in rows], fontsize=11, color="#12312c")
    ax.set_title("Biggest of each kind beats chasing growth", loc="left", fontsize=13.5, fontweight="bold", color="#12312c", pad=26)
    ax.text(0, 1.05, "Shop sites the five chosen partners had a year later, three yearly tests added up", transform=ax.transAxes, fontsize=9.5, color="#4d6963")
    ax.set_xticks([])
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)