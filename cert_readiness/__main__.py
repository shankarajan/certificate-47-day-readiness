import argparse
import csv
import sys
from datetime import date

from .check import check, next_change
from .probe import probe

FIELDS = ["name", "public", "issued", "expires", "renewal", "owner"]


def main():
    parser = argparse.ArgumentParser(prog="cert_readiness")
    parser.add_argument("inventory", nargs="?", help="CSV file")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    parser.add_argument("--probe", nargs="+", metavar="HOST", help="print inventory rows for these hosts")
    args = parser.parse_args()
    if args.probe:
        writer, failed = csv.DictWriter(sys.stdout, FIELDS), False
        writer.writeheader()
        for host in args.probe:
            try:
                writer.writerow(probe(host))
            except (OSError, ValueError) as error:
                failed = True
                print(f"error: {host}: {error}", file=sys.stderr)
        return 2 if failed else 0
    if not args.inventory:
        parser.error("give an inventory file, or --probe")
    try:
        with open(args.inventory, encoding="utf-8-sig", newline="") as handle:
            findings, summary = check(list(csv.DictReader(handle)), args.today)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(f"Public certificates: {summary['public']}  Renewed by hand: {summary['manual']}")
    change = next_change(args.today)
    if change:
        print(f"Next limit: {change[1]} days, from {change[0]} ({(change[0] - args.today).days} days away)")
    print("Manual renewals a year if nothing changes:")
    for start, days, count in summary["work"]:
        print(f"  from {start} ({days}-day limit): {count}")
    print(f"Findings: {len(findings)}")
    for severity, name, text in findings:
        print(f"  {severity:<6} {name}: {text}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
