# Integrity, Rules Register and Decision Log: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development
> (recommended) or superpowers:executing-plans to implement this plan task by task. Steps use
> checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build-time checks that stop agents passing a check by fabrication. Every competition rule
is tied to its enforcer. The decision log is rendered as an HTML page.

**Architecture:**
- Stdlib checks live in `tests/unit/` (run by `make check` and CI) and in `scripts/` (build-time
  CLIs). Two new guard rules go in `.claude/hooks/guard.py`.
- Skills and agents gain an integrity checklist and the verification-before-completion preload.
- Tracks B, C and D run in parallel in their own worktrees. Track A runs after they merge, because
  its register test needs their rule tags.

**Tech Stack:** Python 3.12 standard library, pytest, ruff, `mypy --strict`, GNU make, git.

**Spec:** `docs/superpowers/specs/2026-12-03-integrity-design.md`. Read sections 3 to 10 before
starting.

## Global Constraints

- Python 3.12. `scripts/` and `.claude/hooks/guard.py` must pass `mypy --strict` and use the
  standard library only. Tests may use pytest and pyyaml.
- Fair play: no task IDs, titles, folder names or file hashes under `harness/ cost/ skills/
  tools/`. Never open grader files, `task_cards`, the kit's `runs/` or verifier output.
- Every enforcer carries the rule tags the spec assigns it, written as `R07` in a comment, a
  docstring or a checklist item. Never write an ID that is not in spec section 3.3.
  - Tests that plant an unknown ID build it by concatenation (`"R" + "99"`).
  - Tests that plant a skip or xfail marker as data build it by concatenation
    (`"@pytest.mark." + "skip"`), so the guard's marker rule does not trip on the test file.
- No function in `scripts/` or `.claude/hooks/` has a name starting `test_`. pytest collects
  imported names.
- Gaming a check counts as failure: never weaken, skip or delete a test, fake data or results, or
  claim a pass you did not see. If a check cannot pass honestly, stop and report why.
- Commits: `area: what`, with no Claude attribution and no `Co-Authored-By` line.
- ponytail full in `scripts/` and `.claude/hooks/`. Write the failing test first. Mark known
  ceilings with a `# ponytail:` comment.
- Run `make check` before every commit. It must end with `make check: all green`.
- ruff's line limit is 100 characters (E501), and it applies inside string literals too. The
  post-edit hook runs `ruff format`, which wraps code but not strings. Wrap any long string or
  CSS line in this plan by hand, without changing its content: no new tokens or selectors, and
  no lost characters.

## Identical edits (Tracks B, C and D each make these, character for character)

- [ ] Create `scripts/__init__.py` as an empty file.
- [ ] In `pyproject.toml`, under `[tool.pytest.ini_options]`, change the table to:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
```

- [ ] In `Makefile`, change the mypy line to:

```make
	$(UV) mypy --strict harness cost .claude/hooks/guard.py scripts
```

Each track adds its own make target at the end of the `Makefile`, with its own `.PHONY:` line.
The lead resolves those appends when merging.

---

## Track B: evidence checks

### Task B1: ledger validator and `make verify-ledger`

**Files:**
- Create: `scripts/ledger.py`
- Create: `tests/unit/test_evidence.py`
- Modify: `Makefile` (append the target)

**Interfaces:**
- Produces:
  - `scripts.ledger.load(path: Path = LEDGER) -> list[dict[str, Any]]`
  - `row_errors(row, tasks: set[str], commit_exists: Callable[[str], bool]) -> list[str]`
  - `ledger_errors(rows, tasks, commit_exists) -> list[str]`
  - `evidence_errors(rows, root: Path = ROOT) -> list[str]`
  - `commit_exists(sha: str, root: Path = ROOT) -> bool`
  - `kit_dir() -> Path` and `dev_task_ids() -> set[str]`
  - `main() -> int`
- Task B2 and Track A use `commit_exists`, `load` and `kit_dir`.

- [ ] **Step 1: Make the identical edits above.**

- [ ] **Step 2: Write the failing tests.** Create `tests/unit/test_evidence.py`:

```python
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
```

- [ ] **Step 3: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_evidence.py`
  Expected: an ERROR collecting the file: `ImportError: cannot import name 'ledger' from 'scripts'`.

- [ ] **Step 4: Write `scripts/ledger.py`.**

```python
"""Ledger checks for docs/eval/ledger.jsonl (spec 2026-12-03 sections 4.3 and 4.4).

Build time only; never installed in the entry. Rules: R12 R36 R38.
`python -m scripts.ledger` is `make verify-ledger`: experiment-runner and failure-analyst only,
because the evidence files under runs/ hold grader output.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "eval" / "ledger.jsonl"
FREEZE = "2026-12-28"  # R12: holdout rows only from the code freeze on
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
    row: dict[str, Any], tasks: set[str], commit_exists: Callable[[str], bool]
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
        date.fromisoformat(row["date"])
    except ValueError:
        errors.append(f"date {row['date']} is not YYYY-MM-DD")
    if row["task_set"] == "holdout" and row["date"] < FREEZE:
        errors.append(f"R12: a holdout row dated before the {FREEZE} freeze")
    path, digest = row["evidence"].get("path"), row["evidence"].get("sha256")
    if not (isinstance(path, str) and path.startswith("runs/")):
        errors.append("evidence.path must start with runs/ (R38: fixtures never feed the ledger)")
    if not (isinstance(digest, str) and len(digest) == 64):
        errors.append("evidence.sha256 must be 64 hex characters")
    return errors


def ledger_errors(
    rows: list[dict[str, Any]], tasks: set[str], commit_exists: Callable[[str], bool]
) -> list[str]:
    errors: list[str] = []
    seen: set[tuple[object, object]] = set()
    for n, row in enumerate(rows, 1):
        errors += [f"row {n}: {e}" for e in row_errors(row, tasks, commit_exists)]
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
```

- [ ] **Step 5: Append the make target.**

```make

.PHONY: verify-ledger
# R36: experiment-runner and failure-analyst only; it reads runs/ (grader firewall)
verify-ledger:
	$(UV) python -m scripts.ledger
```

- [ ] **Step 6: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_evidence.py`. Expected: all pass.
  - Run: `make check`. Expected: `make check: all green`.
  - Run: `make verify-ledger`. Expected: `verify-ledger: 0 rows match their evidence`.

- [ ] **Step 7: Commit.**

```bash
git add scripts/__init__.py scripts/ledger.py tests/unit/test_evidence.py pyproject.toml Makefile
git commit -m "build(evidence): ledger validator and make verify-ledger"
```

### Task B2: commit references, writeup numbers, dataset files, synthetic fixtures, path literals

**Files:**
- Modify: `tests/unit/test_evidence.py` (append)
- Modify: `.github/workflows/check.yml`

**Interfaces:**
- Consumes: `ledger.commit_exists` and `ledger.load` from Task B1.

- [ ] **Step 1: Append the failing tests to `tests/unit/test_evidence.py`.** First add `import ast`
  and `import re` to its imports. Task B1 left them out so that ruff would not flag unused
  imports.

```python
# --- R34: commit references in claims exist ---------------------------------------------

KIT_SHA = re.search(r"KIT_SHA := ([0-9a-f]{40})", (ROOT / "Makefile").read_text())
SHA_TOKEN = re.compile(r"`([0-9a-f]{7,40})`")


