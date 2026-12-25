"""Load the partner list and the monthly counts, smooth them, and flag months the detector got wrong."""
from __future__ import annotations

import csv
from pathlib import Path
from statistics import median

RELATIONS = {"open", "both", "rival", "self", "base"}
Counts = dict[str, dict[str, dict[str, int]]]


def partners(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    names = [r["name"] for r in rows]
    if len(set(names)) != len(names):
        raise ValueError("a partner is listed twice")
    for r in rows:
        if r["relation"] not in RELATIONS:
            raise ValueError(f"{r['name']}: unknown relation {r['relation']!r}")
        if r["relation"] == "open" and not (r["offer"] and r["ask"]):
            raise ValueError(f"{r['name']}: an open partner needs an offer and a question")
    return {r["name"]: r for r in rows}


def counts(path: Path) -> Counts:
    out: Counts = {}
    with open(path, encoding="utf8", newline="") as fh:
        for r in csv.DictReader(fh):
            v = {k: int(r[k]) for k in ("india", "india_big", "world")}
            # the two lists are gathered separately, so the world list can miss a handful of Indian sites
            if min(v.values()) < 0 or v["india_big"] > v["india"] or v["india"] > v["world"] * 1.1 + 10:
                raise ValueError(f"{r['name']} {r['month']}: the counts do not add up")
            out.setdefault(r["name"], {})[r["month"]] = v
    return out


def back(month: str, n: int) -> str:
    y, m = map(int, month.split("-"))
    y, m = divmod(y * 12 + m - 1 - n, 12)
    return f"{y}-{m + 1:02d}"


def steady(c: Counts, name: str, month: str, smooth: int, look: str = "india") -> float | None:
    """The middle value of the last few months, so one bad crawl cannot decide anything."""
    v = [c[name][m][look] for m in (back(month, i) for i in range(smooth)) if m in c.get(name, {})]
    return median(v) if v else None


def breaks(c: Counts, name: str, fall: float, rise: float, floor: int = 40) -> list[dict]:
    """Months where a count jumped or dropped too fast to be shops changing their minds."""
    out, h = [], c[name]
    for m in sorted(h):
        was = h.get(back(m, 2), {}).get("india", 0)
        if was >= floor and not 1 - fall <= h[m]["india"] / was <= 1 + rise:
            out.append({"month": m, "was": was, "now": h[m]["india"]})
    return out


def warning(c: Counts, name: str, last: str, fall: float, rise: float) -> dict | None:
    """The latest break in the past year, unless every tool broke in the same month."""
    recent = [b for b in breaks(c, name, fall, rise) if b["month"] > back(last, 12)]
    return recent[-1] if recent else None