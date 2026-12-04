"""Fixed task sets (HANDOVER.md 5.2): docs/eval/task_sets.yaml is a reproducible build."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import yaml

from scripts import ledger, task_sets

ROOT = Path(__file__).resolve().parents[2]
TASK_SETS = ROOT / "docs" / "eval" / "task_sets.yaml"


def committed() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(TASK_SETS.read_text())
    return data


def test_committed_file_is_a_fresh_build() -> None:
    assert TASK_SETS.read_text() == task_sets.render(*task_sets.source())


def test_sizes_and_coverage() -> None:
    sets = committed()
    holdout, tuning, opus = sets["holdout"], sets["tuning"], sets["opus-subset"]
    assert (len(holdout), len(tuning), len(opus)) == (10, 19, 8)
    assert all(isinstance(task, str) for task in holdout)
    assert set(holdout).isdisjoint(tuning)
    assert set(holdout) | set(tuning) == ledger.dev_task_ids()
    assert set(opus) <= set(tuning)


def test_domain_mixes() -> None:
    dev_set, _ = task_sets.source()
    domain = {t["id"]: t["domain"].split()[0] for t in dev_set["tasks"]}
    sets = committed()
    assert Counter(domain[t] for t in sets["holdout"]) == {
        "Electrical": 3,
        "Civil": 3,
        "Mechanical": 2,
        "Structural": 2,
    }
    assert Counter(domain[t] for t in sets["opus-subset"]) == {
        "Electrical": 3,
        "Mechanical": 2,
        "Civil": 2,
        "Structural": 1,
    }


def test_families_stay_whole() -> None:
    sets = committed()
    ids = sets["holdout"] + sets["tuning"]
    twins = [(a, b) for a in ids for b in ids if b.startswith(a + "-")]
    for a, b in twins:
        assert (a in sets["holdout"]) == (b in sets["holdout"]), (a, b)
        assert not {a, b} <= set(sets["opus-subset"]), (a, b)


def test_family_rule_on_a_synthetic_set(monkeypatch: pytest.MonkeyPatch) -> None:
    """SYNTHETIC. Family a/a-x sorts first but needs 2 places in a quota-1 cell: skipped whole."""
    key = task_sets.order_key
    assert key("a") < key("d") < key("b")  # so the skip branch really runs
    assert task_sets.family_key("a-x-y", ["a", "a-x", "a-x-y", "ab"]) == "a"
    assert task_sets.family_key("ab", ["a", "a-x", "a-x-y", "ab"]) == "ab"
    domain = "Civil engineering"
    monkeypatch.setattr(task_sets, "HOLDOUT", {domain: 1})
    monkeypatch.setattr(task_sets, "OPUS", {domain: 2})
    tasks = [{"id": i, "domain": domain, "grading": "checks"} for i in ("a", "a-x", "b", "d")]
    sets = task_sets.build({"tasks": tasks})
    assert sets["holdout"] == ["d"]
    assert sets["tuning"] == ["a", "a-x", "b"]
    assert len(sets["opus-subset"]) == 2 and "b" in sets["opus-subset"]
    with pytest.raises(ValueError):
        task_sets.build({"tasks": [*tasks, {"id": "e", "domain": domain, "grading": "vibes"}]})
