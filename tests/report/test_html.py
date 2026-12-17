from __future__ import annotations

from pathlib import Path

import pytest

from enma.report import generate_html
from enma.report.sections import _RENDERERS, _SKIP_KEYS


def test_section_count_matches_rendered_keys(sample_report: dict, tmp_path: Path) -> None:
    """Structural rather than string-brittle."""
    html = generate_html(sample_report, tmp_path)
    expected = len(set(sample_report) - _SKIP_KEYS)
    assert html.count('<details class="section"') == expected
    assert html.count('<div class="section-body"') == expected


def test_known_section_titles_render(sample_report: dict, tmp_path: Path) -> None:
    html = generate_html(sample_report, tmp_path)
    assert "<h2>DEX Files</h2>" in html
    assert "<h2>IL2CPP Symbol Map</h2>" in html


def test_skip_keys_are_not_rendered_as_sections(sample_report: dict, tmp_path: Path) -> None:
    html = generate_html(sample_report, tmp_path)
    assert "<h2>Tool Versions</h2>" not in html
    assert "<h2>Dump Dir</h2>" not in html


def test_unknown_key_falls_back_to_generic(tmp_path: Path) -> None:
    html = generate_html({"totally_unknown_section": {"a": 1}}, tmp_path)
    assert "<h2>Totally Unknown Section</h2>" in html
    assert "<pre>" in html
    assert '"a": 1' in html
    assert html.count('<details class="section"') == 1


def test_empty_report_renders_valid_html(tmp_path: Path) -> None:
    html = generate_html({}, tmp_path)
    assert html.startswith("<!DOCTYPE html>")
    assert html.rstrip().endswith("</html>")
    assert html.count("<html") == html.count("</html>") == 1
    assert html.count("<body") == html.count("</body>") == 1
    assert html.count('<details class="section"') == 0
    assert '<div class="summary-grid">' in html


@pytest.mark.parametrize("key", sorted(_RENDERERS))
def test_every_renderer_survives_an_empty_section(key: str, tmp_path: Path) -> None:
    """Exercises every renderer's .get() defaults in one cheap sweep."""
    html = generate_html({key: {}}, tmp_path)
    assert html.count('<details class="section"') == 1


def test_dump_dir_name_appears_in_title(sample_report: dict, tmp_path: Path) -> None:
    html = generate_html(sample_report, tmp_path / "mydump")
    assert "Report — mydump" in html


def test_report_is_branded_enma_not_the_old_name(sample_report: dict, tmp_path: Path) -> None:
    html = generate_html(sample_report, tmp_path)
    assert "androDumper" not in html
    assert "enma Research Report" in html


def test_app_data_is_escaped_in_html(tmp_path: Path) -> None:
    payload = "<script>alert(1)</script>"
    report = {
        "ios_app": {"name": payload, "modules": [{"name": payload}]},
        "unknown": {"value": payload},
        "http": {"unique_hosts": [payload]},
    }
    html = generate_html(report, tmp_path / payload.replace("/", "_"))
    assert payload not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_native_details_preserve_initial_expansion(tmp_path: Path) -> None:
    report = {"http": {"requests": 1}, "custom": {}}
    html = generate_html(report, tmp_path)
    assert "<script" not in html
    assert html.count('<details class="section" open>') == 1
    assert html.count('<details class="section">') == 1
    assert html.count("<summary ") == 2
    assert html.count("</summary>") == 2


def test_section_badges_format_counts(tmp_path: Path) -> None:
    report = {"ios_app": {"modules": [{}]}, "http": {"requests": 1234}}
    html = generate_html(report, tmp_path)
    assert ">1 module<" in html
    assert ">1,234 requests<" in html
