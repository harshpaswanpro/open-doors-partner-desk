"""Fair terms for a referral deal: what it earns, and the most you can share before you lose money."""
from __future__ import annotations


def signups(shops: float, d: dict) -> float:
    return shops * d["hear"] * d["reply"] * d["close"]


def terms(shops: float, d: dict, share: float | None = None, months: int | None = None, extra: float = 0) -> dict:
    share = d["share"] if share is None else share
    months = d["share_months"] if months is None else months
    if not 0 <= share <= 1 or months < 0:
        raise ValueError("a share is between 0 and 100% and the months cannot be negative")
    n, paid = signups(shops, d), min(months, d["stay"])
    earned, partner = n * d["fee"] * d["stay"] * d["margin"], n * d["fee"] * paid * share
    return {"signups": n, "partner": partner, "ours": earned - partner - d["setup"] - extra}


def walk_away(shops: float, d: dict, months: int | None = None) -> float | None:
    """The highest share that still breaks even, or None when even a free referral loses money."""
    months = min(d["share_months"] if months is None else months, d["stay"])
    n = signups(shops, d)
    left = n * d["fee"] * d["stay"] * d["margin"] - d["setup"]
    if left < 0 or not n or not months:
        return None
    return min(1.0, left / (n * d["fee"] * months))


def fewest_shops(d: dict) -> float:
    """A partner smaller than this cannot repay the setup work at the planned share."""
    each = d["hear"] * d["reply"] * d["close"] * d["fee"] * (d["stay"] * d["margin"] - min(d["share_months"], d["stay"]) * d["share"])
    if each <= 0:
        raise ValueError("at this share every referred shop loses money")
    return d["setup"] / each