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
    assert "<html" not in page and "viewport-fit-sides" in page


def test_render_without_a_register_leaves_it_out() -> None:
    page = decisions_html.render("- 2026-12-03 · Hari · One.\n", [], [], "abc1234")
    assert "Rules register" not in page


def test_the_page_builds_from_the_repository(tmp_path: Path) -> None:
    out = tmp_path / "decisions.html"
    assert decisions_html.main(["decisions_html", str(out)]) == 0
    assert "Decision log" in out.read_text()
