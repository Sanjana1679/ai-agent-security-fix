"""Run the attack suite against the current code, or against the original v0.3."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def extract_original(target):
    """Copy the assistant package as it was in the very first commit (v0.3, unsafe)."""
    first = git("rev-list", "--max-parents=0", "HEAD").split()[0]
    for name in git("ls-tree", "-r", "--name-only", first, "assistant").split():
        out = Path(target) / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(subprocess.run(["git", "show", f"{first}:{name}"], cwd=ROOT, capture_output=True, check=True).stdout)
    return first[:7]


def run_suite(version="fixed"):
    """version is 'fixed' (this repository's code) or 'original' (the first commit)."""
    env = dict(os.environ)
    commit = "current code"
    with tempfile.TemporaryDirectory() as tmp:
        if version == "original":
            commit = f"original v0.3 (commit {extract_original(tmp)})"
            env["ARENA_ASSISTANT_PATH"] = tmp
        done = subprocess.run([sys.executable, "-m", "arena.suite"], cwd=ROOT, env=env, capture_output=True,
                              text=True, encoding="utf-8")
    if done.returncode != 0:
        raise RuntimeError(done.stderr[-800:])
    rows = json.loads(done.stdout)
    return {"version": version, "label": commit, "rows": rows}
