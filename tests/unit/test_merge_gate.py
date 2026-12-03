"""Tests for scripts/merge_gate.py (R06 R37) on throwaway git repositories."""

from __future__ import annotations

import subprocess
from datetime import date
from pathlib import Path

import pytest

from scripts import merge_gate

SKIP = "@pytest.mark." + "skip"  # concatenated so the guard's marker rule ignores this file
SUITE = "def test_one():\n    assert 1\n\n\ndef test_two():\n    assert 2\n"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def commit_all(root: Path, message: str = "change") -> None:
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "t@example.com")
    git(tmp_path, "config", "user.name", "t")
    (tmp_path / "tests").mkdir()
    (tmp_path / "docs" / "eval").mkdir(parents=True)
    (tmp_path / "tests" / "test_a.py").write_text(SUITE)
    (tmp_path / "docs" / "decisions.md").write_text(
        "# Decision log\n- 2026-12-01 · Hari · First.\n"
    )
    (tmp_path / "docs" / "eval" / "ledger.jsonl").write_text('{"run_id": "r1"}\n')
    (tmp_path / "submission.yaml").write_text("name: x\nmodel_api: google-cloud/claude-opus-5-5\n")
    commit_all(tmp_path, "base")
    git(tmp_path, "switch", "-q", "-c", "b")
    return tmp_path


def gate(repo: Path) -> list[str]:
    return merge_gate.gate("b", "main", repo)[0]


def notes(repo: Path) -> list[str]:
    return merge_gate.gate("b", "main", repo)[1]


def test_branch_that_adds_a_test_passes(repo: Path) -> None:
    (repo / "tests" / "test_b.py").write_text("def test_three():\n    assert 3\n")
    commit_all(repo)
    assert gate(repo) == []


def test_dropping_a_test_fails(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1\n")
    commit_all(repo)
    assert any("R37" in f and "test_a.py" in f for f in gate(repo))


def test_deleting_a_test_file_fails(repo: Path) -> None:
    git(repo, "rm", "-q", "tests/test_a.py")
    commit_all(repo)
    assert any("R37" in f for f in gate(repo))


def test_a_decision_naming_the_file_lifts_the_rule(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1\n")
    with (repo / "docs" / "decisions.md").open("a") as log:
        log.write(
            f"- {date.today().isoformat()} · Hari · Merge two tests in `tests/test_a.py` (R37).\n"
        )
    commit_all(repo)
    assert gate(repo) == []


def test_a_decision_without_r37_does_not_lift(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1\n")
    with (repo / "docs" / "decisions.md").open("a") as log:
        log.write(f"- {date.today().isoformat()} · Hari · Merge tests in `tests/test_a.py`.\n")
    commit_all(repo)
    assert any("R37" in f and "test_a.py" in f for f in gate(repo))


def test_an_applied_lift_is_noted(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1\n")
    today = date.today().isoformat()
    with (repo / "docs" / "decisions.md").open("a") as log:
        log.write(f"- {today} · Hari · Merge tests in `tests/test_a.py` (R37).\n")
    commit_all(repo)
    assert any(n.startswith("LIFT R37 tests/test_a.py:") for n in notes(repo))


def test_hollowing_a_test_notes_the_assertions(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text(SUITE.replace("assert 2", "pass"))
    commit_all(repo)
    assert gate(repo) == []
    assert "ASSERTS tests/test_a.py: 2 -> 1" in notes(repo)


def test_a_rename_out_of_the_test_namespace_fails(repo: Path) -> None:
    git(repo, "mv", "tests/test_a.py", "tests/helpers_a.py")
    commit_all(repo)
    assert any("R37" in f and "test_a.py" in f for f in gate(repo))


def test_a_rename_that_drops_a_test_fails(repo: Path) -> None:
    git(repo, "mv", "tests/test_a.py", "tests/test_b.py")
    (repo / "tests" / "test_b.py").write_text("def test_one():\n    assert 1\n")
    commit_all(repo)
    assert any("R37" in f for f in gate(repo))


def test_a_module_level_skip_fails(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text(SUITE + "\npytestmark = " + SKIP[1:] + "\n")
    commit_all(repo)
    assert any("skip" in f for f in gate(repo))


def test_a_decision_already_at_the_fork_does_not_lift(repo: Path) -> None:
    git(repo, "switch", "-q", "main")
    with (repo / "docs" / "decisions.md").open("a") as log:
        log.write("- 2026-11-01 · Hari · Old note on `tests/test_a.py` (R37).\n")
    commit_all(repo, "old decision")
    git(repo, "switch", "-q", "b")
    git(repo, "rebase", "-q", "main")
    (repo / "tests" / "test_a.py").write_text("def test_one():\n    assert 1\n")
    commit_all(repo)
    assert any("R37" in f and "test_a.py" in f for f in gate(repo))


def test_adding_a_skip_marker_fails(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text(
        SUITE.replace("def test_two", f"{SKIP}\ndef test_two")
    )
    commit_all(repo)
    assert any("skip" in f for f in gate(repo))


def test_another_google_cloud_model_fails(repo: Path) -> None:
    (repo / "submission.yaml").write_text("model_api: google-cloud/claude-sonnet-4-5\n")
    commit_all(repo)
    assert any("R06" in f for f in gate(repo))


def test_a_quoted_submitted_model_passes(repo: Path) -> None:
    (repo / "submission.yaml").write_text('model_api: "google-cloud/claude-opus-5-5"\n')
    commit_all(repo)
    assert gate(repo) == []


def test_a_local_model_fails(repo: Path) -> None:
    (repo / "submission.yaml").write_text("name: x\nmodel_api: anthropic/claude-opus-5-5\n")
    commit_all(repo)
    assert any("R06" in f for f in gate(repo))


@pytest.mark.parametrize("path", ["docs/decisions.md", "docs/eval/ledger.jsonl"])
def test_changing_an_append_only_line_fails(repo: Path, path: str) -> None:
    file = repo / path
    file.write_text(file.read_text().replace("First.", "Changed.").replace("r1", "r2"))
    commit_all(repo)
    assert any("append-only" in f for f in gate(repo))


def test_appending_a_decision_passes(repo: Path) -> None:
    with (repo / "docs" / "decisions.md").open("a") as log:
        log.write("- 2026-12-03 · Hari · Second.\n")
    commit_all(repo)
    assert gate(repo) == []
