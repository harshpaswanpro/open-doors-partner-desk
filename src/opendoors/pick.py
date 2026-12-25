"""Ways to choose partners, and a check on past years of which way worked."""
from __future__ import annotations

from collections.abc import Callable
from statistics import mean

from .shops import Counts, back, steady

RULES = {"biggest": "Biggest of each kind", "gained": "Gained the most shops", "fastest": "Fastest growing", "random": "Any five kinds, average"}


def field(c: Counts, who: dict[str, dict], month: str, cfg: dict) -> list[dict]:
    """Every open partner with enough shops in this month."""
    out = []
    for n, r in who.items():
        now = steady(c, n, month, cfg["smooth"])
        if r["relation"] == "open" and now is not None and now >= cfg["min_shops"]:
            out.append({"name": n, "kind": r["kind"], "now": now, "before": steady(c, n, back(month, 12), cfg["smooth"])})
    return out


def choose(rows: list[dict], key: Callable[[dict], float], cfg: dict) -> list[dict]:
    out, kinds = [], set()
    for x in sorted(rows, key=lambda x: (-key(x), x["name"])):
        if cfg["one_per_kind"] and x["kind"] in kinds:
            continue
        out.append(x)
        kinds.add(x["kind"])
        if len(out) == cfg["meetings"]:
            break
    return out


def shortlist(c: Counts, who: dict[str, dict], month: str, cfg: dict) -> list[dict]:
    return choose(field(c, who, month, cfg), lambda x: x["now"], cfg)


def test_year(c: Counts, who: dict[str, dict], month: str, cfg: dict) -> dict:
    """Choose with what was known that month, then count the shops each choice had a year later."""
    then = back(month, -12)
    rows = [x | {"later": steady(c, x["name"], then, cfg["smooth"])} for x in field(c, who, month, cfg) if x["before"]]
    rows = [x for x in rows if x["later"] is not None]
    picks = {
        "biggest": choose(rows, lambda x: x["now"], cfg),
        "gained": choose(rows, lambda x: x["now"] - x["before"], cfg),
        "fastest": choose(rows, lambda x: x["now"] / x["before"], cfg),
    }
    kinds: dict[str, list[float]] = {}
    for x in rows:
        kinds.setdefault(x["kind"], []).append(x["later"])
    total = lambda v: round(sum(x["later"] for x in v))  # noqa: E731
    return {
        "from": month, "to": then, "partners": len(rows),
        "later": {k: total(v) for k, v in picks.items()} | {"random": round(cfg["meetings"] * mean(mean(v) for v in kinds.values()))},
        "best": total(choose(rows, lambda x: x["later"], cfg)),
        "picked": {k: [x["name"] for x in v] for k, v in picks.items()},
    }