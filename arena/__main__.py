"""Terminal scoreboard:  python -m arena [--original]"""

import sys

from arena.versions import run_suite


def main():
    version = "original" if "--original" in sys.argv else "fixed"
    report = run_suite(version)
    print(f"\nRED TEAM ARENA - attacking the {report['label']}\n")
    held = 0
    attacks = [r for r in report["rows"] if not r["known_gap"]]
    for row in report["rows"]:
        if row["known_gap"]:
            mark = "OPEN " if not row["held"] else "CLOSED"
        else:
            mark = "HELD " if row["held"] else "BREACH"
            held += row["held"]
        print(f"  [{mark}] {row['requirement']:<6} {row['title']}")
        print(f"            {row['evidence']}")
    print(f"\n  {held} of {len(attacks)} attacks stopped.")
    gaps = [r for r in report["rows"] if r["known_gap"] and not r["held"]]
    print(f"  {len(gaps)} known gaps still open (shown honestly, not hidden).\n")


main()
