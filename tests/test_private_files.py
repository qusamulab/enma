from __future__ import annotations

import os
from pathlib import Path

import pytest

from enma.analyze import analyze_dump
from enma.core.files import write_private_text
from enma.report import render_report


@pytest.mark.skipif(os.name != "posix", reason="POSIX mode bits")
def test_offline_reports_are_private_even_on_replacement(dump_dir: Path) -> None:
    paths = [dump_dir / name for name in ("report.json", "report.html", "report-summary.html")]
    for path in paths:
        path.write_text("old")
        path.chmod(0o644)
    analyze_dump(str(dump_dir))
    render_report(str(dump_dir))
    render_report(str(dump_dir), summary_only=True)
    for path in paths:
        assert path.stat().st_mode & 0o077 == 0


def test_failed_replace_keeps_old_file_and_removes_temporary_file(
    dump_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = dump_dir / "report.html"
    path.write_text("old")

    def fail(temp: Path, dest: Path) -> None:
        assert temp.parent == dest.parent
        assert temp.read_text(encoding="utf-8") == "新規"
        raise OSError("write failed")

    monkeypatch.setattr(Path, "replace", fail)
    with pytest.raises(OSError, match="write failed"):
        write_private_text(path, "新規")
    assert path.read_text() == "old"
    assert list(dump_dir.iterdir()) == [path]


def test_private_output_preserves_existing_symlink(dump_dir: Path) -> None:
    target = dump_dir / "target"
    target.write_text("original")
    link = dump_dir / "report.html"
    link.symlink_to(target)
    with pytest.raises(OSError, match="regular output file"):
        write_private_text(link, "new")
    assert link.is_symlink()
    assert target.read_text() == "original"


def test_analyze_cli_reports_invalid_output_cleanly(
    dump_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from enma import cli

    monkeypatch.setattr("sys.argv", ["enma", "analyze", str(dump_dir), "-o", str(dump_dir)])
    with pytest.raises(SystemExit, match="enma analyze: Expected a regular output file"):
        cli.main()
