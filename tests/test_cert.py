import subprocess
import sys
from datetime import date

import pytest

from cert_readiness.check import check, limit_on, next_change, renewals_per_year
from cert_readiness.probe import row_from

TODAY = date(2026, 12, 30)


def row(**changes):
    return {"name": "a", "public": "yes", "issued": "2026-11-01", "expires": "2027-04-01",
            "renewal": "auto", "owner": "web", **changes}


@pytest.mark.parametrize("day,limit", [
    ("2026-03-14", 398), ("2026-03-15", 200), ("2027-03-14", 200), ("2027-03-15", 100),
    ("2029-03-14", 100), ("2029-03-15", 47), ("2019-01-01", None),
])
def test_schedule(day, limit):
    assert limit_on(date.fromisoformat(day)) == limit


def test_next_change():
    assert next_change(TODAY) == (date(2027, 3, 15), 100)
    assert next_change(date(2030, 1, 1)) is None


def test_renewals():
    assert [renewals_per_year(d) for d in (200, 100, 47)] == [3, 6, 12]


def test_clean():
    assert check([row()], TODAY)[0] == []


@pytest.mark.parametrize("changes,expected", [
    ({"expires": "2026-12-29"}, "expired 1 days ago"),
    ({"expires": "2027-01-10"}, "expires in 11 days"),
    ({"owner": ""}, "no owner"),
    ({"renewal": "manual"}, "about 6 times a year"),
    ({"expires": "2027-08-01"}, "limit was 200"),
])
def test_findings(changes, expected):
    found, _ = check([row(**changes)], TODAY)
    assert len(found) == 1 and expected in found[0][2]


def test_internal_certificates_have_no_public_limit():
    found, summary = check([row(public="no", expires="2028-11-01", renewal="manual")], TODAY)
    assert found == [] and summary["public"] == 0


def test_bad_rows():
    for changes in ({"expires": "2026-01-01"}, {"public": "maybe"}, {"issued": "soon"}):
        with pytest.raises(ValueError):
            check([row(**changes)], TODAY)


def test_probe_row():
    made = row_from("a", {"notBefore": "Nov  1 00:00:00 2026 GMT", "notAfter": "Jan 30 23:59:59 2027 GMT"})
    assert (made["issued"], made["expires"]) == ("2026-11-01", "2027-01-30")


def test_command_line():
    def cli(*args):
        return subprocess.run([sys.executable, "-m", "cert_readiness", *args], capture_output=True, text=True)
    done = cli("examples/inventory.csv", "--today", "2026-12-30")
    assert done.returncode == 1 and "Next limit: 100 days" in done.stdout
    assert cli("missing.csv").returncode == 2
