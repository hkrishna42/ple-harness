"""Rules register (spec 2026-12-03 section 3) and root-file checks (section 4.9). R15 R18."""

from __future__ import annotations

import ast
import importlib.util
import io
import re
import tokenize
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


def file_tags(f: Path) -> set[str]:
    """R-tags a file declares on purpose: comments, docstrings, or (SKILL.md) its whole text."""
    text = f.read_text(errors="ignore")
    if f.name == "SKILL.md":
        return set(TAG.findall(text))
    if f.suffix == ".py":
        try:
            tree = ast.parse(text)
            comments = [
                t.string
                for t in tokenize.generate_tokens(io.StringIO(text).readline)
                if t.type == tokenize.COMMENT
            ]
        except (SyntaxError, tokenize.TokenError):
            return set()
        nodes = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        docs = [ast.get_docstring(n) or "" for n in ast.walk(tree) if isinstance(n, nodes)]
        return set(TAG.findall("\n".join(comments + docs)))
    if f.name == "Makefile" or f.suffix in (".yml", ".yaml"):
        return {
            t
            for line in text.splitlines()
            if "#" in line
            for t in TAG.findall(line.split("#", 1)[1])
        }
    return set()


def tags_in(paths: list[Path]) -> set[str]:
    files = [p for path in paths for p in ([path] if path.is_file() else sorted(path.rglob("*")))]
    return {
        tag
        for f in files
        if f.is_file() and "__pycache__" not in f.parts and "fixtures" not in f.parts
        for tag in file_tags(f)
    }


RULES = register(REGISTER.read_text()) if REGISTER.is_file() else {}
AUTO_TAGS = tags_in([ROOT / p for p in AUTO_PLACES])
SKILL_TAGS = tags_in(sorted((ROOT / ".claude" / "skills").glob("*/SKILL.md")))


def test_register_parses_planted_lines() -> None:
    text = "- **R01** A rule. Status: auto\n- **R02** Another. Status: gap (Phase 2)\n"
    assert register(text) == {"R01": "auto", "R02": "gap (Phase 2)"}
    with pytest.raises(AssertionError):
        register("- **R01** A rule. Status: someday\n")


def test_a_tag_inside_a_string_counts_nothing(tmp_path: Path) -> None:
    code = tmp_path / "x.py"
    code.write_text('X = "R' + '07"\n')
    assert tags_in([code]) == set()


def test_a_tag_in_a_comment_or_docstring_counts(tmp_path: Path) -> None:
    code = tmp_path / "x.py"
    code.write_text("# R" + '07\nX = 1\n\n\ndef f() -> None:\n    """R' + '08."""\n')
    assert tags_in([code]) == {"R07", "R08"}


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
