"""Prueft die Schnittstelle, auf die sich CI und Agents verlassen: Exit-Code und Report."""

from __future__ import annotations

import io
import json
import sys
import tomllib
from pathlib import Path

import pytest

from foundation_validate import __version__
from foundation_validate.cli import _write, main

_REPO = Path(__file__).resolve().parents[1]


def test_version_ist_an_allen_stellen_gleich() -> None:
    """CLI und Plugin kommen aus demselben Repo; zwei Versionen hiessen zwei Staende."""
    market = json.loads((_REPO / ".claude-plugin/marketplace.json").read_text("utf-8"))
    plugin = _REPO / "plugins/project-foundation/.claude-plugin/plugin.json"
    assert {
        tomllib.loads((_REPO / "pyproject.toml").read_text("utf-8"))["project"]["version"],
        json.loads(plugin.read_text("utf-8"))["version"],
        market["metadata"]["version"],
        market["plugins"][0]["version"],
    } == {__version__}


def test_valid_liefert_exitcode_null(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(project)]) == 0
    ausgabe = capsys.readouterr().out
    assert "PROJECT FOUNDATION VALIDATION" in ausgabe
    assert "FOUNDATION VALID" in ausgabe
    assert "INVALID" not in ausgabe


def test_blocker_liefert_exitcode_eins_und_nennt_massnahme(
    project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (project / "CLAUDE.md").unlink()
    assert main([str(project)]) == 1
    ausgabe = capsys.readouterr().out
    assert "FOUNDATION INVALID" in ausgabe
    assert "Required action:" in ausgabe
    assert "Affected Area:" in ausgabe


def test_ungueltiger_pfad_liefert_exitcode_zwei(tmp_path: Path) -> None:
    assert main([str(tmp_path / "gibtsnicht")]) == 2


def _lauf_mit_konsole(project: Path, monkeypatch: pytest.MonkeyPatch, encoding: str) -> str:
    """Ruft die CLI mit einer Konsole der angegebenen Codepage auf und liefert die Ausgabe."""
    puffer = io.BytesIO()
    strom = io.TextIOWrapper(puffer, encoding=encoding, newline="")
    monkeypatch.setattr(sys, "stdout", strom)
    assert main([str(project)]) == 0
    strom.flush()
    return puffer.getvalue().decode(encoding)


def test_report_laeuft_auf_konsole_ohne_utf8(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows-Standardkonsole (cp1252): kein Absturz, ASCII-Rahmen statt Rahmenzeichen."""
    ausgabe = _lauf_mit_konsole(project, monkeypatch, "cp1252")
    assert "PROJECT FOUNDATION VALIDATION" in ausgabe
    assert "+" + "-" * 38 + "+" in ausgabe
    assert "?" not in ausgabe


def test_report_behaelt_den_rahmen_auf_utf8_konsole(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ausgabe = _lauf_mit_konsole(project, monkeypatch, "utf-8")
    assert "╔" + "═" * 38 + "╗" in ausgabe


def test_nicht_darstellbares_zeichen_bricht_die_ausgabe_nicht_ab(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ein Pfad aus einem fremden Projekt darf den Lauf nicht mit einem Absturz beenden."""
    puffer = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(puffer, encoding="cp1252", newline=""))
    _write("Gefunden: docs/proćekt.md\n")
    sys.stdout.flush()
    assert b"docs/pro" in puffer.getvalue()
