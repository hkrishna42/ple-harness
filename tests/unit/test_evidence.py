"""Evidence checks (spec 2026-12-03 section 4): claims must point at things that exist.

Rules: R03 R12 R21 R27 R34 R36 R38.
"""

from __future__ import annotations

import ast
import hashlib
import re
import subprocess
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from scripts import ledger

ROOT = Path(__file__).resolve().parents[2]
SHA = "a" * 40


def good_row() -> dict[str, Any]:
    return {
        "run_id": "2026-12-10-baseline-a",
        "date": "2026-12-01",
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
        "evidence": {"path": "runs/r1/grader/result.json", "sha256": "0" * 64},
    }


def row_errors(row: dict[str, Any], today: date | None = None) -> list[str]:
    return ledger.row_errors(
        row, {"t1", "h1"}, lambda sha: sha == SHA, {"h1"}, today or date(2026, 12, 3)
    )


def test_good_row_passes() -> None:
    assert row_errors(good_row()) == []


@pytest.mark.parametrize(
    "change,needle",
    [
        ({"git_sha": "b" * 40}, "git_sha"),
        ({"task": "made-up-task"}, "dev set"),
        ({"task_set": "holdout", "date": "2026-12-20"}, "R12"),
        ({"task": "h1"}, "R12"),
        ({"task_set": "everything"}, "task_set"),
        ({"outcome": "great"}, "outcome"),
        ({"score": 1.5}, "score"),
        ({"cost_usd": -1}, "cost_usd"),
        ({"date": "2026-02-30"}, "date"),
        ({"date": "20261205"}, "date"),
        ({"date": "2026-12-04"}, "future"),
        ({"input_tokens": True}, "input_tokens"),
        ({"evidence": {"path": "tests/fixtures/synthetic/x.json", "sha256": "0" * 64}}, "runs/"),
        ({"evidence": {"path": "runs/r1/grader/result.json", "sha256": "short"}}, "sha256"),
        ({"evidence": {"path": "runs/r1/result.json", "sha256": "0" * 64}}, "grader"),
        ({"evidence": {"path": "runs/r1/grader/../../x.json", "sha256": "0" * 64}}, "grader"),
    ],
)
def test_planted_bad_rows_fail(change: dict[str, Any], needle: str) -> None:
    assert any(needle in e for e in row_errors({**good_row(), **change}))


def test_holdout_from_the_freeze_passes() -> None:
    row = {**good_row(), "task_set": "holdout", "task": "h1", "date": "2026-12-28"}
    assert row_errors(row, today=date(2026, 12, 29)) == []
    row = {**good_row(), "task_set": "full", "task": "h1", "date": "2026-12-28"}
    assert row_errors(row, today=date(2026, 12, 29)) == []


def test_holdout_ids_read_the_task_sets_file(tmp_path: Path) -> None:
    sets = tmp_path / "task_sets.yaml"
    sets.write_text("holdout:\n- h1  # Civil engineering, rubric\n- h2\ntuning:\n- t1\n")
    assert ledger.holdout_ids(sets) == {"h1", "h2"}


def test_real_holdout_is_ten_dev_tasks() -> None:
    holdout = ledger.holdout_ids()
    assert len(holdout) == 10
    assert holdout <= ledger.dev_task_ids()


def test_duplicate_run_and_task_fails() -> None:
    errors = ledger.ledger_errors([good_row(), good_row()], {"t1"}, lambda sha: True, set())
    assert any("duplicate" in e for e in errors)


def test_evidence_checksum(tmp_path: Path) -> None:
    result = tmp_path / "runs" / "r1" / "grader" / "result.json"
    result.parent.mkdir(parents=True)
    result.write_text("{}")
    row = {**good_row(), "evidence": {"path": "runs/r1/grader/result.json", "sha256": ""}}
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
        assert (
            ledger.ledger_errors(
                rows, ledger.dev_task_ids(), ledger.commit_exists, ledger.holdout_ids()
            )
            == []
        )


# --- R34: commit references in claims exist ---------------------------------------------

KIT_SHA = re.search(r"KIT_SHA := ([0-9a-f]{40})", (ROOT / "Makefile").read_text())
SHA_TOKEN = re.compile(r"`([0-9a-f]{7,40})`")


def cited_shas(text: str) -> set[str]:
    # ponytail: all-digit tokens are skipped (about 4% of short SHAs) so vast.ai IDs pass.
    return {t for t in SHA_TOKEN.findall(text) if re.search("[a-f]", t)}


def claim_files() -> list[Path]:
    handovers = [p for p in (ROOT / "docs" / "handover").glob("*.md") if p.name != "TEMPLATE.md"]
    adrs = sorted((ROOT / "docs" / "adr").glob("*.md"))
    return [*sorted(handovers), ROOT / "docs" / "decisions.md", *adrs]


def test_cited_shas_reads_hex_tokens_only() -> None:
    assert cited_shas("`3f572ad`, `63887340`, `zz12345` and 3f572ad") == {"3f572ad"}


def test_a_made_up_commit_is_caught() -> None:
    assert not ledger.commit_exists("fabce11")


