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