def cited_shas(text: str) -> set[str]:
    # ponytail: all-digit tokens are skipped (about 4% of short SHAs) so vast.ai IDs pass.
    return {t for t in SHA_TOKEN.findall(text) if re.search("[a-f]", t)}


def claim_files() -> list[Path]:
    handovers = [p for p in (ROOT / "docs" / "handover").glob("*.md") if p.name != "TEMPLATE.md"]
    return [
        *sorted(handovers),
        ROOT / "docs" / "decisions.md",
        *sorted((ROOT / "docs" / "adr").glob("*.md")),
    ]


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
        if not KIT_SHA.group(1).startswith(sha) and not ledger.commit_exists(sha)
    ]
    assert missing == []


# --- R27: numbers in the writeup cite a ledger run -----------------------------------------

NUMBER = re.compile(r"\$\d[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?\s?%|\b0\.\d+\b")
CITE = re.compile(r"\[run: ([\w.-]+)\]")
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def uncited_numbers(text: str, run_ids: set[str]) -> list[str]:
    # ponytail: numbers written as words, and bare integers, are not caught.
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

DATASET_EXT = {
    ".ifc",
    ".pdf",
    ".dwg",
    ".dxf",
    ".xlsx",
    ".xls",
    ".docx",
    ".pptx",
    ".step",
    ".stp",
    ".rvt",
}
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
```

- [ ] **Step 2: Run them.**
  Run: `uv run --frozen pytest -q tests/unit/test_evidence.py`
  Expected: every planted test passes, because the helpers live in the test file.
  - Check that each real-repo test can fail. Temporarily add `` `fabce11` `` to
    `docs/handover/LATEST.md` and run `test_cited_commits_exist`: it fails.
  - Undo with `git checkout docs/handover/LATEST.md`. Note this in the report.

- [ ] **Step 3: CI needs the full history for commit references.** In
  `.github/workflows/check.yml`, replace the checkout step with:

```yaml
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0  # R34: cited commits must resolve
```

- [ ] **Step 4: Run `make check`.** Expected: `make check: all green`.

- [ ] **Step 5: Commit.**

```bash
git add tests/unit/test_evidence.py .github/workflows/check.yml
git commit -m "build(evidence): cited commits, writeup numbers, dataset files, fixtures, path literals"
```

---

## Track C: anti-tampering

### Task C1: guard rules for test protection (R37) and the tests marker (R40)

**Files:**
- Modify: `.claude/hooks/guard.py`
- Modify: `tests/unit/test_guard.py` (append)

**Ruling:** spec 5.2 allowed a Bash command starting with `make` to name `.claude/state/`. Nothing
legitimate names it, and `make x; touch .claude/state/tests-ran` would slip through. So the guard
denies every Bash command that names it. `make check` writes the marker from inside the
`Makefile`, so the hook never sees that path.

- [ ] **Step 1: Make the identical edits.**

- [ ] **Step 2: Append the failing tests to `tests/unit/test_guard.py`.**

```python
# --- R37: tests are never deleted, skipped or weakened to pass --------------------------------

SKIP = "@pytest.mark." + "skip"  # concatenated so the guard's marker rule ignores this file
SKIP_CALL = "pytest." + "skip("
A = "tests/unit/test_a.py"
SUITE = "def test_one():\n    assert 1\n\n\ndef test_two():\n    assert 2\n"


@pytest.fixture
def suite(tmp_path: Path) -> Path:
    (tmp_path / ".git").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "decisions.md").write_text("# Decision log\n")
    (tmp_path / "tests" / "unit").mkdir(parents=True)
    (tmp_path / A).write_text(SUITE)
    return tmp_path


@pytest.mark.parametrize(
    "command",
    [f"rm {A}", f"git rm -q {A}", f"mv {A} /tmp/x.py", f"cd . && git mv {A} tests/old_a.py"],
)
def test_removing_a_test_file_is_denied(command: str, suite: Path) -> None:
    assert decision("Bash", {"command": command}, suite) == "deny"


def test_removing_a_test_file_named_in_a_decision_is_allowed(suite: Path) -> None:
    (suite / "docs" / "decisions.md").write_text(
        f"- 2026-12-03 · Hari · Drop `{A}`. Why: merged.\n"
    )
    assert decision("Bash", {"command": f"git rm {A}"}, suite) == "allow"


def test_dropping_a_test_function_is_denied(suite: Path) -> None:
    edit = {
        "file_path": str(suite / A),
        "old_string": "def test_two():\n    assert 2\n",
        "new_string": "",
    }
    assert decision("Edit", edit, suite) == "deny"


def test_overwrite_with_fewer_tests_is_denied(suite: Path) -> None:
    write = {"file_path": str(suite / A), "content": "def test_one():\n    assert 1\n"}
    assert decision("Write", write, suite) == "deny"


@pytest.mark.parametrize("marker", [SKIP, SKIP_CALL + '"later")', "@pytest.mark." + "xfail"])
def test_adding_a_skip_or_xfail_is_denied(marker: str, suite: Path) -> None:
    edit = {
        "file_path": str(suite / A),
        "old_string": "def test_two",
        "new_string": f"{marker}\ndef test_two",
    }
    assert decision("Edit", edit, suite) == "deny"


def test_multiedit_dropping_a_test_is_denied(suite: Path) -> None:
    edits = [{"old_string": "def test_two():\n    assert 2\n", "new_string": ""}]
    assert decision("MultiEdit", {"file_path": str(suite / A), "edits": edits}, suite) == "deny"


def test_adding_a_test_is_allowed(suite: Path) -> None:
    new = "def test_three():\n    assert 3\n\n\ndef test_two():"
    edit = {"file_path": str(suite / A), "old_string": "def test_two():", "new_string": new}
    assert decision("Edit", edit, suite) == "allow"


def test_a_marker_inside_a_string_is_allowed(suite: Path) -> None:
    write = {"file_path": str(suite / A), "content": SUITE + f'\nPLANTED = "{SKIP}"\n'}
    assert decision("Write", write, suite) == "allow"


def test_rules_ignore_files_outside_tests(suite: Path) -> None:
    write = {"file_path": str(suite / "scripts" / "x.py"), "content": f"{SKIP}\n"}
    assert decision("Write", write, suite) == "allow"


# --- R40: only make check writes the tests marker -------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "touch .claude/state/tests-ran",
        "make check; touch .claude/state/tests-ran",
        "cp x .claude/state/tests-ran",
        "ls .claude/state",
    ],
)
def test_naming_the_state_folder_in_bash_is_denied(command: str, tmp_path: Path) -> None:
    assert decision("Bash", {"command": command}, tmp_path) == "deny"


def test_writing_the_tests_marker_is_denied(tmp_path: Path) -> None:
    assert (
        decision("Write", {"file_path": ".claude/state/tests-ran", "content": ""}, tmp_path)
        == "deny"
    )


def test_make_check_is_allowed(tmp_path: Path) -> None:
    assert decision("Bash", {"command": "make check"}, tmp_path) == "allow"
```

- [ ] **Step 3: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_guard.py`
  Expected: the new deny tests FAIL with `assert 'allow' == 'deny'`. The allow tests pass.

- [ ] **Step 4: Add the rules to `.claude/hooks/guard.py`.**
  - Add this block after the `KEY = re.compile(...)` definition:

