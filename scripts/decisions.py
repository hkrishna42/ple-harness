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
