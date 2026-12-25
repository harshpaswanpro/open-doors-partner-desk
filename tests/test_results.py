import json
import re
import urllib.error

import pytest
from openpyxl import load_workbook

from opendoors import __main__, fetch


def rounded(x):
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    return [rounded(v) for v in x] if isinstance(x, list) else x


def test_saved_report_matches_the_data(root, out):
    assert rounded(json.loads((root / "reports/summary.json").read_text(encoding="utf8"))) == rounded(json.loads(json.dumps(out)))


def test_readme_numbers_come_from_the_report(root, out):
    text = (root / "README.md").read_text(encoding="utf8")
    by = {x["name"]: x for x in out["partners"]}
    for v in [*out["totals"].values(), *(v for k, v in out["without"].items() if k != "names"), *(round(by[n]["shops"]) for n in out["shortlist"])]:
        assert f"{v:,}" in text, v


def test_page_holds_the_same_data_and_loads_nothing(root, out):
    page = (root / "docs/index.html").read_text(encoding="utf8")
    d = json.loads(re.search(r"const D=(.*);\n", page).group(1))
    assert rounded(d["s"]) == rounded(json.loads(json.dumps(out)))
    assert all(len(v) == len(d["months"]) for v in d["lines"].values())
    assert not re.search(r'(src|href)="https?://(?!github\.com/harshpaswanpro)', page)


def test_the_workbook_is_ready_to_use(root, out):
    wb = load_workbook(root / "playbook/partner_pipeline.xlsx")
    ws = wb["Partners"]
    assert [ws.cell(i, 2).value for i in range(2, 7)] == out["shortlist"]
    assert ws.max_row == out["open"] + 1
    assert ws["Q2"].value.startswith("=D2*Deal!") and wb["Deal"]["B16"].value.startswith("=B14")


@pytest.mark.parametrize(("args", "code"), [(["shortlist"], 0), (["test"], 0), (["deal", "razorpay", "--share", "0.3"], 0), (["deal", "WebEngage"], 1), (["deal", "Nobody"], 1), (["deal", "Loox", "--share", "3"], 1)])
def test_commands(root, args, code):
    assert __main__.main(["--root", str(root), *args]) == code


def test_fetch_joins_the_three_looks(monkeypatch):
    n = {("India", "ALL"): 5, ("India", "Top 1M"): 4, ("ALL", "ALL"): 9}

    def fake(path, **q):
        return [{"technology": t, "date": "2026-11-01", "adoption": {"mobile": n[q["geo"], q["rank"]], "desktop": 0}} for t in q["technology"].split(",") if t != "Gone"]
    monkeypatch.setattr(fetch, "get", fake)
    assert fetch.counts(["A"], "2026-11") == [{"name": "A", "month": "2026-11", "india": 5, "india_big": 4, "world": 9}]
    with pytest.raises(ValueError, match="Gone"):
        fetch.counts(["A", "Gone"], "2026-11")


def test_no_internet_gives_a_clear_error(monkeypatch, root, caplog):
    def down(*a, **k):
        raise urllib.error.URLError("offline")
    monkeypatch.setattr(fetch.urllib.request, "urlopen", down)
    monkeypatch.setattr(fetch.time, "sleep", lambda s: None)
    assert __main__.main(["--root", str(root), "fetch"]) == 1
    assert "did not answer" in caplog.text