from __future__ import annotations

import json
from pathlib import Path

import pytest

from enma.report import render_report


def test_render_report_writes_html_and_returns_path(sample_report: dict, dump_dir: Path) -> None:
    (dump_dir / "report.json").write_text(json.dumps(sample_report))
    out = render_report(str(dump_dir))
    assert Path(out) == dump_dir / "report.html"
    assert Path(out).read_text(encoding="utf-8").startswith("<!DOCTYPE html>")


def test_render_report_honors_custom_json_and_output(
    sample_report: dict, dump_dir: Path, tmp_path: Path
) -> None:
    src = tmp_path / "elsewhere.json"
    src.write_text(json.dumps(sample_report))
    out = tmp_path / "out.html"
    assert render_report(str(dump_dir), report_json=str(src), output=str(out)) == str(out)
    assert out.exists()


def test_render_report_missing_json_raises(dump_dir: Path) -> None:
    with pytest.raises(FileNotFoundError, match="report.json not found"):
        render_report(str(dump_dir))


def test_summary_keeps_full_report_and_input_intact(dump_dir: Path) -> None:
    source = dump_dir / "report.json"
    original = '{"ios_app":{"name":"テスト","modules":[]}}'
    source.write_text(original, encoding="utf-8")
    full = Path(render_report(str(dump_dir)))
    before = full.read_bytes()
    summary = Path(render_report(str(dump_dir), summary_only=True))
    assert summary == dump_dir / "report-summary.html"
    assert "テスト" in before.decode()
    assert "テスト" not in summary.read_text(encoding="utf-8")
    assert full.read_bytes() == before
    assert source.read_text(encoding="utf-8") == original


def test_summary_cli_with_custom_paths(dump_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from enma import cli

    src = dump_dir / "custom.json"
    src.write_text('{"http": {"requests": 16, "unique_hosts": ["private"]}}')
    out = dump_dir / "counts.html"
    argv = ["enma", "report", str(dump_dir), "--summary-only", "--json", str(src), "-o", str(out)]
    monkeypatch.setattr("sys.argv", argv)
    cli.main()
    html = out.read_text(encoding="utf-8")
    assert "private" not in html
    assert ">16<" in html
    assert set(dump_dir.iterdir()) == {src, out}


@pytest.mark.parametrize("alias", [False, True])
def test_html_cannot_overwrite_its_input(dump_dir: Path, alias: bool) -> None:
    src = dump_dir / "report.json"
    src.write_text("{}")
    out = src
    if alias:
        out = dump_dir / "alias.html"
        out.hardlink_to(src)
    with pytest.raises(ValueError, match="must differ"):
        render_report(str(dump_dir), output=str(out))
    assert src.read_text() == "{}"


@pytest.mark.parametrize(
    "source", ["{", "[]", "null", '{"http": []}', '{"ios_app":{"modules":[1]}}']
)
def test_bad_input_fails_cleanly_and_keeps_previous_report(
    dump_dir: Path, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    from enma import cli

    (dump_dir / "report.json").write_text(source)
    previous = dump_dir / "report.html"
    previous.write_text("previous")
    monkeypatch.setattr("sys.argv", ["enma", "report", str(dump_dir)])
    with pytest.raises(SystemExit, match="enma report"):
        cli.main()
    assert previous.read_text() == "previous"