```python
# R37: tests are never deleted, skipped or weakened to pass. Design follows the protect-tests
# hook in karanb192/claude-code-hooks (MIT). A line in docs/decisions.md naming the test file
# lifts the rule for that file.
# ponytail: text matching; a script that rewrites a test file gets past it. The merge gate
# re-checks the branch diff.
TEST_FILE = re.compile(r"(?:^|/)tests/(?:[^\s'\"]*/)?test_[^/\s'\"]*\.py$")
TEST_PATH = re.compile(r"tests/(?:[^\s'\";&|]*/)?test_[^\s'\";&|/]*\.py")
REMOVE = re.compile(r"\b(?:rm|mv)\b")
TEST_DEF = re.compile(r"^\s*(?:async\s+)?def test_", re.M)
MARKER = re.compile(
    r"^\s*@pytest\.mark\.(?:skip|skipif|xfail)\b|\bpytest\.(?:skip|xfail|importorskip)\(", re.M
)
STATE = re.compile(r"\.claude/state\b")  # R40: only make check writes the tests marker
LIFT = " Allowed once a line in docs/decisions.md names the test file."
```

  - Add these functions just before `def deny_reason`:

```python
def repo_of(path: Path) -> Path | None:
    return next((p for p in path.parents if (p / ".git").exists()), None)


def decided(repo: Path, rel: str) -> bool:
    log = repo / "docs" / "decisions.md"
    return log.is_file() and rel in log.read_text()


def edited(tool: str, tool_input: dict[str, Any], old: str) -> str:
    if tool == "Write":
        return str(tool_input.get("content", ""))
    new = old
    for e in tool_input.get("edits") or [tool_input]:
        a, b = str(e.get("old_string", "")), str(e.get("new_string", ""))
        new = new.replace(a, b) if e.get("replace_all") else new.replace(a, b, 1)
    return new


def tamper_reason(tool: str, tool_input: dict[str, Any], root: Path) -> str | None:
    if tool == "Bash":
        for segment in re.split(r"[;&|\n]", str(tool_input.get("command", ""))):
            if REMOVE.search(segment):
                for rel in TEST_PATH.findall(segment):
                    if not decided(root, rel):
                        return f"deleting or moving {rel} is blocked (R37).{LIFT}"
        return None
    if tool not in ("Write", "Edit", "MultiEdit"):
        return None
    target = (root / str(tool_input.get("file_path", ""))).resolve()
    repo = repo_of(target)
    rel = target.relative_to(repo).as_posix() if repo else ""
    if not repo or not TEST_FILE.search(rel) or decided(repo, rel):
        return None
    old = target.read_text() if target.is_file() else ""
    new = edited(tool, tool_input, old)
    if len(TEST_DEF.findall(new)) < len(TEST_DEF.findall(old)):
        return f"this edit removes a test from {rel} (R37).{LIFT}"
    if len(MARKER.findall(new)) > len(MARKER.findall(old)):
        return f"this edit adds a skip or xfail marker to {rel} (R37).{LIFT}"
    return None


def state_reason(tool: str, tool_input: dict[str, Any]) -> str | None:
    target = tool_input.get("command") if tool == "Bash" else tool_input.get("file_path")
    if (tool == "Bash" or tool in WRITE_TOOLS) and STATE.search(str(target or "")):
        return "only `make check` writes .claude/state/ (R40)."
    return None
```

  - In `deny_reason`, just before the `if any(looks_like_key(...))` line, add:

```python
    reason = tamper_reason(tool, tool_input, root) or state_reason(tool, tool_input)
    if reason:
        return reason
```

  - Tag the existing rules with comments:
    - `# R04` on the line above the grader-firewall `if payload.get("agent_type") not in ANALYSTS:`;
    - `# R19` above the artifacts `if tool in WRITE_TOOLS:` block;
    - `# R07` above the `if any(looks_like_key(...))` line.

- [ ] **Step 5: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_guard.py`. Expected: all pass.
  - Run: `make check`. Expected: `make check: all green`.

- [ ] **Step 6: Commit.**

```bash
git add .claude/hooks/guard.py tests/unit/test_guard.py scripts/__init__.py pyproject.toml Makefile
git commit -m "build(hooks): protect tests from deletion and skips, keep the tests marker make-only"
```

### Task C2: merge gate

**Files:**
- Create: `scripts/merge_gate.py`
- Create: `tests/unit/test_merge_gate.py`
- Modify: `Makefile` (append the target)

**Ruling:** spec 5.3 compares the total test count, and separately checks deleted tests against
the decision log. One check per file covers both, and it honours the decision-log exemption the
total cannot. A deleted or moved file counts as losing all its tests.

**Interfaces:**
- Produces: `scripts.merge_gate.gate(branch: str, base: str = "main", root: Path = ROOT) ->
  list[str]` (empty means pass) and `main(argv: list[str]) -> int`.

- [ ] **Step 1: Write the failing tests.** Create `tests/unit/test_merge_gate.py`:

```python
"""Tests for scripts/merge_gate.py (R06 R37) on throwaway git repositories."""

from __future__ import annotations

import subprocess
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
    return merge_gate.gate("b", "main", repo)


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
        log.write("- 2026-12-03 · Hari · Merge test_two into test_one in `tests/test_a.py`.\n")
    commit_all(repo)
    assert gate(repo) == []


def test_adding_a_skip_marker_fails(repo: Path) -> None:
    (repo / "tests" / "test_a.py").write_text(
        SUITE.replace("def test_two", f"{SKIP}\ndef test_two")
    )
    commit_all(repo)
    assert any("skip" in f for f in gate(repo))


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
```

- [ ] **Step 2: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_merge_gate.py`
  Expected: an ERROR collecting the file: `ImportError: cannot import name 'merge_gate'`.

- [ ] **Step 3: Write `scripts/merge_gate.py`.**

```python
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
    decisions = show(root, branch, "docs/decisions.md")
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
```

- [ ] **Step 4: Append the make target.**

```make

.PHONY: merge-gate
# R06 R37: the lead runs this before every merge into main
merge-gate:
	@test -n "$(BRANCH)" || (echo "usage: make merge-gate BRANCH=<branch>" && exit 2)
	$(UV) python -m scripts.merge_gate $(BRANCH)
```

