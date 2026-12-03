"""Merge gate (spec 2026-12-03 section 5.3): the lead runs it before every merge into main.

Build time only. Rules: R06 R37. Usage: python -m scripts.merge_gate <branch> [base]
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST_DEF = re.compile(r"^\s*(?:async\s+)?def test_", re.M)
MARKER = re.compile(
    r"^\s*@pytest\.mark\.(?:skip|skipif|xfail)\b|\bpytest\.(?:skip|xfail|importorskip)\(", re.M
)
MODEL = re.compile(r"^model_api:\s*(\S+)", re.M)
APPEND_ONLY = ("docs/decisions.md", "docs/eval/ledger.jsonl")


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=True
    ).stdout


def show(root: Path, ref: str, path: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), "show", f"{ref}:{path}"],
        capture_output=True,
        text=True,
        check=False,
    )
    return done.stdout if done.returncode == 0 else ""


def gate(branch: str, base: str = "main", root: Path = ROOT) -> list[str]:
    # ponytail: counts test functions, not parametrised cases.
    fails = []
    fork = git(root, "merge-base", base, branch).strip()
    # Only decision lines this branch adds can lift the rule.
    added = git(root, "diff", "--unified=0", f"{fork}..{branch}", "--", "docs/decisions.md")
    decisions = "\n".join(
        ln for ln in added.splitlines() if ln.startswith("+") and not ln.startswith("+++")
    )
    changed = git(root, "diff", "--name-only", f"{fork}..{branch}", "--", "tests").splitlines()
    for path in (p for p in changed if p.endswith(".py") and p not in decisions):
        old, new = show(root, fork, path), show(root, branch, path)
        if len(TEST_DEF.findall(new)) < len(TEST_DEF.findall(old)):
            fails.append(f"R37: {path} loses tests and no decision names it")
        if len(MARKER.findall(new)) > len(MARKER.findall(old)):
            fails.append(f"R37: {path} adds a skip or xfail marker and no decision names it")
    model = MODEL.search(show(root, branch, "submission.yaml"))
    if not model or not model.group(1).startswith("google-cloud/"):
        found = model.group(1) if model else "missing"
        fails.append(f"R06: model_api on {branch} is {found}, not google-cloud/*")
    for path in APPEND_ONLY:
        diff = git(root, "diff", "--unified=0", f"{fork}..{branch}", "--", path)
        if any(line.startswith("-") and not line.startswith("---") for line in diff.splitlines()):
            fails.append(f"{path} is append-only: {branch} deletes or changes a line")
    return fails


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python -m scripts.merge_gate <branch> [base]")
        return 2
    branch, base = argv[1], argv[2] if len(argv) > 2 else "main"
    fails = gate(branch, base)
    print("\n".join(f"FAIL {f}" for f in fails) or f"merge-gate: {branch} passes against {base}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
