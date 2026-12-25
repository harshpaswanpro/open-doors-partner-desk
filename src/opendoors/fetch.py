"""Read monthly counts from HTTP Archive's open technology reports."""
from __future__ import annotations

import csv
import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://cdn.httparchive.org/v1/"
LOOKS = {"india": ("India", "ALL"), "india_big": ("India", "Top 1M"), "world": ("ALL", "ALL")}


def get(path: str, tries: int = 4, **query: str) -> list[dict]:
    url = f"{API}{path}?{urllib.parse.urlencode(query)}"
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "open-doors-partner-desk"}), timeout=30) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            if n == tries - 1:
                raise ConnectionError(f"HTTP Archive did not answer: {err}") from err
            logging.warning("try %s failed, waiting: %s", n + 1, err)
            time.sleep(1 + 2 * n)
    return []


def counts(names: list[str], start: str) -> list[dict]:
    """One row per tool and month: phone sites seen using it, for Indian visitors and for everyone."""
    groups = [names[i:i + 5] for i in range(0, len(names), 5)]
    jobs = [(g, look) for g in groups for look in LOOKS]

    def ask(job: tuple[list[str], str]) -> tuple[str, list[dict]]:
        group, look = job
        geo, rank = LOOKS[look]
        return look, get("adoption", technology=",".join(group), geo=geo, rank=rank, start=f"{start}-01")

    table: dict[tuple[str, str], dict] = {}
    with ThreadPoolExecutor(4) as pool:
        for look, rows in pool.map(ask, jobs):
            for r in rows:
                table.setdefault((r["technology"], r["date"][:7]), {})[look] = r["adoption"]["mobile"]
    missing = set(names) - {n for n, _ in table}
    if missing:
        raise ValueError(f"HTTP Archive has no counts for: {', '.join(sorted(missing))}")
    return [{"name": n, "month": m, **{k: v.get(k, 0) for k in LOOKS}} for (n, m), v in sorted(table.items())]


def save(root: Path, start: str) -> int:
    with open(root / "data/partners.csv", encoding="utf8", newline="") as fh:
        names = [r["name"] for r in csv.DictReader(fh)]
    rows = counts(names, start)
    with open(root / "data/shops.csv", "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, ["name", "month", *LOOKS], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)