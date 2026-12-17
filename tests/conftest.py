"""Shared fixtures.

The autouse fixtures here enforce the suite's core constraint rather than merely
assuming it: no test may reach the network, shell out to an external tool, or
touch the real ``~/.cache/enma``.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest


@pytest.fixture
def dump_dir(tmp_path: Path) -> Path:
    """An empty dump directory."""
    d = tmp_path / "dump"
    d.mkdir()
    return d


@pytest.fixture
def write_artifact(dump_dir: Path):
    """``write_artifact("jni_map.json", [...]) -> Path``"""

    def _write(name: str, payload: object) -> Path:
        p = dump_dir / name
        p.write_text(json.dumps(payload), encoding="utf-8")
        return p

    return _write


@pytest.fixture(autouse=True)
def no_external_tools(monkeypatch: pytest.MonkeyPatch) -> None:
    """analyze / repack / ue4 must never shell out during tests."""
    monkeypatch.setattr("enma.analyze.binaries._find", lambda _tool: None)
    monkeypatch.setattr(shutil, "which", lambda _tool, *a, **kw: None)


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def _boom(*_a: object, **_kw: object) -> None:
        raise AssertionError("network access attempted in a test")

    monkeypatch.setattr("urllib.request.urlopen", _boom)


@pytest.fixture(autouse=True)
def fake_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """cache_dir() otherwise mkdirs into the real ~/.cache/enma."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda _cls: home))
