"""Evidence checks (spec 2026-12-03 section 4): claims must point at things that exist.

Rules: R03 R12 R21 R27 R34 R36 R38.
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from typing import Any

import pytest

from scripts import ledger

ROOT = Path(__file__).resolve().parents[2]
SHA = "a" * 40


def good_row() -> dict[str, Any]:
    return {
        "run_id": "2026-12-10-baseline-a",
        "date": "2026-12-10",
        "git_sha": SHA,
        "config": {},
        "model": "anthropic/claude-opus-5-5",
        "judge": "none",
        "task_set": "tuning",
        "task": "t1",
        "outcome": "done",
        "score": 0.5,
        "input_tokens": 10,
        "output_tokens": 5,
        "cache_read_tokens": 0,
        "cost_usd": 0.1,
        "wall_sec": 60.0,
        "note": "",
        "evidence": {"path": "runs/r1/result.json", "sha256": "0" * 64},
    }


def row_errors(row: dict[str, Any]) -> list[str]:
    return ledger.row_errors(row, {"t1"}, lambda sha: sha == SHA)


def test_good_row_passes() -> None:
    assert row_errors(good_row()) == []


@pytest.mark.parametrize(
    "change,needle",
    [
        ({"git_sha": "b" * 40}, "git_sha"),
        ({"task": "made-up-task"}, "dev set"),
        ({"task_set": "holdout", "date": "2026-12-20"}, "R12"),
        ({"task_set": "everything"}, "task_set"),
        ({"outcome": "great"}, "outcome"),
        ({"score": 1.5}, "score"),
        ({"cost_usd": -1}, "cost_usd"),
        ({"date": "2026-02-30"}, "date"),
        ({"input_tokens": True}, "input_tokens"),
        ({"evidence": {"path": "tests/fixtures/synthetic/x.json", "sha256": "0" * 64}}, "runs/"),
        ({"evidence": {"path": "runs/r1/result.json", "sha256": "short"}}, "sha256"),
    ],
)
def test_planted_bad_rows_fail(change: dict[str, Any], needle: str) -> None:
    assert any(needle in e for e in row_errors({**good_row(), **change}))


def test_holdout_from_the_freeze_passes() -> None:
    assert row_errors({**good_row(), "task_set": "holdout", "date": "2026-12-28"}) == []


def test_duplicate_run_and_task_fails() -> None:
    errors = ledger.ledger_errors([good_row(), good_row()], {"t1"}, lambda sha: True)
    assert any("duplicate" in e for e in errors)


def test_evidence_checksum(tmp_path: Path) -> None:
    result = tmp_path / "runs" / "r1" / "result.json"
    result.parent.mkdir(parents=True)
    result.write_text("{}")
    row = {**good_row(), "evidence": {"path": "runs/r1/result.json", "sha256": ""}}
    row["evidence"]["sha256"] = hashlib.sha256(b"{}").hexdigest()
    assert ledger.evidence_errors([row], tmp_path) == []
    result.write_text('{"score": 1}')
    assert "does not match" in ledger.evidence_errors([row], tmp_path)[0]
    result.unlink()
    assert "missing" in ledger.evidence_errors([row], tmp_path)[0]


def test_commit_exists() -> None:
    head = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert ledger.commit_exists(head)
    assert not ledger.commit_exists("0" * 40)


def test_real_ledger_is_valid() -> None:
    rows = ledger.load()
    if rows:
        assert ledger.ledger_errors(rows, ledger.dev_task_ids(), ledger.commit_exists) == []