def test_cited_commits_exist() -> None:
    assert KIT_SHA
    missing = [
        f"{file.relative_to(ROOT)}: {sha}"
        for file in claim_files()
        for sha in sorted(cited_shas(file.read_text()))
        if not KIT_SHA.group(1).startswith(sha)
        and not ledger.commit_exists(sha)
        and not ledger.commit_exists(sha, ledger.kit_dir())
    ]
    assert missing == []


# --- R27: numbers in the writeup cite a ledger run -----------------------------------------

NUMBER = re.compile(r"\$\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s?%|\b0\.\d+\b")
CITE = re.compile(r"\[run: ([\w.-]+)\]")
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def uncited_numbers(text: str, run_ids: set[str]) -> list[str]:
    # ponytail: numbers written as words, and bare integers, are not caught. Proves the run ID
    # exists, not that the number came from that run; integrity item 5 recomputes one cited number.
    bad = []
    for sentence in SENTENCE.split(text):
        if NUMBER.search(sentence):
            cited = set(CITE.findall(sentence))
            if not cited or not cited <= run_ids:
                bad.append(sentence.strip()[:120])
    return bad


def test_uncited_numbers_planted() -> None:
    assert uncited_numbers("Score rose to 0.47 after the change.", {"r1"}) != []
    assert uncited_numbers("Score rose to 0.47 [run: r1].", {"r1"}) == []
    assert uncited_numbers("Hard constraints passed 52% of the time [run: r9].", {"r1"}) != []
    assert uncited_numbers("It cost $12.40 per task [run: r1].", {"r1"}) == []
    assert uncited_numbers("We ran the 29 dev tasks.", set()) == []


def test_writeup_numbers_cite_the_ledger() -> None:
    run_ids = {str(row["run_id"]) for row in ledger.load()}
    bad = [
        f"{page.name}: {sentence}"
        for page in sorted((ROOT / "docs" / "writeup").glob("*.md"))
        for sentence in uncited_numbers(page.read_text(), run_ids)
    ]
    assert bad == []


# --- R21: no dataset files in the public repository ----------------------------------------

DATASET_EXT = set(".ifc .pdf .dwg .dxf .xlsx .xls .docx .pptx .step .stp .rvt".split())
DATA_ALLOWED = ("artifacts/", "tests/fixtures/synthetic/")


def dataset_like(paths: list[str], root: Path) -> list[str]:
    # ponytail: extension and size only, not content hashes of the dataset.
    bad = []
    for path in paths:
        if path.startswith(DATA_ALLOWED):
            continue
        file = root / path
        too_big = file.is_file() and file.stat().st_size > 1 << 20
        if Path(path).suffix.lower() in DATASET_EXT or too_big:
            bad.append(path)
    return bad


def test_dataset_like_planted(tmp_path: Path) -> None:
    (tmp_path / "big.bin").write_bytes(b"0" * ((1 << 20) + 1))
    paths = ["docs/spec.pdf", "artifacts/t/files/a.pdf", "big.bin", "notes.md"]
    assert dataset_like(paths, tmp_path) == ["docs/spec.pdf", "big.bin"]


def test_no_dataset_files_in_the_repository() -> None:
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.splitlines()
    assert dataset_like(tracked, ROOT) == []


# --- R38: synthetic fixtures are labelled ---------------------------------------------------


def unlabelled(directory: Path) -> list[str]:
    if not directory.is_dir():
        return []

    def labelled(file: Path) -> bool:
        readme = file.parent / "README.md"
        return b"SYNTHETIC" in file.read_bytes()[:200] or (
            readme.is_file() and "SYNTHETIC" in readme.read_text()
        )

    files = sorted(p for p in directory.rglob("*") if p.is_file())
    return [str(p.relative_to(directory)) for p in files if not labelled(p)]


def test_unlabelled_planted(tmp_path: Path) -> None:
    (tmp_path / "a.json").write_text('{"note": "SYNTHETIC test data"}')
    (tmp_path / "b.json").write_text('{"x": 1}')
    assert unlabelled(tmp_path) == ["b.json"]


def test_synthetic_fixtures_are_labelled() -> None:
    assert unlabelled(ROOT / "tests" / "fixtures" / "synthetic") == []


# --- R03: run-time code names no artifacts/ or runs/ path -----------------------------------


def runtime_path_literals(files: list[Path]) -> list[str]:
    bad = []
    for file in files:
        tree = ast.parse(file.read_text())
        docstrings = {
            id(node.body[0].value)
            for node in ast.walk(tree)
            if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef)
            and node.body
            and isinstance(node.body[0], ast.Expr)
        }
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docstrings
                and ("artifacts" in node.value or "runs/" in node.value)
            ):
                bad.append(f"{file}:{node.lineno}: {node.value[:60]!r}")
    return bad


def test_runtime_path_literals_planted(tmp_path: Path) -> None:
    code = tmp_path / "x.py"
    code.write_text('"""Never reads artifacts."""\nPATH = "../artifacts/t1"\n')
    assert len(runtime_path_literals([code])) == 1


def test_runtime_code_names_no_artifacts_or_runs() -> None:
    files = [p for d in ("harness", "cost", "tools") for p in sorted((ROOT / d).rglob("*.py"))]
    assert runtime_path_literals(files) == []
