"""Work everything out once and write the results, the chart, the page and the pipeline workbook."""
from __future__ import annotations

import json
from importlib import resources
from pathlib import Path

import yaml

from . import deal, pick, shops


def load(root: Path) -> dict:
    return yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))


def read(root: Path) -> tuple[dict, dict, dict]:
    return load(root), shops.partners(root / "data/partners.csv"), shops.counts(root / "data/shops.csv")


def one(name: str, row: dict, c: shops.Counts, cfg: dict) -> dict:
    last, k = cfg["last_month"], cfg["smooth"]
    now, world = shops.steady(c, name, last, k), shops.steady(c, name, last, k, "world")
    warn = shops.warning(c, name, last, cfg["break_fall"], cfg["break_rise"])
    before = shops.steady(c, name, shops.back(last, 12), k)
    out = {"name": name, "kind": row["kind"], "relation": row["relation"], "shops": now, "big": shops.steady(c, name, last, k, "india_big"),
           "india_share": round(min(1.0, now / world), 4) if world else None, "year_ago": before, "warning": warn}
    if row["relation"] == "open":
        w = deal.walk_away(now, cfg["deal"])
        out |= {"offer": row["offer"], "ask": row["ask"], "walk_away": None if w is None else round(w, 4),
                "deal": {a: round(b, 1) for a, b in deal.terms(now, cfg["deal"]).items()}}
    return out


def summary(root: Path) -> dict:
    cfg, who, c = read(root)
    last = cfg["last_month"]
    everyone = [one(n, r, c, cfg) for n, r in who.items() if last in c.get(n, {})]
    by = {x["name"]: x for x in everyone}
    tests = [pick.test_year(c, who, m, cfg) for m in cfg["test_from"]]
    giants = [x["name"] for x in sorted(everyone, key=lambda x: -x["shops"]) if x["relation"] == "open"][:2]
    small = [pick.test_year(c, {n: r for n, r in who.items() if n not in giants}, m, cfg) for m in cfg["test_from"]]
    open_ones = [n for n, r in who.items() if r["relation"] == "open"]
    broken: dict[str, int] = {}
    for n in open_ones:
        for b in shops.breaks(c, n, cfg["break_fall"], cfg["break_rise"]):
            if b["now"] < b["was"]:
                broken[b["month"]] = broken.get(b["month"], 0) + 1
    worst = max(sorted(broken), key=lambda m: broken[m])
    return {
        "last_month": last, "tools": len(who) - 1, "open": len(open_ones), "rivals": sum(r["relation"] == "rival" for r in who.values()),
        "shortlist": [x["name"] for x in pick.shortlist(c, who, last, cfg)],
        "partners": sorted(everyone, key=lambda x: (-x["shops"], x["name"])),
        "tests": tests,
        "totals": {k: sum(t["later"][k] for t in tests) for k in pick.RULES} | {"best": sum(t["best"] for t in tests)},
        "without": {"names": giants} | {k: sum(t["later"][k] for t in small) for k in pick.RULES} | {"best": sum(t["best"] for t in small)},
        "bad_month": {"month": worst, "fell": broken[worst], "of": sum(worst in c[n] for n in open_ones)},
        "self": by["BiteSpeed"], "fewest_shops": round(deal.fewest_shops(cfg["deal"]), 1), "deal": cfg["deal"],
    }


def page(root: Path, s: dict) -> str:
    cfg, who, c = read(root)
    html = resources.files("opendoors").joinpath("site.html").read_text(encoding="utf8")
    if "/*DATA*/null" not in html:
        raise ValueError("the page has no place for the data")
    months = [m for m in sorted(c["Shopify"]) if cfg["first_month"] <= m <= cfg["last_month"]]
    lines = {n: [shops.steady(c, n, m, cfg["smooth"]) if m in c[n] else None for m in months] for n in who if n in c}
    return html.replace("/*DATA*/null", json.dumps({"s": s, "months": months, "lines": lines}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def write(root: Path) -> dict:
    from . import chart, tracker
    s = summary(root)
    for d in ("reports", "docs", "assets", "playbook"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports/summary.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    (root / "docs/index.html").write_text(page(root, s), encoding="utf8", newline="\n")
    chart.draw(s, root / "assets/picks.png")
    tracker.write(s, root / "playbook/partner_pipeline.xlsx")
    return s