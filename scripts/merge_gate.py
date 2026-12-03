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
# Twin of the pattern in .claude/hooks/guard.py; test_claude_config.py pins them equal.
MARKER = re.compile(
    r"\bpytest\.mark\.(?:skip|skipif|xfail)\b|\bpytest\.(?:skip|xfail|importorskip)\(|"
    r"\bunittest\.(?:skip\w*|expectedFailure)\b",
    re.M,
)
ASSERT = re.compile(r"^\s*assert\b", re.M)
MODEL = re.compile(r"^model_api:\s*(\S+)", re.M)
SUBMITTED = "google-cloud/claude-opus-5-5"  # changing it needs an ADR and a change here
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


def gate(branch: str, base: str = "main", root: Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (fails, notes)."""
    # ponytail: counts test functions, not parametrised cases.
    fails: list[str] = []
    notes: list[str] = []
    fork = git(root, "merge-base", base, branch).strip()
    # Only decision lines this branch adds can lift the rule.
    added = git(root, "diff", "--unified=0", f"{fork}..{branch}", "--", "docs/decisions.md")
    decisions = [ln[1:] for ln in added.splitlines() if ln.startswith("+") and ln[1:2] != "+"]
    names = git(root, "diff", "--no-renames", "--name-only", f"{fork}..{branch}", "--", "tests")
    for path in (p for p in names.splitlines() if p.endswith(".py")):
        old, new = show(root, fork, path), show(root, branch, path)
        problems = []
        if len(TEST_DEF.findall(new)) < len(TEST_DEF.findall(old)):
            problems.append(f"R37: {path} loses tests and no decision names it")
        if len(MARKER.findall(new)) > len(MARKER.findall(old)):
            problems.append(f"R37: {path} adds a skip or xfail marker and no decision names it")
        lift = next((d for d in decisions if path in d and re.search(r"\bR37\b", d)), None)
        if problems and lift:
            notes.append(f"LIFT R37 {path}: {lift}")
        else:
            fails += problems
        before, after = len(ASSERT.findall(old)), len(ASSERT.findall(new))
        if after < before:
            notes.append(f"ASSERTS {path}: {before} -> {after}")
    model = MODEL.search(show(root, branch, "submission.yaml"))
    found = model.group(1).strip("'\"") if model else "missing"
    if found != SUBMITTED:
        fails.append(f"R06: model_api on {branch} is {found}, not {SUBMITTED}")
    for path in APPEND_ONLY:
        diff = git(root, "diff", "--unified=0", f"{fork}..{branch}", "--", path)
        if any(line.startswith("-") and not line.startswith("---") for line in diff.splitlines()):
            fails.append(f"{path} is append-only: {branch} deletes or changes a line")
    return fails, notes


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python -m scripts.merge_gate <branch> [base]")
        return 2
    branch, base = argv[1], argv[2] if len(argv) > 2 else "main"
    fails, notes = gate(branch, base)
    lines = [f"NOTE {n}" for n in notes] + [f"FAIL {f}" for f in fails]
    print("\n".join(lines + ([] if fails else [f"merge-gate: {branch} passes against {base}"])))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