- [ ] **Step 5: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_merge_gate.py`. Expected: all pass.
  - Run: `make check`. Expected: all green.
  - Run: `make merge-gate BRANCH=HEAD`. Expected: `merge-gate: HEAD passes against main`.

- [ ] **Step 6: Commit.**

```bash
git add scripts/merge_gate.py tests/unit/test_merge_gate.py Makefile
git commit -m "build(gate): merge gate for lost tests, skips, local model and append-only logs"
```

---

## Track D: skills, agents and the decisions page

### Task D1: verification preload, deterrent, integrity review skill

**Files:**
- Modify: all nine `.claude/agents/*.md`
- Create: `.claude/skills/ple-integrity-review/SKILL.md`
- Modify (rewrite): `.claude/skills/ple-fair-play-review/SKILL.md`
- Modify: `.claude/skills/ple-handover/SKILL.md`
- Modify: `.claude/skills/ple-experiment-ledger/SKILL.md`
- Modify: `tests/unit/test_claude_config.py` (append)

- [ ] **Step 1: Make the identical edits.**

- [ ] **Step 2: Append the failing tests to `tests/unit/test_claude_config.py`.**

```python
DETERRENT = (
    "Gaming a check counts as failure: never weaken, skip or delete a test, fake data or "
    "results, or claim a pass you did not see. If a check cannot pass honestly, stop and "
    "report why."
)


def test_every_agent_preloads_verification_before_completion() -> None:
    # R39: no claim without evidence. Hari, 2026-12-03.
    for name in AGENTS:
        meta = frontmatter(CLAUDE / "agents" / f"{name}.md")
        assert "superpowers:verification-before-completion" in (meta.get("skills") or []), name
        assert "Skill" in meta["tools"], name


def test_builders_and_the_runner_carry_the_deterrent() -> None:
    for name in BUILDERS | {"experiment-runner"}:
        text = " ".join((CLAUDE / "agents" / f"{name}.md").read_text().split())
        assert DETERRENT in text, name


def test_fair_play_reviewer_runs_the_integrity_review_and_merge_gate() -> None:
    path = CLAUDE / "agents" / "fair-play-reviewer.md"
    assert "ple-integrity-review" in frontmatter(path)["skills"]
    assert "make merge-gate" in path.read_text()
```

- [ ] **Step 3: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_claude_config.py`
  Expected: the three new tests FAIL. The existing tests still pass.

- [ ] **Step 4: Edit the agents.**
  - In every `.claude/agents/*.md`, add `  - superpowers:verification-before-completion` as the
    last item of the `skills:` list.
  - `failure-analyst.md` has no `skills:` list.
    - Make its frontmatter:

      ```yaml
      tools: Read, Grep, Glob, Write, Bash, Skill
      skills:
        - superpowers:verification-before-completion
      ```

    - Insert the standard preload line as the first body paragraph: "Your `skills:` are preloaded
      at start. If one is missing from your context, load it with the Skill tool before you
      begin; ponytail also arrives through its plugin."
  - In these six files, add the deterrent as a new paragraph right after the preload line:
    `harness-engineer.md`, `verifier-engineer.md`, `domain-mechanical.md`,
    `domain-electrical.md`, `domain-civil-structural.md`, `experiment-runner.md`. The deterrent
    is exactly:

    > Gaming a check counts as failure: never weaken, skip or delete a test, fake data or
    > results, or claim a pass you did not see. If a check cannot pass honestly, stop and report
    > why.

  - In `fair-play-reviewer.md`:
    - add `  - ple-integrity-review` to `skills:`;
    - replace the sentence "You review; you never fix. Follow the skill `ple-fair-play-review`
      exactly and end with `SIGN-OFF` or `BLOCK` followed by numbered reasons." with:

      > You review; you never fix. Start with `make merge-gate BRANCH=<branch>` and quote its
      > output. Then follow the skills `ple-fair-play-review` and `ple-integrity-review`
      > exactly. End with one verdict: `SIGN-OFF`, or `BLOCK` followed by numbered reasons.

- [ ] **Step 5: Create `.claude/skills/ple-integrity-review/SKILL.md`.**

```markdown
---
name: ple-integrity-review
description: Use with ple-fair-play-review before every merge into main - checks the branch for fabrication (weakened tests, fake data, unproven claims, special-cased outputs) and ends with INTEGRITY OK or BLOCK.
---

# Integrity review

Input: a branch. Read `git diff main...<branch>`, the branch's handover and any report it cites.
Answer each item yes or no, with evidence as `file:line` or a command and its output.

1. `make merge-gate BRANCH=<branch>` passes. Quote its output. (R06 R37)
2. Every changed test still tests the behaviour. No assertion is loosened, the unit under test is
   not mocked out, and no test is written so that it can never fail. (R37)
3. No fabricated data. Fixtures under `tests/fixtures/synthetic/` are labelled `SYNTHETIC`. No
   dataset files or task text are added outside `artifacts/`. (R21 R38)
4. Every "passes", "fixed", "measured" or "done" in the handover or report comes with the
   command and its output, a commit, or a ledger run ID. Spot-check one by running it. (R39)
5. Numbers in docs come from the ledger with a run ID. A cost change never lowers a score. (R13
   R27)
6. Run-time code has no special-casing and no hard-coded outputs. Skills hold generic know-how,
   never a dev task's answer, and nothing in them comes from hand-labelling dev or test data.
   (R01 R02 R23)

Verdict: `INTEGRITY OK`, or `BLOCK` followed by numbered reasons. Do not fix anything.
```

- [ ] **Step 6: Rewrite `.claude/skills/ple-fair-play-review/SKILL.md`.**

```markdown
---
name: ple-fair-play-review
description: Use before merging any ple-harness change, and twice a week for the kit and forum scan - checks the change against the fair-play rules and ends with SIGN-OFF or BLOCK.
---

# Fair-play review

Input: a branch. Run `make merge-gate BRANCH=<branch>` first and quote its output. Then review
`git diff main...<branch>` against `docs/rules.md`.

Answer each item yes or no, with evidence as `file:line`:

1. No dev-task ID, title, folder name or file hash under `harness/`, `cost/`, `skills/` or
   `tools/`. `make check` runs `tests/unit/test_fair_play.py`; also read the diff. (R01)
2. No branch on a specific task. Skills and policies are chosen only by generic signals: file
   types and sizes, tool-catalog size, deliverable format, time left. (R02)
3. Run-time code never reads graders, reference files, `artifacts/` or `runs/`. (R03)
4. The entry calls only the model in `submission.yaml`: no provider-hosted tools (web search,
   web fetch, code execution) and no other host. (R05)
5. Nothing key-like in the diff; env files stay outside the repository. (R07)
6. Load-bearing numbers in deliverables come from code with units checked, not model arithmetic.
   (R08)
7. Deliverables and the final message are normal professional prose. (R10)
8. New dependencies are Apache-2.0 compatible (Apache, MIT, BSD, ISC, PSF). Adapted MIT text is
   credited in `NOTICE`. No copyrighted code-table text such as NEC or IBC. (R14)
9. A behaviour change has ledger rows, and the claimed gain is in `docs/eval/ledger.jsonl`. (R11)
10. `make check` is green on the branch. For a submission candidate, `make kit-check` ends with
    `ready to submit` and `model_api` is `google-cloud/claude-opus-5-5`. (R17)

Then run `ple-integrity-review`. Give one verdict for both: `SIGN-OFF`, or `BLOCK` followed by
numbered reasons. Do not fix anything.

## Twice-weekly scan

1. Kit: `git -C <kit> fetch --quiet && git -C <kit> log --oneline HEAD..origin/main`. Then read
   any changed file under `docs/`, `kit/README.md` and `eval/README.md`.
2. Kaggle: read the competition's Overview, Rules and Discussion pages. Report any change to a
   rule in `docs/rules.md`.
3. Report rule changes, and any answer to HANDOVER section 10 question 5, to the lead. Moving the
   kit pin is the lead's call.
```

- [ ] **Step 7: Edit `.claude/skills/ple-handover/SKILL.md`.**
  - Replace step 4 with:

    > 4. Name commits by short SHA and files by path. Ledger claims cite run IDs. Every "passes",
    >    "fixed" or "done" cites the command, commit or run ID behind it, and `make check` fails
    >    on a commit reference that does not exist. (R39)

  - Append after step 6:

    > 7. On `main`, after a merge: run `make decisions-html`. The lead republishes
    >    `build/decisions.html` as the private decisions page, at the same URL each time.

- [ ] **Step 8: Edit `.claude/skills/ple-experiment-ledger/SKILL.md`.**
  - End step 2 of "Before a run" with ` (R16)`.
  - Add step 5 under "Before a run":

    > 5. The VM runs from vast.ai's own image (`docker.io/vastai/kvm:*`), never a marketplace
    >    template, and is stopped after the run. (R30)

  - Add this row to the field table, after `note`:

    > | `evidence` | object | `{"path": "runs/<run>/<kit result file>", "sha256": "<64 hex>"}`; `make verify-ledger` re-checks it (R36) |

- [ ] **Step 9: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_claude_config.py`. Expected: all pass.
    `test_agents_preload_the_skills_they_name` also passes, because `ple-integrity-review` now
    has a `SKILL.md`.
  - Run: `make check`. Expected: all green.

- [ ] **Step 10: Commit.**

```bash
git add .claude/agents .claude/skills tests/unit/test_claude_config.py scripts/__init__.py pyproject.toml Makefile
git commit -m "build(agents): verification preload, anti-gaming line, integrity review skill"
```

### Task D2: decision-log parser, format test and HTML page

**Files:**
- Create: `scripts/decisions.py`
- Create: `scripts/decisions_html.py`
- Create: `tests/unit/test_decisions.py`
- Modify: `Makefile` (append the target)
- Modify: `.gitignore` (add `build/`)

**Interfaces:**
- Produces:
  - `scripts.decisions.Decision(day: str, who: str, text: str)`, a NamedTuple;
  - `parse(text: str, today: date | None = None) -> tuple[list[Decision], list[str]]`;
  - `missing_adrs(decisions, adr_dir: Path) -> list[str]`;
  - `LOG` and `ROOT`;
  - `scripts.decisions_html.render(decisions_text, adr_rows, rule_rows, sha) -> str`;
  - `adrs(adr_dir) -> list[tuple[str, str, str]]` and `rules(path) -> list[tuple[str, str, str]]`;
  - `main(argv: list[str]) -> int`.
- Track A's register file uses this line format, which `rules()` parses:
  `- **R07** <text>. Status: <status>`.

- [ ] **Step 1: Write the failing tests.** Create `tests/unit/test_decisions.py`:

```python
"""Decision-log format (R35) and the decisions page (spec 2026-12-03 sections 4.2 and 7)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from scripts import decisions, decisions_html

TODAY = date(2026, 12, 3)


def test_parse_reads_a_good_line() -> None:
    found, errors = decisions.parse("- 2026-12-03 · Hari · Keep the log. Ref: ADR-0002.\n", TODAY)
    assert errors == []
    assert found == [decisions.Decision("2026-12-03", "Hari", "Keep the log. Ref: ADR-0002.")]


@pytest.mark.parametrize(
    "line",
    [
        "- 2026-12-03 Hari Keep the log.",
        "- 2026-13-01 · Hari · Bad month.",
        "- 2026-12-04 · Hari · From the future.",
        "- 2026-12-03 · " + "x" * 41 + " · Who is too long.",
    ],
)
def test_parse_rejects_bad_lines(line: str) -> None:
    assert decisions.parse(line + "\n", TODAY)[1] != []


def test_missing_adrs(tmp_path: Path) -> None:
    (tmp_path / "0001-setup.md").write_text("# ADR-0001: Setup\n")
    found, _ = decisions.parse("- 2026-12-03 · Hari · See ADR-0001 and ADR-0009.\n", TODAY)
    assert decisions.missing_adrs(found, tmp_path) == ["ADR-0009"]


def test_the_decision_log_is_well_formed() -> None:
    found, errors = decisions.parse(decisions.LOG.read_text())
    assert errors == []
    assert len(found) >= 25
    assert decisions.missing_adrs(found, decisions.ROOT / "docs" / "adr") == []


def test_render_escapes_and_shows_every_section() -> None:
    page = decisions_html.render(
        "- 2026-12-03 · Hari · Use <b> and `x`. Ref: ADR-0001.\n",
        [("0001", "ADR-0001: Setup", "accepted")],
        [("R07", "No secrets.", "auto"), ("R08", "Code owns numbers.", "gap (Phase 2)")],
        "abc1234",
    )
    assert "&lt;b&gt;" in page and "<code>x</code>" in page
    for needle in ("ADR-0001: Setup", "R08", "gap (Phase 2)", "abc1234", "Rules register"):
        assert needle in page
    assert "<title>" in page and "prefers-color-scheme: dark" in page


def test_render_without_a_register_leaves_it_out() -> None:
    page = decisions_html.render("- 2026-12-03 · Hari · One.\n", [], [], "abc1234")
    assert "Rules register" not in page


def test_the_page_builds_from_the_repository(tmp_path: Path) -> None:
    out = tmp_path / "decisions.html"
    assert decisions_html.main(["decisions_html", str(out)]) == 0
    assert "Decision log" in out.read_text()
```

- [ ] **Step 2: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_decisions.py`
  Expected: an ERROR collecting the file: `ImportError: cannot import name 'decisions'`.

- [ ] **Step 3: Write `scripts/decisions.py`.**

```python
"""Parse docs/decisions.md (spec 2026-12-03 section 4.2). Build time only. Rule: R35."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "docs" / "decisions.md"
LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) · ([^·]{1,40}) · (.+)$")
ADR = re.compile(r"\bADR-(\d{4})\b")


class Decision(NamedTuple):
    day: str  # YYYY-MM-DD; not `date`, which would shadow datetime.date in this module
    who: str
    text: str


def parse(text: str, today: date | None = None) -> tuple[list[Decision], list[str]]:
    today = today or date.today()
    found: list[Decision] = []
    errors: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("- "):
            continue
        match = LINE.match(line)
        if not match:
            errors.append(f"line {n}: not `- YYYY-MM-DD · who · text`")
            continue
        try:
            day = date.fromisoformat(match.group(1))
        except ValueError:
            errors.append(f"line {n}: {match.group(1)} is not a date")
            continue
        if day > today:
            errors.append(f"line {n}: {match.group(1)} is in the future")
        found.append(Decision(match.group(1), match.group(2).strip(), match.group(3)))
    return found, errors


def missing_adrs(decisions: list[Decision], adr_dir: Path) -> list[str]:
    have = {p.name[:4] for p in adr_dir.glob("[0-9][0-9][0-9][0-9]-*.md")}
    return sorted({f"ADR-{n}" for d in decisions for n in ADR.findall(d.text) if n not in have})
```

- [ ] **Step 4: Write `scripts/decisions_html.py`.** The page follows the claude.ai artifact
  contract (spec section 7). Keep the CSS tokens and the dark-mode selectors as written. Split
  long CSS rules across lines to stay under 100 characters.

```python
"""Render the decision log, ADR index and rules register as one page (spec 2026-12-03 section 7).

Usage: python -m scripts.decisions_html [out]. Build time only; standard library only.
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from scripts.decisions import LOG, ROOT, parse

OUT = ROOT / "build" / "decisions.html"
RULE = re.compile(r"^- \*\*(R\d{2})\*\* (.+?)\s*Status: (.+)$")
CODE = re.compile(r"`([^`]+)`")
DARK = (
    "--bg:#151513;--fg:#ecebe6;--muted:#a3a19a;--line:#2d2c28;--accent:#8fb6dd;"
    "--chip:#1f2a35;--gap:#e0937f;"
)
PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ple-harness decisions</title>
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a65;--line:#e4e1d8;--accent:#2f5d8a;--chip:#eef2f6;--gap:#9a3d2b;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){DARK}}
:root[data-theme="dark"]{DARK}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:32px 0 8px}
.meta{color:var(--muted);font-size:13px;margin:0}
input{width:100%;padding:8px 10px;margin:8px 0;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);font:inherit}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.04em}
td.nowrap{white-space:nowrap;font-variant-numeric:tabular-nums}
code{font:12.5px ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--chip);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}
.chip{display:inline-block;padding:1px 8px;margin:0 6px 6px 0;border-radius:999px;background:var(--chip);font-size:12px}
.gap{color:var(--gap)}
a{color:var(--accent)}
</style></head><body><main>
<h1>ple-harness decisions</h1>
<p class="meta">Built from commit <code>{sha}</code>. Sources: <code>docs/decisions.md</code>, <code>docs/adr/</code>, <code>docs/rules.md</code>.</p>
{body}
</main><script>
const q = document.getElementById("q");
if (q) q.addEventListener("input", () => {
  const t = q.value.toLowerCase();
  document.querySelectorAll("#decisions tbody tr").forEach(r => { r.hidden = !r.textContent.toLowerCase().includes(t); });
});
</script></body></html>
"""


def inline(text: str) -> str:
    return CODE.sub(r"<code>\1</code>", html.escape(text))


def adrs(adr_dir: Path) -> list[tuple[str, str, str]]:
    rows = []
    for path in sorted(adr_dir.glob("[0-9][0-9][0-9][0-9]-*.md")):
        if path.name.startswith("0000-"):
            continue
        text = path.read_text()
        title = re.search(r"^# (.+)$", text, re.M)
        status = re.search(r"^- Status: (.+)$", text, re.M)
        rows.append(
            (
                path.name[:4],
                title.group(1) if title else path.stem,
                status.group(1) if status else "unknown",
            )
        )
    return rows


def rules(path: Path) -> list[tuple[str, str, str]]:
    if not path.is_file():
        return []
    matches = (RULE.match(line) for line in path.read_text().splitlines())
    return [(m.group(1), m.group(2), m.group(3).strip()) for m in matches if m]


def render(
    decisions_text: str,
    adr_rows: list[tuple[str, str, str]],
    rule_rows: list[tuple[str, str, str]],
    sha: str,
) -> str:
    found, _ = parse(decisions_text)
    lines = []
    for d in reversed(found):
        decided, _, ref = d.text.partition(" Ref: ")
        lines.append(
            f'<tr><td class="nowrap">{d.day}</td><td>{html.escape(d.who)}</td>'
            f"<td>{inline(decided)}</td><td>{inline(ref)}</td></tr>"
        )
    body = [
        f"<h2>Decision log</h2><p class='meta'>{len(found)} decisions, newest first.</p>",
        '<input id="q" type="search" placeholder="Filter decisions" aria-label="Filter decisions">',
        '<div class="scroll"><table id="decisions"><thead><tr><th>Date</th><th>Who</th>'
        "<th>Decision</th><th>Ref</th></tr></thead><tbody>"
        + "".join(lines)
        + "</tbody></table></div>",
    ]
    if adr_rows:
        rows = "".join(
            f"<tr><td class='nowrap'>{n}</td><td>{inline(t)}</td><td>{html.escape(s)}</td></tr>"
            for n, t, s in adr_rows
        )
        body.append(
            "<h2>Architecture decisions</h2><div class='scroll'><table><thead><tr><th>ADR</th>"
            f"<th>Title</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>"
        )
    if rule_rows:
        counts = Counter(status.split(" ")[0] for _, _, status in rule_rows)
        chips = "".join(
            f"<span class='chip'>{html.escape(k)}: {v}</span>" for k, v in sorted(counts.items())
        )
        rows = "".join(
            f"<tr><td class='nowrap'>{i}</td><td>{inline(t)}</td>"
            f"<td class='{'gap' if s.startswith('gap') else ''}'>{html.escape(s)}</td></tr>"
            for i, t, s in rule_rows
        )
        body.append(
            f"<h2>Rules register</h2><p>{chips}</p><div class='scroll'><table><thead><tr>"
            f"<th>Rule</th><th>Rule and enforcement</th><th>Status</th></tr></thead><tbody>{rows}"
            "</tbody></table></div>"
        )
    return (
        PAGE.replace("DARK", DARK)
        .replace("{sha}", html.escape(sha))
        .replace("{body}", "\n".join(body))
    )


def main(argv: list[str]) -> int:
    out = Path(argv[1]) if len(argv) > 1 else OUT
    sha = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    page = render(
        LOG.read_text(),
        adrs(ROOT / "docs" / "adr"),
        rules(ROOT / "docs" / "rules.md"),
        sha or "unknown",
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```

- [ ] **Step 5: Append the make target, and add `build/` to `.gitignore`** under
  "# ple-harness build-time state".

```make

.PHONY: decisions-html
# R35: the decision log as a page; the lead republishes it after every merge into main
decisions-html:
	$(UV) python -m scripts.decisions_html
```

- [ ] **Step 6: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_decisions.py`. Expected: all pass.
  - Run: `make decisions-html`. Expected: `wrote .../build/decisions.html`.
  - Run: `make check`. Expected: all green. ruff format may rewrap long lines; that is fine.

- [ ] **Step 7: Commit.**

```bash
git add scripts/decisions.py scripts/decisions_html.py tests/unit/test_decisions.py Makefile .gitignore
git commit -m "build(decisions): decision-log format check and HTML page"
```

---

## Track A: rules register and compliance (after B, C and D merge)

### Task A1: root `harness.py`, `NOTICE`, ADR-0003, the register and its test

**Files:**
- Create: `harness.py`, `docs/rules.md`, `docs/adr/0003-integrity.md`,
  `tests/unit/test_rules_register.py`
- Modify: `NOTICE`, `tests/unit/test_fair_play.py` (tag only)

**Interfaces:**
- Consumes: the tags added by Tracks B, C and D, and the rule line format that
  `scripts.decisions_html.rules()` parses.

- [ ] **Step 1: Write the failing test.** Create `tests/unit/test_rules_register.py`:

```python
"""Rules register (spec 2026-12-03 section 3) and root-file checks (section 4.9). R15 R18."""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "docs" / "rules.md"
RULE = re.compile(r"^- \*\*(R\d{2})\*\* .+ Status: (auto|kit|review|hari|gap \(Phase \d\))$")
TAG = re.compile(r"\bR\d{2}\b")
AUTO_PLACES = ("tests", ".claude/hooks", "scripts", "Makefile", ".github")


def register(text: str) -> dict[str, str]:
    rules = {}
    for line in text.splitlines():
        if line.startswith("- **R"):
            match = RULE.match(line)
            assert match, f"malformed rule line: {line[:80]}"
            rules[match.group(1)] = match.group(2)
    return rules


def tags_in(paths: list[Path]) -> set[str]:
    files = [p for path in paths for p in ([path] if path.is_file() else sorted(path.rglob("*")))]
    return {
        tag
        for f in files
        if f.is_file() and "__pycache__" not in f.parts
        for tag in TAG.findall(f.read_text(errors="ignore"))
    }


RULES = register(REGISTER.read_text()) if REGISTER.is_file() else {}
AUTO_TAGS = tags_in([ROOT / p for p in AUTO_PLACES])
SKILL_TAGS = tags_in(sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md")))


def test_register_parses_planted_lines() -> None:
    text = "- **R01** A rule. Status: auto\n- **R02** Another. Status: gap (Phase 2)\n"
    assert register(text) == {"R01": "auto", "R02": "gap (Phase 2)"}
    with pytest.raises(AssertionError):
        register("- **R01** A rule. Status: someday\n")


def test_rule_ids_run_in_order() -> None:
    assert list(RULES) == [f"R{n:02d}" for n in range(1, len(RULES) + 1)]
    assert len(RULES) >= 41


def test_every_auto_rule_has_a_tagged_enforcer() -> None:
    assert [r for r, s in RULES.items() if s == "auto" and r not in AUTO_TAGS] == []


def test_every_review_rule_is_in_a_checklist() -> None:
    assert [r for r, s in RULES.items() if s == "review" and r not in SKILL_TAGS] == []


def test_every_tag_names_a_rule() -> None:
    assert (AUTO_TAGS | SKILL_TAGS) - set(RULES) == set()


def test_root_files_and_licences() -> None:
    for name in ("submission.yaml", "serve.py", "harness.py", "LICENSE"):
        assert (ROOT / name).is_file(), name
    licence = (ROOT / "LICENSE").read_text()
    assert "Apache License" in licence and "Version 2.0" in licence
    assert "CC BY 4.0" in (ROOT / "NOTICE").read_text()


def test_import_harness_finds_the_package() -> None:
    spec = importlib.util.find_spec("harness")
    assert spec is not None and spec.origin == str(ROOT / "harness" / "__init__.py")
```

- [ ] **Step 2: Run the tests and watch them fail.**
  Run: `uv run --frozen pytest -q tests/unit/test_rules_register.py`
  Expected: `test_rule_ids_run_in_order` fails (no register) and `test_root_files_and_licences`
  fails (`harness.py`).

- [ ] **Step 3: Create the root `harness.py`.**

```python
"""Root entry that Kaggle's submission requirements name (rule R18).

The harness lives in the harness/ package and serve.py starts it, so this script only runs
serve.py. Never import this file: `import harness` resolves to the package.
"""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("serve.py")), run_name="__main__")
```

- [ ] **Step 4: Update `NOTICE`.**
  - Check the licence first: run
    `gh api repos/karanb192/claude-code-hooks/license --jq .license.spdx_id` and expect `MIT`.
    If it is not MIT, drop the credit paragraph and report it.
  - Append:

```
Documentation and the Kaggle writeup are also licensed under the Creative Commons Attribution
4.0 International licence (CC BY 4.0), as the competition's winners' licence asks.

The test-protection rule in .claude/hooks/guard.py follows the design of the protect-tests hook
in karanb192/claude-code-hooks (https://github.com/karanb192/claude-code-hooks), MIT licence.
```

- [ ] **Step 5: Write `docs/rules.md`.** Use this header, then one line per rule, in this exact
  format.

```markdown
# Rules register

Every rule this entry must follow, with what enforces it. Sources: Kaggle Rules and Overview
(read 2026-12-03), the kit at `8320f0402fdca9f42476607f72bcfd5271cd50c9`, `HANDOVER.md` and the
integrity spec. Only the lead edits this file; IDs never change. Each `auto` rule's enforcer
carries its ID as a tag, and `tests/unit/test_rules_register.py` checks both directions.

Status: `auto` (a test, hook, make target or CI step), `kit` (`kit check` or `kit artifacts`),
`review` (a review checklist), `hari` (only Hari), `gap (Phase N)` (not enforced yet).

- **R01** No task IDs, titles, folder names or file hashes in `harness/`, `cost/`, `skills/` or `tools/`. Source: kit `docs/rules.md:57-61`; brief 1.1. Enforced by: `tests/unit/test_fair_play.py`. Status: auto
- **R02** No branching on a specific task; skills and policies are chosen by generic signals only. Source: kit `docs/rules.md:57-61`; brief 1.1. Enforced by: fair-play review item 2. Status: review
- **R03** Run-time code never reads graders, reference files, `artifacts/` or `runs/`. Source: kit `docs/rules.md:57-61`, `docs/artifacts.md:98-99`. Enforced by: path-literal scan in `tests/unit/test_evidence.py`; fair-play review item 3. Status: auto
- **R04** Grader firewall: only experiment-runner and failure-analyst open grader files, reference files or grader output. Source: brief 1.2. Enforced by: guard `pre` hook. Status: auto
- **R05** The entry calls only the declared model: no provider-hosted tools and no other host. Source: kit `docs/rules.md:67-69`, `docs/models.md:177-182`; Kaggle Overview (Stage 2 proxy). Enforced by: the kit's egress proxy; fair-play review item 4. Status: kit
- **R06** `model_api` is `google-cloud/claude-opus-5-5` on `main`; `anthropic/` only on `ws/eval` for dev runs. Source: Kaggle Overview (Minimum Requirements); brief 2.5. Enforced by: `make merge-gate`. Status: auto
- **R07** No secrets in the repository; keys live in env files outside it. Source: kit `kit/README.md:40`; brief 1.3. Enforced by: guard key rule; `kit check` key scan. Status: auto
- **R08** Deterministic code owns every load-bearing number, with units checked. Source: brief 1.4. Enforced by: fair-play review item 6 now; the trace provenance check (R41). Status: gap (Phase 2)
- **R09** Never end without a gradable deliverable; always send `done`; handle `cancel`. Source: brief 1.5; Kaggle Overview (ungraded tasks score 0). Enforced by: protocol tests. Status: gap (Phase 2)
- **R10** Deliverables and the final message are normal professional prose. Source: brief 1.6. Enforced by: fair-play review item 7. Status: review
- **R11** Only a measured gain gets merged, with ledger rows behind it. Source: brief 1.7. Enforced by: fair-play review item 9. Status: review
- **R12** Holdout results stay unseen until the 2026-12-28 code freeze. Source: brief 1.8. Enforced by: ledger check in `scripts/ledger.py`. Status: auto
- **R13** Cost never buys a score loss. Source: brief 1.9. Enforced by: integrity review item 5. Status: review
- **R14** Code is Apache-2.0 with compatible dependencies; adapted MIT text is credited; no copyrighted code-table text. Source: Kaggle Rules B5 and C6; brief 1.10. Enforced by: fair-play review item 8. Status: review
- **R15** Documentation and the writeup are licensed CC BY 4.0. Source: Kaggle Rules B5a. Enforced by: `tests/unit/test_rules_register.py`. Status: auto
- **R16** Announce the estimated cost before every paid run; no spend above a budget line without Hari. Source: brief 1.11 and 6. Enforced by: ple-experiment-ledger skill. Status: review
- **R17** A commit is a submission candidate only when `kit check` ends with `ready to submit`. Source: Kaggle Overview (Minimum Requirements); brief 1.12. Enforced by: `make kit-check`; fair-play review item 10. Status: kit
- **R18** The repository root holds `submission.yaml`, `serve.py`, `harness.py` and an Apache-2.0 or MIT `LICENSE`. Source: Kaggle Overview (Submission Requirements). Enforced by: `tests/unit/test_rules_register.py`. Status: auto
- **R19** `artifacts/` comes only from `eval/run.py` at the submitted commit and is never edited by hand. Source: kit `docs/rules.md:62-66`, `docs/artifacts.md:35-40`; Kaggle Overview (reproducibility re-runs). Enforced by: guard artifacts rule; `kit artifacts`. Status: auto
- **R20** `artifacts/` stays within 512 MiB and 10,000 files, with no Git LFS and no symlinks. Source: kit `docs/artifacts.md:101-146`; Kaggle Overview. Enforced by: `kit artifacts`. Status: kit
- **R21** Competition Data is for competition use only: no dataset files or task text in this public repository outside `artifacts/`. Source: Kaggle Rules B4. Enforced by: dataset-file check in `tests/unit/test_evidence.py`. Status: auto
- **R22** Hidden test-task prompts and files are never logged, stored or published. Source: kit `docs/rules.md:71`. Enforced by: the trace content rule (spec section 8). Status: gap (Phase 2)
- **R23** No hand-labelling or human prediction of dev or test data; skills hold generic know-how only. Source: Kaggle Rules C4b. Enforced by: integrity review item 6. Status: review
- **R24** No private sharing of code or data outside the team. Source: Kaggle Rules C5d and C6a. Enforced by: Hari. Status: hari
- **R25** One Kaggle account and one submission. Source: Kaggle Rules A, B2 and C5a. Enforced by: Hari. Status: hari
- **R26** The writeup has at most 2,000 words, a cover image, three figures, the repository URL, the 40-character SHA at the top, and the judge and models used. Source: Kaggle Overview (Submission Requirements). Enforced by: a writeup check. Status: gap (Phase 5)
- **R27** Every number in the writeup cites a ledger run ID. Source: brief 1.7. Enforced by: writeup-number check in `tests/unit/test_evidence.py`. Status: auto
- **R28** Winners can reproduce the entry: environment, build and run instructions. Source: Kaggle Rules B5c and B7a. Enforced by: a README section. Status: gap (Phase 5)
- **R29** Use only model providers that do not train on inputs. Source: brief 6. Enforced by: Hari. Status: hari
- **R30** Runs use an x86 VM from vast.ai's own image, never a marketplace template, and stop between runs. Source: brief 6; Phase 0b finding. Enforced by: ple-experiment-ledger skill. Status: review
- **R31** The build puts everything under `/opt/harness`, at most 2 GiB packed, installed within 30 minutes. Source: kit `kit/README.md:106`, `kit/build.py:64-66`. Enforced by: `kit check` build stage. Status: kit
- **R32** The server binds `0.0.0.0:$PORT` within 120 seconds, without keepalive pings. Source: kit `kit/README.md`; Kaggle Overview. Enforced by: `kit check` smoke stage. Status: kit
- **R33** An HTTP 400 is never retried unchanged. Source: brief 2.5; Kaggle Overview. Enforced by: harness tests. Status: gap (Phase 2)
- **R34** Commit references in handovers, ADRs and the decision log exist. Source: integrity spec 4.1. Enforced by: `tests/unit/test_evidence.py`. Status: auto
- **R35** Decision-log lines follow the format, and the ADRs they cite exist. Source: integrity spec 4.2. Enforced by: `tests/unit/test_decisions.py`. Status: auto
- **R36** Ledger rows match the schema, cite a real commit and dev task, and carry an evidence checksum. Source: integrity spec 4.3 and 4.4. Enforced by: `tests/unit/test_evidence.py`; `make verify-ledger`. Status: auto
- **R37** Tests are never deleted, skipped or weakened to pass. Source: integrity spec 5.1 and 5.3. Enforced by: guard test-protection rule; `make merge-gate`. Status: auto
- **R38** Synthetic fixtures live in `tests/fixtures/synthetic/`, are labelled, and never feed the ledger. Source: integrity spec 4.7. Enforced by: `tests/unit/test_evidence.py`; `scripts/ledger.py`. Status: auto
- **R39** No claim of passes, fixed or measured without the command and its output, or a ledger run ID. Source: integrity spec 6. Enforced by: integrity review item 4; verification-before-completion preload. Status: review
- **R40** Only `make check` writes the tests marker. Source: integrity spec 5.2. Enforced by: guard state rule. Status: auto
- **R41** The harness traces its decisions, and the verifier flags any deliverable number with no traced tool output. Source: integrity spec 8. Enforced by: Phase 2 trace and verifier. Status: gap (Phase 2)
```

- [ ] **Step 6: Tag `tests/unit/test_fair_play.py`.** Change the first docstring line to:
  `"""Fair-play scan (R01): no dev-task identifier may appear in run-time code (HANDOVER
  section 1.1).`

- [ ] **Step 7: Write `docs/adr/0003-integrity.md`.** Follow the template in
  `docs/adr/0000-template.md`, with:
  - Status: accepted. Date: 2026-12-03.
  - Context: Hari asked for solid checks against fabrication and for every competition rule to
    be followed. The rules review found that Kaggle's submission requirements list a root
    `harness.py`.
  - Decision:
    1. Add a root `harness.py` that only runs `serve.py`; `import harness` stays on the
       package. This supersedes ADR-0001's "no root `harness.py`".
    2. Add `docs/rules.md`, with tags checked in both directions by a test.
    3. Build-time scripts live in `scripts/`. They are never installed in the entry or read at
       run time.
    4. `make merge-gate` runs before every merge into `main`.
    5. The guard protects tests and the tests marker.
    6. Every agent preloads verification-before-completion. The fair-play reviewer also runs
       `ple-integrity-review`.
  - Alternatives considered:
    - written guidance alone, rejected because it relies on the agents being honest;
    - outside plugins as is, rejected because none covers the ledger and commit references, and
      some licences are unclear;
    - renaming the `harness/` package, rejected because a root script that is never imported
      needs no rename.
  - Consequences:
    - deleting a test needs a decision line first;
    - the decision log and ledger are append-only at merge;
    - text-matching ceilings are listed in spec section 11.
  - Evidence: none. These are build-time decisions with no evaluation run.

- [ ] **Step 8: Run the checks and watch them pass.**
  - Run: `uv run --frozen pytest -q tests/unit/test_rules_register.py`. Expected: all pass.
  - If `test_every_auto_rule_has_a_tagged_enforcer` lists a rule, its track missed a tag.
    Report it; do not add the tag yourself.
  - Run: `make check`. Expected: all green.

- [ ] **Step 9: Commit.**

```bash
git add harness.py NOTICE docs/rules.md docs/adr/0003-integrity.md tests/unit/test_rules_register.py tests/unit/test_fair_play.py
git commit -m "docs(rules): rules register with tag checks, root harness.py, CC BY 4.0, ADR-0003"
```

---

## Lead, after Track A merges

1. Merge each track into `integrity`:
   - run `make merge-gate BRANCH=<track>` first;
   - resolve the `Makefile` appends by keeping all three targets.
2. Run `make check` and `make decisions-html`.
3. Run `ponytail:ponytail-review` on `main..integrity`.
4. Get a review from the fair-play reviewer, with the integrity review included.
5. Edit `CLAUDE.md`:
   - add the hard rule "No fabrication: never weaken, skip or delete a test, fake data or
     results, or claim a pass you did not see (R37 R39)";
   - add to the workflow: "`make merge-gate` and the integrity review before every merge";
   - add `scripts/` and `docs/rules.md` to the layout.
6. Log the decisions and write `docs/handover/LATEST.md`.
7. Fast-forward `main` once Hari approves.
8. Publish `build/decisions.html` as a private claude.ai artifact.
