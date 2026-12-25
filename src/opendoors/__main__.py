"""opendoors report | shortlist | test | deal | fetch"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import deal, fetch, report
from .pick import RULES


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="opendoors", description="Decide which partners to approach, and on what terms.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("report", help="work everything out and write the page, chart and workbook")
    sub.add_parser("shortlist", help="print the partners to approach first")
    sub.add_parser("test", help="compare ways of choosing on past years")
    f = sub.add_parser("fetch", help="get the newest counts from HTTP Archive")
    f.add_argument("--start", default="2022-08")
    d = sub.add_parser("deal", help="work out terms for one partner")
    d.add_argument("partner")
    d.add_argument("--share", type=float, help="0.2 means 20%%")
    d.add_argument("--months", type=int)
    x = p.parse_args(argv)
    try:
        if x.cmd == "fetch":
            logging.info("saved %s monthly counts", f"{fetch.save(x.root, x.start):,}")
        elif x.cmd == "report":
            s = report.write(x.root)
            logging.info("looked at %s tools; approach first: %s", s["tools"], ", ".join(s["shortlist"]))
        else:
            s = report.summary(x.root)
            by = {r["name"].lower(): r for r in s["partners"]}
            if x.cmd == "shortlist":
                for n in s["shortlist"]:
                    r = by[n.lower()]
                    print(f"{n:<20}{r['kind']:<14}{r['shops']:>8,.0f}  {'check the count first' if r['warning'] else ''}")
            elif x.cmd == "test":
                print(f"{'':<26}" + "".join(f"{t['to']:>10}" for t in s["tests"]) + f"{'total':>10}")
                for k, name in RULES.items():
                    print(f"{name:<26}" + "".join(f"{t['later'][k]:>10,}" for t in s["tests"]) + f"{s['totals'][k]:>10,}")
            elif x.cmd == "deal":
                r = by.get(x.partner.lower())
                if r is None or r["relation"] != "open":
                    raise ValueError(f"{x.partner} is not on the list of open partners")
                t, w = deal.terms(r["shops"], s["deal"], x.share, x.months), deal.walk_away(r["shops"], s["deal"], x.months)
                print(f"{r['name']}: about {t['signups']:.1f} sign-ups. Partner earns Rs {t['partner']:,.0f}, we keep Rs {t['ours']:,.0f}.")
                print("Too small to repay the setup work." if w is None else f"Do not share more than {w:.0%}.")
    except (ValueError, FileNotFoundError, ConnectionError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())