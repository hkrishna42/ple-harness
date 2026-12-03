"""Render the decision log, ADR index and rules register as one page (spec 2026-12-03 section 7).

Usage: python -m scripts.decisions_html [out]. Build time only; standard library only.
Rule: R35. The page follows the artifact contract: no document wrapper tags.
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
    "--chip:#1f2a35;--gap:#e0937f;color-scheme:dark;"
)
FONTS = (
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono"
    "&family=IBM+Plex+Sans:wght@400;600&display=swap"
)
PAGE = """<title>ple-harness decisions</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="FONTS">
<style>
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a65;--line:#e4e1d8;--accent:#2f5d8a;
--chip:#eef2f6;--gap:#9a3d2b;
--sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
--mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){DARK}}
:root[data-theme="dark"]{DARK}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 var(--sans)}
main{max-width:1100px;margin:0 auto;padding-block:24px 48px;
padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px))}
h1,h2{text-wrap:balance}
h1{font-size:22px;margin:0 0 4px}h2{font-size:17px;margin:32px 0 8px}
.meta{color:var(--muted);font-size:13px;margin:0}
input{width:100%;padding:8px 10px;margin:8px 0;border:1px solid var(--line);
border-radius:6px;background:var(--bg);color:var(--fg);font:inherit}
input:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-weight:600;font-size:12px;text-transform:uppercase;
letter-spacing:.04em}
td.nowrap{white-space:nowrap;font:12.5px var(--mono);font-variant-numeric:tabular-nums}
code{font:12.5px var(--mono);background:var(--chip);padding:1px 4px;border-radius:4px;
overflow-wrap:anywhere}
.chip{display:inline-block;padding:1px 8px;margin:0 6px 6px 0;border-radius:999px;
background:var(--chip);font-size:12px}
.gap{color:var(--gap)}
a{color:var(--accent)}
</style>
<main>
<h1>ple-harness decisions</h1>
<p class="meta">Built from commit <code>{sha}</code>. Sources: <code>docs/decisions.md</code>,
<code>docs/adr/</code>, <code>docs/rules.md</code>.</p>
{body}
</main>
<script>
const q = document.getElementById("q");
if (q) q.addEventListener("input", () => {
  const t = q.value.toLowerCase();
  document.querySelectorAll("#decisions tbody tr").forEach(r => {
    r.hidden = !r.textContent.toLowerCase().includes(t);
  });
});
</script>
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
        .replace("FONTS", FONTS)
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
    rows = rules(ROOT / "docs" / "rules.md")
    page = render(LOG.read_text(), adrs(ROOT / "docs" / "adr"), rows, sha or "unknown")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
