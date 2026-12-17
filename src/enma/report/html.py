"""Self-contained HTML pages for full reports and counts-only summaries."""

from __future__ import annotations

from html import escape
from importlib.resources import files
from pathlib import Path

from enma.report.sections import render_sections
from enma.report.summary import summary_counts

_CSS = files(__package__).joinpath("assets/report.css").read_text(encoding="utf-8")


def _summary_cards(counts: dict[str, int]) -> str:
    cards = "".join(
        f'<div class="stat-card"><div class="num">{num}</div><div class="lbl">{label}</div></div>'
        for label, num in counts.items()
    )
    if not cards:
        cards = '<p class="empty">No counts available in this report.</p>'
    return f'<div class="summary-grid">{cards}</div>'


def generate_html(report: dict, dump_dir: Path, *, summary_only: bool = False) -> str:
    """Render a report in memory. Summary pages never render paths or detail sections."""
    if not isinstance(report, dict):
        raise ValueError("Expected a JSON object at the top level of the report")

    body = _summary_cards(summary_counts(report))
    if summary_only:
        heading = title = "enma Report Summary"
        meta = "Counts only. Paths and event details are omitted."
    else:
        title = f"enma Report — {dump_dir.name}"
        heading = "enma Research Report"
        meta = f"Dump: {dump_dir}"
        body += render_sections(report)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy"
        content="default-src 'none'; style-src 'unsafe-inline'">
  <title>{escape(title, quote=False)}</title>
  <style>{_CSS}</style>
</head>
<body>
  <header class="header">
    <div class="container">
      <h1>{heading}</h1>
      <div class="meta">{escape(meta, quote=False)}</div>
    </div>
  </header>
  <main class="container">
    {body}
  </main>
</body>
</html>
"""
