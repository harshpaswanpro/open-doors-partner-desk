import pytest

from opendoors import shops


def series(values, start="2025-01"):
    return {"A": {shops.back(start, -i): {"india": v, "india_big": v, "world": v} for i, v in enumerate(values)}}


@pytest.mark.parametrize(("month", "n", "want"), [("2026-01", 1, "2025-12"), ("2026-11", 12, "2025-11"), ("2025-12", -1, "2026-01"), ("2025-03", 0, "2025-03")])
def test_months_step_over_new_year(month, n, want):
    assert shops.back(month, n) == want


def test_one_bad_month_does_not_move_the_count():
    c = series([100, 102, 3])
    assert shops.steady(c, "A", "2025-03", 3) == 100
    assert shops.steady(c, "A", "2024-01", 3) is None


def test_a_sudden_fall_or_jump_is_flagged_and_a_slow_one_is_not():
    assert shops.breaks(series([500, 500, 100]), "A", 0.35, 0.6) == [{"month": "2025-03", "was": 500, "now": 100}]
    assert shops.breaks(series([500, 500, 900]), "A", 0.35, 0.6)
    assert not shops.breaks(series([500, 450, 400, 360]), "A", 0.35, 0.6)
    assert not shops.breaks(series([10, 10, 1]), "A", 0.35, 0.6), "tiny counts always jump about"


def test_only_a_break_in_the_past_year_warns():
    c = series([500, 500, 100] + [100] * 14)
    assert shops.warning(c, "A", "2025-06", 0.35, 0.6)
    assert shops.warning(c, "A", "2026-05", 0.35, 0.6) is None


@pytest.mark.parametrize(("rows", "words"), [
    ("A,Reviews,friend,x,y", "unknown relation"), ("A,Reviews,open,,", "needs an offer"), ("A,Reviews,rival,,\nA,Reviews,rival,,", "listed twice"),
])
def test_a_wrong_partner_list_is_refused(tmp_path, rows, words):
    f = tmp_path / "p.csv"
    f.write_text("name,kind,relation,offer,ask\n" + rows + "\n", encoding="utf8")
    with pytest.raises(ValueError, match=words):
        shops.partners(f)


def test_impossible_counts_are_refused(tmp_path):
    f = tmp_path / "s.csv"
    f.write_text("name,month,india,india_big,world\nA,2025-01,900,1,100\n", encoding="utf8")
    with pytest.raises(ValueError, match="do not add up"):
        shops.counts(f)


def test_the_real_data_is_complete(data):
    cfg, who, c = data
    assert set(who) == set(c)
    assert all(cfg["last_month"] in c[n] for n in who)