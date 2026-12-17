from __future__ import annotations

from pathlib import Path

import pytest

from enma.report import generate_html
from enma.report.summary import summary_counts


def test_summary_is_independent_of_paths_and_free_text(tmp_path: Path) -> None:
    def render(name: str) -> str:
        report = {
            "dump_dir": f"/data/{name}",
            "tool_versions": {"tool": name},
            "http": {"requests": 42, "unique_hosts": [name]},
            "tls": {"unique_hosts": [name, name + ".local"]},
            "ios_app": {"name": name, "modules": [{"path": name}]},
            "native_strings": {name: [name, name, name]},
            name: {"custom": name},
        }
        return generate_html(report, tmp_path / name, summary_only=True)

    html = render("private-sample")
    assert html == render("別の名前")
    assert "private-sample" not in html
    assert str(tmp_path) not in html
    assert "<details" not in html
    assert "<pre>" not in html
    assert "<script" not in html
    assert "HTTP requests" in html
    assert ">42<" in html


def test_counts_cover_lists_and_nested_values() -> None:
    report = {
        "tls": {"unique_hosts": ["a", "b"]},
        "ios_app": {"modules": []},
        "native_strings": {"libA": ["a"], "libB": ["a", "b"]},
        "ue4": {"sdk": {"classes": 4}},
        "http": {"requests": 0},
        "unrecognized": {"count": 42},
    }
    assert summary_counts(report) == {
        "TLS hosts": 2,
        "iOS modules": 0,
        "Native strings": 3,
        "UE4 classes": 4,
        "HTTP requests": 0,
    }


@pytest.mark.parametrize("invalid", ["private", -1, 1.5, True, False, None, {}, []])
def test_summary_never_coerces_invalid_counts(invalid: object, tmp_path: Path) -> None:
    report = {
        "http": {"requests": invalid},
        "tls": {"unique_hosts": "private"},
        "ue4": {"sdk": None},
        "crypto": None,
        "native_strings": {"private": "private"},
    }
    html = generate_html(report, tmp_path, summary_only=True)
    assert "No counts available" in html
    assert "private" not in html
    assert 'class="stat-card"' not in html


def test_full_report_and_summary_show_the_same_counts(sample_report: dict, tmp_path: Path) -> None:
    full = generate_html(sample_report, tmp_path)
    summary = generate_html(sample_report, tmp_path, summary_only=True)
    assert summary.split('<main class="container">')[1].split("</main>")[0].strip() in full
    assert "org.example.app" in full
    assert "org.example.app" not in summary
