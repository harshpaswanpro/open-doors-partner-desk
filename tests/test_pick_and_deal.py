import pytest

from opendoors import deal, pick
from opendoors.shops import back

CFG = {"smooth": 1, "min_shops": 50, "one_per_kind": True, "meetings": 2}
D = {"hear": 0.1, "reply": 0.1, "close": 0.5, "fee": 1000, "stay": 10, "margin": 0.5, "setup": 10000, "share": 0.2, "share_months": 10}


def world(**rows):
    who = {n: {"kind": k, "relation": rel} for n, (k, rel, *_) in rows.items()}
    c = {n: {back("2025-01", 12 * (1 - i)): {"india": v, "india_big": v, "world": v} for i, v in enumerate(vals)} for n, (_, _, *vals) in rows.items()}
    return c, who


def test_one_of_each_kind_and_never_a_rival():
    c, who = world(big=("Reviews", "open", 900, 900), second=("Reviews", "open", 800, 800), pay=("Payments", "open", 300, 300), foe=("Messaging", "rival", 5000, 5000), tiny=("Search", "open", 10, 10))
    assert [x["name"] for x in pick.shortlist(c, who, "2025-01", CFG)] == ["big", "pay"]


def test_the_past_check_does_not_look_ahead():
    c, who = world(a=("X", "open", 100, 200, 60), b=("Y", "open", 190, 190, 190), z=("Z", "open", 60, 90, 900))
    t = pick.test_year(c, who, "2025-01", CFG)
    assert t["to"] == "2026-01"
    assert t["picked"]["biggest"] == ["a", "b"] and t["later"]["biggest"] == 250
    assert t["picked"]["fastest"] == ["a", "z"] and t["later"]["fastest"] == 960
    assert t["best"] == 1090


def test_no_rule_beats_the_best_possible(out):
    for t in out["tests"]:
        assert max(t["later"].values()) <= t["best"]
    assert max(v for k, v in out["without"].items() if k not in ("names", "best")) <= out["without"]["best"]


def test_shortlist_has_five_kinds(out):
    by = {x["name"]: x for x in out["partners"]}
    assert len({by[n]["kind"] for n in out["shortlist"]}) == 5
    assert all(by[n]["relation"] == "open" for n in out["shortlist"])


def test_the_deal_adds_up():
    t = deal.terms(4000, D)
    assert t["signups"] == pytest.approx(20)
    assert t["partner"] == pytest.approx(40000) and t["ours"] == pytest.approx(50000)


@pytest.mark.parametrize("months", [3, 10, 40])
def test_the_walk_away_share_breaks_even(months):
    w = deal.walk_away(1000, D, months)
    if w < 1:
        assert deal.terms(1000, D, w, months)["ours"] == pytest.approx(0, abs=1e-6)
    else:
        assert deal.terms(1000, D, 1, months)["ours"] >= 0


def test_a_small_partner_has_no_deal():
    assert deal.walk_away(100, D) is None
    n = deal.fewest_shops(D)
    assert deal.terms(n, D)["ours"] == pytest.approx(0, abs=1e-6)


@pytest.mark.parametrize("bad", [{"share": 1.2}, {"share": -0.1}, {"months": -1}])
def test_impossible_terms_are_refused(bad):
    with pytest.raises(ValueError):
        deal.terms(1000, D, **bad)