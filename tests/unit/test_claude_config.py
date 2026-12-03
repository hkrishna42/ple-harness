"""Checks that .claude/ config, CI and templates match what guard.py and the brief expect."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import yaml

from scripts import merge_gate

ROOT = Path(__file__).resolve().parents[2]
CLAUDE = ROOT / ".claude"


def test_settings_register_every_guard_event() -> None:
    hooks = json.loads((CLAUDE / "settings.json").read_text())["hooks"]
    expected = {"PreToolUse": "pre", "PostToolUse": "post", "SessionStart": "start", "Stop": "stop"}
    for event, arg in expected.items():
        commands = [h["command"] for group in hooks[event] for h in group["hooks"]]
        assert any(f'guard.py" {arg}' in c for c in commands), event
    first = {e: [h["command"] for g in hooks[e] for h in g["hooks"]][0] for e in expected}
    assert "|| true" not in first["PreToolUse"]  # pre fails closed
    assert "|| true" in first["Stop"]  # a broken launcher must not trap the session
    pre_matcher = hooks["PreToolUse"][0]["matcher"]
    assert set(pre_matcher.split("|")) >= {"Read", "Write", "Edit", "Grep", "Glob", "Bash"}


AGENTS = {
    "harness-engineer",
    "verifier-engineer",
    "domain-mechanical",
    "domain-electrical",
    "domain-civil-structural",
    "experiment-runner",
    "failure-analyst",
    "fair-play-reviewer",
    "writeup-author",
}


def frontmatter(path: Path) -> dict[str, Any]:
    _, head, _ = path.read_text().split("---\n", 2)
    data: dict[str, Any] = yaml.safe_load(head)
    return data


def test_agents_have_matching_frontmatter() -> None:
    files = {p.stem: p for p in (CLAUDE / "agents").glob("*.md")}
    assert set(files) == AGENTS
    for name, path in files.items():
        meta = frontmatter(path)
        assert meta["name"] == name
        assert meta["description"].startswith("Use ")
        assert "Read" in meta["tools"]


BUILDERS = {a for a in AGENTS if a.endswith("-engineer") or a.startswith("domain-")}


def test_agents_preload_the_skills_they_name() -> None:
    # Hari, 2026-11-16: skills such as ponytail must be actively used, not just mentioned.
    # A subagent sees a skill only if `skills:` preloads it (docs: code.claude.com sub-agents).
    for name in AGENTS:
        path = CLAUDE / "agents" / f"{name}.md"
        meta = frontmatter(path)
        skills = set(meta.get("skills") or [])
        assert not skills or "Skill" in meta["tools"], name  # fallback if a preload is missing
        if name in BUILDERS:
            assert {"ponytail:ponytail", "superpowers:test-driven-development"} <= skills, name
        named = set(re.findall(r"\bple-[a-z-]+[a-z]", path.read_text())) - {"ple-harness"}
        assert named <= skills, name
        for skill in {s for s in skills if ":" not in s}:
            assert (CLAUDE / "skills" / skill / "SKILL.md").is_file(), skill


def test_firewall_analysts_are_real_agents() -> None:
    spec = importlib.util.spec_from_file_location("guard", CLAUDE / "hooks" / "guard.py")
    assert spec is not None and spec.loader is not None
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    assert guard.ANALYSTS <= AGENTS


def test_reviewer_cannot_edit() -> None:
    tools = frontmatter(CLAUDE / "agents" / "fair-play-reviewer.md")["tools"]
    assert "Edit" not in tools and "Write" not in tools


SKILLS = {
    "ple-handover",
    "ple-experiment-ledger",
    "ple-fair-play-review",
    "ple-integrity-review",
    "ple-kit-checks",
    "ple-runtime-skill-authoring",
}


def test_skills_have_matching_frontmatter() -> None:
    dirs = {p.parent.name: p for p in (CLAUDE / "skills").glob("*/SKILL.md")}
    assert set(dirs) == SKILLS
    for name, path in dirs.items():
        meta = frontmatter(path)
        assert meta["name"] == name
        assert meta["description"].startswith("Use ")


def test_templates_exist() -> None:
    assert (ROOT / "docs" / "handover" / "TEMPLATE.md").is_file()
    assert (ROOT / "docs" / "adr" / "0000-template.md").is_file()


def test_ci_runs_make_check() -> None:
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "check.yml").read_text())
    steps = workflow["jobs"]["check"]["steps"]
    assert any(step.get("run") == "make check" for step in steps)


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
    for name in BUILDERS | {"experiment-runner", "writeup-author"}:
        text = " ".join((CLAUDE / "agents" / f"{name}.md").read_text().split())
        assert DETERRENT in text, name


def test_fair_play_reviewer_runs_the_integrity_review_and_merge_gate() -> None:
    path = CLAUDE / "agents" / "fair-play-reviewer.md"
    assert "ple-integrity-review" in frontmatter(path)["skills"]
    assert "make merge-gate" in path.read_text()


def test_make_check_cannot_be_faked() -> None:
    # R40: one && chain and override UV, so -i, -e or UV=... cannot fake the marker.
    done = subprocess.run(
        ["make", "-n", "check", "UV=true"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    assert "uv run --frozen ruff check" in done.stdout
    logical = done.stdout.replace("\\\n", " ").splitlines()
    assert any("pytest" in ln and "touch .claude/state/tests-ran" in ln for ln in logical)


def test_guard_and_merge_gate_twin_patterns_match() -> None:
    spec = importlib.util.spec_from_file_location("guard", CLAUDE / "hooks" / "guard.py")
    assert spec is not None and spec.loader is not None
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    assert guard.TEST_DEF.pattern == merge_gate.TEST_DEF.pattern
    assert guard.MARKER.pattern == merge_gate.MARKER.pattern
