"""Read offline analysis results and save a self-contained HTML report."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from enma.core.files import write_private_text
from enma.report.html import generate_html

__all__ = ["generate_html", "render_report"]

logger = logging.getLogger(__name__)


def render_report(
    dump_dir: str,
    report_json: str | None = None,
    output: str | None = None,
    *,
    summary_only: bool = False,
) -> str:
    """Write the full report or a separate counts-only summary and return its path."""
    path = Path(dump_dir).resolve()
    json_path = Path(report_json) if report_json else path / "report.json"
    filename = "report-summary.html" if summary_only else "report.html"
    out_path = Path(output) if output else path / filename

    if not json_path.exists():
        raise FileNotFoundError(f"report.json not found: {json_path}")
    if out_path.exists() and out_path.samefile(json_path):
        raise ValueError("HTML output must differ from the input JSON file")

    report = json.loads(json_path.read_text(encoding="utf-8"))
    html = generate_html(report, path, summary_only=summary_only)
    write_private_text(out_path, html)
    logger.info("HTML saved: %s", out_path)
    return str(out_path)
