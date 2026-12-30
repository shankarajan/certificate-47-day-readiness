"""Check a certificate inventory against the shrinking limits for public TLS certificates."""

import math
from datetime import date

# CA/Browser Forum ballot SC-081v3: (first issue date, longest validity, domain validation reuse)
SCHEDULE = [
    (date(2020, 9, 1), 398, 398),
    (date(2026, 3, 15), 200, 200),
    (date(2027, 3, 15), 100, 100),
    (date(2029, 3, 15), 47, 10),
]


def limit_on(day):
    """Longest validity for a public certificate issued on this day."""
    return next((days for start, days, _ in reversed(SCHEDULE) if day >= start), None)


def renewals_per_year(days):
    """Renewing at two thirds of the lifetime, a common practice."""
    return math.ceil(365 / (days * 2 / 3))


def check(rows, today, warn_days=30):
    """Return (findings, summary). Findings are (severity, name, text)."""
    findings, public, manual = [], 0, 0
    for row in rows:
        name = row["name"]
        issued, expires = date.fromisoformat(row["issued"]), date.fromisoformat(row["expires"])
        if expires <= issued:
            raise ValueError(f"{name}: expires before it was issued")
        if row["public"] not in ("yes", "no") or row["renewal"] not in ("auto", "manual"):
            raise ValueError(f"{name}: public is yes or no, renewal is auto or manual")
        add = lambda severity, text: findings.append((severity, name, text))
        left = (expires - today).days
        if left < 0:
            add("high", f"expired {-left} days ago")
        elif left <= warn_days:
            add("high", f"expires in {left} days")
        if not row["owner"]:
            add("medium", "no owner")
        if row["public"] == "no":
            continue
        public += 1
        if row["renewal"] == "manual":
            manual += 1
            next_limit = limit_on(max(expires, today))
            add("medium", f"renewed by hand, about {renewals_per_year(next_limit)} times a year "
                          f"after {max(expires, today)} (limit {next_limit} days)")
        allowed = limit_on(issued)
        if allowed and (expires - issued).days > allowed:
            add("medium", f"valid for {(expires - issued).days} days, limit was {allowed}. Is it really public?")
    work = [(start, days, manual * renewals_per_year(days)) for start, days, _ in SCHEDULE[1:]]
    order = {"high": 0, "medium": 1}
    return sorted(findings, key=lambda f: (order[f[0]], f[1])), {"public": public, "manual": manual, "work": work}


def next_change(today):
    return next(((start, days) for start, days, _ in SCHEDULE if start > today), None)
