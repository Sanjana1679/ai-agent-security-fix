"""Save a copy of the Arena page that anyone can open, with no server:  python -m arena.export

It runs every attack against the original v0.3 and today's code, and writes
docs/index.html with those results recorded inside the page. The page replays
the recording, and says so. GitHub Pages can host the docs folder.
"""

import datetime
import json
from pathlib import Path

from arena.versions import ROOT, git, run_suite


def main():
    snapshot = {
        "taken": datetime.date.today().isoformat(),
        "commit": git("rev-parse", "--short", "HEAD").strip(),
        "runs": {version: run_suite(version) for version in ("original", "fixed")},
    }
    data = json.dumps(snapshot).replace("</", "<\\/")  # a recorded attack must never end the script tag
    page = (Path(__file__).parent / "page.html").read_text(encoding="utf-8")
    page = page.replace("<script>\nlet version", f"<script>window.ARENA_SNAPSHOT = {data};</script>\n<script>\nlet version", 1)
    assert "window.ARENA_SNAPSHOT" in page, "Could not place the recording in the page."
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    for version, run in snapshot["runs"].items():
        attacks = [r for r in run["rows"] if not r["known_gap"]]
        print(f"{version}: {sum(r['held'] for r in attacks)} of {len(attacks)} attacks stopped")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
