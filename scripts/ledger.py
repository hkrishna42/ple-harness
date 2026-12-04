"""Ledger checks for docs/eval/ledger.jsonl (spec 2026-12-03 sections 4.3 and 4.4).

Build time only; never installed in the entry. Rules: R12 R36 R38.
`python -m scripts.ledger` is `make verify-ledger`: experiment-runner and failure-analyst only,
because the evidence files under runs/ hold grader output.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "eval" / "ledger.jsonl"
TASK_SETS_FILE = ROOT / "docs" / "eval" / "task_sets.yaml"
FREEZE = date(2026, 12, 28)  # R12: no row names a holdout task before the code freeze
TASK_SETS = frozenset({"holdout", "tuning", "opus-subset", "full"})
OUTCOMES = frozenset({"done", "error", "timeout"})
NUMBER = (int, float)
FIELDS: dict[str, type | tuple[type, ...]] = {
    "run_id": str,
    "date": str,
    "git_sha": str,
    "config": dict,
    "model": str,
    "judge": str,
    "task_set": str,
    "task": str,
    "outcome": str,
    "score": NUMBER,
    "input_tokens": int,
    "output_tokens": int,
    "cache_read_tokens": int,
    "cost_usd": NUMBER,
    "wall_sec": NUMBER,
    "note": str,
    "evidence": dict,
}


def kit_dir() -> Path:
    if os.environ.get("PLE_KIT_DIR"):
        return Path(os.environ["PLE_KIT_DIR"])
    common = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return Path(common).parent.parent / "ple"


def dev_task_ids() -> set[str]:
    import yaml  # dev dependency; only the CLI path and tests need it

    data: dict[str, Any] = yaml.safe_load((kit_dir() / "eval" / "dev_set.yaml").read_text())
    return {str(task["id"]) for task in data["tasks"]}


def holdout_ids(path: Path = TASK_SETS_FILE) -> set[str]:
    import yaml

    return {str(task) for task in yaml.safe_load(path.read_text())["holdout"]}


def commit_exists(sha: str, root: Path = ROOT) -> bool:
    done = subprocess.run(
        ["git", "-C", str(root), "cat-file", "-e", f"{sha}^{{commit}}"],
        capture_output=True,
        check=False,
    )
    return done.returncode == 0


def load(path: Path = LEDGER) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def row_errors(
    row: dict[str, Any],
    tasks: set[str],
    commit_exists: Callable[[str], bool],
    holdout: set[str],
    today: date | None = None,
) -> list[str]:
    errors = [
        f"{field}: missing or not {kind}"
        for field, kind in FIELDS.items()
        if not isinstance(row.get(field), kind) or isinstance(row.get(field), bool)
    ]
    if errors:
        return errors
    if len(row["git_sha"]) != 40 or not commit_exists(row["git_sha"]):
        errors.append(f"git_sha {row['git_sha']} is not a commit in this repository")
    if row["task"] not in tasks:
        errors.append(f"task {row['task']} is not in the kit's dev set")
    if row["task_set"] not in TASK_SETS:
        errors.append(f"task_set {row['task_set']} is not one of {sorted(TASK_SETS)}")
    if row["outcome"] not in OUTCOMES:
        errors.append(f"outcome {row['outcome']} is not one of {sorted(OUTCOMES)}")
    if not 0 <= row["score"] <= 1:
        errors.append(f"score {row['score']} is outside [0, 1]")
    if row["cost_usd"] < 0:
        errors.append(f"cost_usd {row['cost_usd']} is negative")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date"]):
            raise ValueError
        when = date.fromisoformat(row["date"])
    except ValueError:
        errors.append(f"date {row['date']} is not YYYY-MM-DD")
    else:
        if when > (today or date.today()):
            errors.append(f"date {row['date']} is in the future")
        if (row["task_set"] == "holdout" or row["task"] in holdout) and when < FREEZE:
            errors.append(
                f"R12: holdout task {row['task']} in a row dated before the {FREEZE} freeze"
            )
    path, digest = row["evidence"].get("path"), row["evidence"].get("sha256")
    if not (
        isinstance(path, str)
        and path.startswith("runs/")
        and "/grader/" in path
        and ".." not in Path(path).parts
    ):
        errors.append(
            "evidence.path must be runs/<run>/grader/<file> without .. (R38: fixtures never "
            "feed the ledger)"
        )
    if not (isinstance(digest, str) and len(digest) == 64):
        errors.append("evidence.sha256 must be 64 hex characters")
    return errors


def ledger_errors(
    rows: list[dict[str, Any]],
    tasks: set[str],
    commit_exists: Callable[[str], bool],
    holdout: set[str],
    today: date | None = None,
) -> list[str]:
    errors: list[str] = []
    seen: set[tuple[object, object]] = set()
    for n, row in enumerate(rows, 1):
        errors += [f"row {n}: {e}" for e in row_errors(row, tasks, commit_exists, holdout, today)]
        key = (row.get("run_id"), row.get("task"))
        if key in seen:
            errors.append(f"row {n}: duplicate run_id and task {key}")
        seen.add(key)
    return errors


def evidence_errors(rows: list[dict[str, Any]], root: Path = ROOT) -> list[str]:
    errors = []
    for n, row in enumerate(rows, 1):
        evidence = row.get("evidence") or {}
        file = root / str(evidence.get("path", ""))
        if not file.is_file():
            errors.append(f"row {n}: evidence file {evidence.get('path')} is missing")
        elif hashlib.sha256(file.read_bytes()).hexdigest() != evidence.get("sha256"):
            errors.append(
                f"row {n}: evidence file {evidence.get('path')} does not match its sha256"
            )
    return errors


def main() -> int:
    # ponytail: checks evidence checksums only. Phase 1 adds score, tokens and cost recomputed
    # from the kit's result file once a real run shows its format.
    rows = load()
    errors = evidence_errors(rows)
    print("\n".join(errors) or f"verify-ledger: {len(rows)} rows match their evidence")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
