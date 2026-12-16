"""Schuetzt die Stufen-Vorlagen von project-werkstatt (ADR-0023).

Anders als die uebrigen Skizzen rechnet stufe.py aus, welche Pruefung entfaellt. Ein Fehler darin
faellt im Zielprojekt nicht auf, weil nichts rot wird. Deshalb hat es Tests, vor allem fuer die
Faelle, in denen nichts entfallen darf.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

_TEMPLATES = (
    Path(__file__).resolve().parents[1]
    / "plugins/project-foundation/skills/project-werkstatt/templates"
)
_FILES = {
    "src/app.py": "a = 1\n",
    "src/auth/login.py": "b = 1\n",
    "web/page.ts": "c = 1\n",
    "tests/server/test_app.py": "d = 1\n",
    "docs/guide.md": "text\n",
}


def _load(name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), _TEMPLATES / f"{name}.py")
    assert spec and spec.loader
    module: ModuleType = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def stufe(monkeypatch: pytest.MonkeyPatch) -> Any:
    module = _load("stufe")
    monkeypatch.setattr(
        module,
        "SIDES",
        {"server": ("src/", "tests/server/"), "web": ("web/", "tests/web/")},
    )
    monkeypatch.setattr(module, "NEUTRAL_PATHS", ("docs/",))
    monkeypatch.setattr(module, "CRITICAL_PATHS", ("src/auth/", ".github/workflows/"))
    monkeypatch.setattr(module, "TEST_PATHS", ("tests/",))
    monkeypatch.setattr(
        module,
        "TEST_GROUPS",
        {"tests/server/": {"server"}, "tests/web/": {"web"}, "tests/werkstatt/": set()},
    )
    return module


class Repo:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "commit.gpgsign", "false")
        for path, text in _FILES.items():
            self.write(path, text)
        self.commit()
        self.git("switch", "-q", "-c", "pr")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, encoding="utf-8"
        ).stdout.strip()

    def write(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def commit(self) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x")
        return self.git("rev-parse", "HEAD")

    def merge(self) -> tuple[str, str]:
        """Mergt pr nach main; liefert den Stand vorher und den Merge-Commit."""
        self.git("switch", "-q", "main")
        before = self.git("rev-parse", "HEAD")
        note = f"Gemergt-durch: merge-gruen {self.git('rev-parse', 'pr')}"
        self.git("merge", "-q", "--no-ff", "-m", "merge", "-m", note, "pr")
        return before, self.git("rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Repo:
    monkeypatch.chdir(tmp_path)
    return Repo(tmp_path)


def _stage(stufe: Any) -> Any:
    return stufe.classify(stufe.changes("main", "pr"))


# --- Einstufung ---------------------------------------------------------------------------------


def test_kleine_aenderung_mit_neuem_test_ist_s(stufe: Any, repo: Repo) -> None:
    repo.write("src/app.py", "a = 2\n")
    repo.write("tests/server/test_neu.py", "e = 1\n")
    repo.commit()
    assert _stage(stufe)[:2] == ("S", ["server"])


@pytest.mark.parametrize(
    ("path", "text"),
    [
        ("src/neu.py", "e = 1\n"),  # neue Produktdatei: keine Nacharbeit
        ("src/app.py", "a = 1\n" * 400),  # mehr Zeilen als S erlaubt
        ("src/app.py", "a\0b"),  # Binaerdatei: Zeilenzahl unbekannt
    ],
)
def test_groessere_aenderung_einer_seite_ist_m(
    stufe: Any, repo: Repo, path: str, text: str
) -> None:
    repo.write(path, text)
    repo.commit()
    assert _stage(stufe)[:2] == ("M", ["server"])


def test_viele_dateien_sind_m(stufe: Any, repo: Repo) -> None:
    for number in range(stufe.S_MAX_FILES + 1):
        repo.write(f"tests/server/test_{number}.py", "e = 1\n")
    repo.commit()
    assert _stage(stufe).stage == "M"


@pytest.mark.parametrize(
    "paths",
    [
        ["src/app.py", "web/page.ts"],  # beide Seiten
        ["src/auth/login.py"],  # kritischer Pfad
        [".github/workflows/pr.yml"],  # Werkstatt-Pfad
        ["scripts/unbekannt.sh"],  # Pfad ohne Einordnung
        ["docs/guide.md", "pyproject.toml"],  # ein unbekannter Pfad genuegt
        ["web/größe/ü.ts", "src/ä.py"],  # Umlaute werden nicht maskiert
    ],
)
def test_im_zweifel_l(stufe: Any, repo: Repo, paths: list[str]) -> None:
    for path in paths:
        repo.write(path, "neu = 1\n")
    repo.commit()
    result = _stage(stufe)
    assert result.stage == "L"
    assert stufe.dropped(stufe.CHECKS, result) == []
    assert stufe.dropped(stufe.TEST_GROUPS, result) == []


def test_kritischer_pfad_in_anderer_schreibweise_ist_l(stufe: Any) -> None:
    """Ohne Repo: Windows legte src/Auth/ im vorhandenen Ordner src/auth/ ab."""
    assert stufe.classify([stufe.Change("src/Auth/login.py", "M", 1)]).stage == "L"


def test_zu_viele_zeilen_und_leerer_diff_sind_l(stufe: Any, repo: Repo) -> None:
    assert _stage(stufe).stage == "L"
    repo.write("src/app.py", "a = 1\n" * (stufe.M_MAX_LINES + 10))
    repo.commit()
    assert _stage(stufe).stage == "L"


def test_umlaut_pfad_behaelt_seine_seite(stufe: Any, repo: Repo) -> None:
    repo.write("web/größe.ts", "neu = 1\n")
    repo.commit()
    assert _stage(stufe)[:2] == ("M", ["web"])


def test_umbenennung_zaehlt_am_alten_pfad(stufe: Any, repo: Repo) -> None:
    """Sonst verliesse eine Datei den kritischen Pfad unbemerkt."""
    repo.git("config", "diff.renames", "true")
    repo.git("mv", "src/auth/login.py", "src/login.py")
    repo.commit()
    assert _stage(stufe) == ("L", ["server", "web"], "kritischer Pfad: src/auth/login.py")


def test_umbenennung_innerhalb_einer_seite_ist_kein_s(stufe: Any, repo: Repo) -> None:
    repo.git("mv", "src/app.py", "src/anders.py")
    repo.commit()
    assert _stage(stufe).stage == "M"


def test_unersetzte_platzhalter_ergeben_l(repo: Repo) -> None:
    repo.write("src/app.py", "a = 2\n")
    repo.commit()
    assert _stage(_load("stufe")).stage == "L"


@pytest.mark.parametrize("table", ["CRITICAL_PATHS", "NEUTRAL_PATHS", "TEST_PATHS", "TEST_GROUPS"])
def test_ein_vergessener_platzhalter_genuegt_fuer_l(
    stufe: Any, monkeypatch: pytest.MonkeyPatch, table: str
) -> None:
    """Ohne CRITICAL_PATHS waere eine Migration sonst still S."""
    change = [stufe.Change("src/app.py", "M", 1)]
    assert stufe.classify(change).stage == "S"
    monkeypatch.setattr(stufe, table, getattr(_load("stufe"), table))
    assert stufe.classify(change).stage == "L"


# --- Was entfaellt, wird nachgeholt -------------------------------------------------------------


def test_querkanten_und_unbekannte_testgruppen(stufe: Any) -> None:
    server = stufe.Result("M", ["server"], "")
    web = stufe.Result("M", ["web"], "")
    assert stufe.dropped(stufe.CHECKS, server) == ["oberflaechentests"]
    assert stufe.dropped(stufe.CHECKS, web) == ["vertragstests"]
    # Nur Eintraege der Tabelle koennen entfallen; eine Gruppe ohne Einordnung steht nie hier.
    assert stufe.dropped(stufe.TEST_GROUPS, web) == ["tests/server/", "tests/werkstatt/"]


@pytest.mark.parametrize("path", ["src/app.py", "web/page.ts", "docs/guide.md", "src/auth/x.py"])
def test_jeder_check_laeuft_im_pr_oder_im_push(stufe: Any, repo: Repo, path: str) -> None:
    repo.write(path, "neu = 2\n")
    repo.commit()
    in_pr = set(stufe.CHECKS) - set(stufe.for_pull_request("main", "pr")["entfaellt"])
    in_push = set(stufe.CHECKS) - set(stufe.for_push(*repo.merge())["entfaellt"])
    assert in_pr | in_push == set(stufe.CHECKS)


def test_push_holt_nur_das_entfallene_nach(stufe: Any, repo: Repo) -> None:
    repo.write("src/app.py", "a = 2\n")
    repo.commit()
    data = stufe.for_push(*repo.merge())
    assert set(stufe.CHECKS) - set(data["entfaellt"]) == {"oberflaechentests"}


def test_push_faehrt_alles_wenn_der_stand_nicht_der_gepruefte_ist(stufe: Any, repo: Repo) -> None:
    repo.write("src/app.py", "a = 2\n")
    repo.commit()
    repo.git("switch", "-q", "main")
    repo.write("docs/guide.md", "main lief weiter\n")
    repo.commit()
    before, merged = repo.merge()
    assert stufe.for_push(before, merged)["entfaellt"] == []  # Baum ungleich PR-Kopf
    assert stufe.for_push("0" * 40, merged)["entfaellt"] == []  # erster Push
    repo.write("src/app.py", "a = 3\n")
    direct = repo.commit()
    assert stufe.for_push(merged, direct)["entfaellt"] == []  # direkter Commit


def test_push_mit_zwei_merges_faehrt_alles(stufe: Any, repo: Repo) -> None:
    """Der erste Merge bliebe sonst ungeprueft: Nur der letzte steht im Diff."""
    repo.write("src/app.py", "a = 2\n")
    repo.commit()
    before, first = repo.merge()
    repo.git("switch", "-q", "-C", "pr")
    repo.write("web/page.ts", "c = 2\n")
    repo.commit()
    _, second = repo.merge()
    assert stufe.for_push(first, second)["entfaellt"] != []
    assert stufe.for_push(before, second)["entfaellt"] == []


def test_merge_ohne_vermerk_faehrt_alles(stufe: Any, repo: Repo) -> None:
    """Am Merge-Skript vorbei gemergt: Dass der PR gruen war, ist nicht belegt."""
    repo.write("src/app.py", "a = 2\n")
    repo.commit()
    before, _ = repo.merge()
    repo.git("commit", "-q", "--amend", "-m", "merge")
    assert stufe.for_push(before, repo.git("rev-parse", "HEAD"))["entfaellt"] == []


def test_ci_ausgabe(
    stufe: Any,
    repo: Repo,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    repo.write("web/page.ts", "c = 2\n")
    repo.commit()
    output = tmp_path / "ausgabe"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    assert stufe.main(["--basis", "main", "--kopf", "pr", "--ci"]) == 0
    assert "::notice title=stufe::S web\n" in capsys.readouterr().out
    assert output.read_text(encoding="utf-8").splitlines() == [
        "stufe=S",
        'entfaellt=["vertragstests"]',
        'tests_aus=["tests/server/", "tests/werkstatt/"]',
    ]


def test_messen_zaehlt_die_merges(
    stufe: Any, repo: Repo, capsys: pytest.CaptureFixture[str]
) -> None:
    repo.write("web/page.ts", "c = 2\n")
    repo.commit()
    repo.merge()
    assert stufe.main(["--messen", "5"]) == 0
    assert capsys.readouterr().out.endswith("1 Merges: S 1, M 0, L 0\n")


def test_ci_vorlage_und_tabelle_nennen_dieselben_jobs(stufe: Any) -> None:
    """Ein Tippfehler im Job-Namen liesse den Job immer laufen oder die Tabelle ins Leere zeigen."""
    workflow = yaml.safe_load((_TEMPLATES / "ci-werkstatt.yml").read_text(encoding="utf-8"))
    staged = {}
    for name, job in workflow["jobs"].items():
        match = re.search(r"needs\.stufe\.outputs\.entfaellt\), '([^']+)'", str(job.get("if")))
        if match:
            staged[name] = match[1]
            assert job["needs"] == "stufe"
    assert staged == {name: name for name in stufe.CHECKS}


# --- Merge-Skript -------------------------------------------------------------------------------


@pytest.fixture
def merge(monkeypatch: pytest.MonkeyPatch) -> Any:
    module = _load("merge-gruen")
    monkeypatch.setattr(module, "STAGE_SCRIPT", "tools/stufe.py")
    monkeypatch.setattr(module, "required_checks", lambda: ["tests", "vertragstests"])
    return module


def _runs(**conclusions: str) -> dict[str, dict[str, object]]:
    return {name: {"id": 1, "conclusion": value} for name, value in conclusions.items()}


def _computed(stage: str, *sides: str) -> dict[str, object]:
    return {"stufe": stage, "seiten": list(sides)}


def _note(message: str) -> Callable[..., object]:
    return lambda *args: [
        {"title": None, "message": "Hinweis des Runners"},
        {"title": "stufe", "message": message},
    ]


def test_uebersprungener_check_nur_wenn_die_stufe_ihn_streicht(merge: Any) -> None:
    runs = _runs(tests="success", vertragstests="skipped")
    merge.g1_checks(runs, ["vertragstests"])
    with pytest.raises(merge.Red, match="G-1.*vertragstests"):
        merge.g1_checks(runs, [])
    with pytest.raises(merge.Red, match="failure"):
        merge.g1_checks(_runs(tests="success", vertragstests="failure"), ["vertragstests"])
    with pytest.raises(merge.Red, match="None"):  # fehlender Check ist nicht "entfallen"
        merge.g1_checks(_runs(tests="success"), ["vertragstests"])


@pytest.mark.parametrize(
    ("ci", "now"),
    [
        ("S web", _computed("M", "web")),
        ("M web", _computed("L", "server", "web")),
        ("M web", _computed("M", "server")),  # gleiche Stufe, andere Seite
    ],
)
def test_gestiegene_stufe_ist_rot(
    merge: Any, monkeypatch: pytest.MonkeyPatch, ci: str, now: dict[str, object]
) -> None:
    monkeypatch.setattr(merge, "gh_json", _note(ci))
    with pytest.raises(merge.Red, match="Stufe gestiegen"):
        merge.g1_stage(_runs(stufe="success"), now)


def test_gleiche_oder_gefallene_stufe_geht_durch(
    merge: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(merge, "gh_json", _note("L server,web"))
    merge.g1_stage(_runs(stufe="success"), _computed("S", "web"))
    monkeypatch.setattr(merge, "gh_json", _note("S -"))
    merge.g1_stage(_runs(stufe="success"), _computed("S"))


def test_unlesbare_stufe_ist_rot(merge: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(merge, "gh_json", lambda *args: [])
    with pytest.raises(merge.Red, match="nicht lesbar"):
        merge.g1_stage(_runs(stufe="success"), _computed("S", "web"))
    with pytest.raises(merge.Red, match="nicht success"):
        merge.g1_stage({}, _computed("S", "web"))


def test_merge_skript_rechnet_mit_der_regel_aus_main(merge: Any, repo: Repo) -> None:
    """Der PR bringt eine eigene Regel mit, die alles zu S erklaert; sie zaehlt nicht."""
    repo.git("switch", "-q", "main")
    repo.write("tools/stufe.py", (_TEMPLATES / "stufe.py").read_text(encoding="utf-8"))
    main = repo.commit()
    repo.git("update-ref", "refs/remotes/origin/main", main)
    repo.git("switch", "-q", "-c", "pr2")
    repo.write("tools/stufe.py", 'print(\'{"stufe": "S", "seiten": [], "entfaellt": ["tests"]}\')')
    data = merge.compute_stage(repo.commit())
    assert (data["stufe"], data["entfaellt"]) == ("L", [])


def test_sperrpfad_mit_umlaut_bleibt_erkannt(merge: Any, repo: Repo) -> None:
    repo.git("update-ref", "refs/remotes/origin/main", repo.git("rev-parse", "main"))
    repo.write(".claude/agents/prüfer.md", "x\n")
    head = repo.commit()
    repo.git("update-ref", "refs/pull/1/head", head)
    repo.git("remote", "add", "origin", str(repo.root))
    files = merge.changed_files("1", head)
    assert files == [".claude/agents/prüfer.md"]
    with pytest.raises(merge.Red, match="G-4"):
        merge.g4_locked_paths(files)


GREEN = "completed success kopf"


def _history(push: str | None, full: tuple[str, float] | None) -> Callable[..., object]:
    """Push-Lauf als "Zustand Ergebnis Kopf", Volllauf als (Ergebnis, Alter in Stunden)."""

    def fake(*args: str) -> object:
        event = args[args.index("--event") + 1]
        if event == "push":
            assert "--status" not in args  # sonst bliebe ein laufender Lauf unsichtbar
            keys = ("status", "conclusion", "headSha")
            return [dict(zip(keys, push.split(), strict=True))] if push else []
        if event != "schedule" or full is None:
            return []
        created = datetime.now(UTC) - timedelta(hours=full[1])
        return [{"conclusion": full[0], "createdAt": created.strftime("%Y-%m-%dT%H:%M:%SZ")}]

    return fake


@pytest.mark.parametrize(
    ("push", "full", "message"),
    [
        (GREEN, ("failure", 5), "Volllauf auf main ist rot"),  # Push deckt ihn nicht zu
        (GREEN, ("success", 72), "kein aktueller Volllauf"),
        (GREEN, None, "kein aktueller Volllauf"),
        ("completed failure kopf", ("success", 1), "main ist rot"),  # Volllauf ohne merge-vermerk
        ("in_progress - kopf", ("success", 5), "laeuft noch"),  # seine Checks fehlen noch
        ("completed success alt", ("success", 5), "kein Push-Lauf zum Kopf"),
        (None, ("success", 5), "kein Push-Lauf zum Kopf"),
    ],
)
def test_rotes_main_mit_stufen(
    merge: Any,
    monkeypatch: pytest.MonkeyPatch,
    push: str | None,
    full: tuple[str, float] | None,
    message: str,
) -> None:
    monkeypatch.setattr(merge, "gh_json", _history(push, full))
    monkeypatch.setattr(merge, "run", lambda *args: "kopf\n")
    with pytest.raises(merge.Red, match=message):
        merge.g6_main_green([])
    merge.g6_main_green(["nacharbeit"])


def test_gruenes_main_mit_stufen(merge: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(merge, "gh_json", _history(GREEN, ("success", 5)))
    monkeypatch.setattr(merge, "run", lambda *args: "kopf\n")
    merge.g6_main_green([])


def test_vergessener_werkstatt_platzhalter_ist_rot(merge: Any) -> None:
    with pytest.raises(merge.Red, match="G-7: Platzhalter"):
        merge.g7_workshop([".github/workflows/pr.yml", "src/app.py"])


@pytest.mark.parametrize("order", [1, -1])
def test_roter_check_verschwindet_nicht_hinter_gleichnamigem(
    merge: Any, monkeypatch: pytest.MonkeyPatch, order: int
) -> None:
    pairs: list[tuple[str, str | None]] = [
        ("tests", "failure"),
        ("tests", "success"),
        ("web", "skipped"),
        ("web", "success"),
    ]
    pairs += [("offen", None), ("offen", "success")]
    runs = [{"name": name, "conclusion": result} for name, result in pairs][::order]
    data = {"total_count": len(runs), "check_runs": runs}
    monkeypatch.setattr(merge, "gh_json", lambda *args: data)
    found = {name: check["conclusion"] for name, check in merge.check_runs("abc").items()}
    assert found == {"tests": "failure", "web": "success", "offen": None}
    data["total_count"] = 101
    with pytest.raises(merge.Red, match="unvollstaendig"):
        merge.check_runs("abc")


IMAGE = "tests/bilder/übersicht.png"


@pytest.mark.parametrize(
    ("later", "carried"),
    [
        ([[IMAGE]], True),
        ([[IMAGE], ["tests/bilder/b.png"]], True),
        ([], True),  # Urteil am Kopf selbst
        ([[IMAGE, "src/app.py"]], False),
        ([["src/app.py"], [IMAGE]], False),  # Code versteckt unter einem Bild-Commit
        ([["tests/bilder/b.png.py"]], False),
    ],
)
def test_gate_ja_ueberdauert_nur_reine_soll_bilder(
    merge: Any, repo: Repo, monkeypatch: pytest.MonkeyPatch, later: list[list[str]], carried: bool
) -> None:
    repo.write("web/page.ts", "c = 2\n")
    judged = head = repo.commit()
    for paths in later:
        for path in paths:
            repo.write(path, "neu\n")
        head = repo.commit()
    assert merge.judged_commit(head, {judged}) == (judged if not later else head)  # Vorgabe: aus
    monkeypatch.setattr(merge, "REFERENCE_IMAGES", re.compile(r"^tests/bilder/.+\.png$"))
    assert merge.judged_commit(head, {judged}) == (judged if carried else head)


def test_submodul_hinter_ignore_all_beendet_die_ausnahme(
    merge: Any, repo: Repo, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(merge, "REFERENCE_IMAGES", re.compile(r"^tests/bilder/.+\.png$"))
    settings = '[submodule "lib"]\n\tpath = lib\n\turl = ./lib\n\tignore = all\n'
    repo.write(".gitmodules", settings)
    repo.git("add", "-A")
    repo.git("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},lib")
    repo.git("commit", "-m", "submodul")
    repo.write(IMAGE, "neu\n")
    repo.git("add", IMAGE)
    repo.git("update-index", "--cacheinfo", f"160000,{'2' * 40},lib")
    repo.git("commit", "-m", "bild und submodul")
    assert not merge.only_reference_images("HEAD")


def test_geloeschtes_bild_merge_und_symlink_beenden_die_ausnahme(
    merge: Any, repo: Repo, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(merge, "REFERENCE_IMAGES", re.compile(r"^tests/bilder/.+\.png$"))
    repo.write(IMAGE, "alt\n")
    assert merge.only_reference_images(repo.commit())
    blob = repo.git("rev-parse", f"HEAD:{IMAGE}").strip()
    repo.git("update-index", "--add", "--cacheinfo", f"120000,{blob},tests/bilder/link.png")
    repo.git("commit", "-m", "link")
    assert not merge.only_reference_images("HEAD")
    repo.git("rm", "-q", "--cached", IMAGE)
    repo.git("commit", "-m", "weg")
    assert not merge.only_reference_images("HEAD")
    repo.git("commit", "--allow-empty", "-m", "leer")
    assert not merge.only_reference_images("HEAD")
    tree = repo.git("rev-parse", "HEAD^{tree}").strip()
    merged = repo.git("commit-tree", tree, "-p", "HEAD", "-p", "HEAD~1", "-m", "merge").strip()
    assert not merge.only_reference_images(merged)


@pytest.mark.parametrize(
    ("urteile", "message"),
    [
        (["ja"], None),
        (["nein"], "ist nein"),  # auch ein nein gilt weiter
        (["ja", "ja"], "2 Gate-Marker"),
    ],
)
def test_gate_urteil_vor_einem_bild_commit(
    merge: Any,
    repo: Repo,
    monkeypatch: pytest.MonkeyPatch,
    urteile: list[str],
    message: str | None,
) -> None:
    monkeypatch.setattr(merge, "REFERENCE_IMAGES", re.compile(r"^tests/bilder/.+\.png$"))
    monkeypatch.setattr(merge, "GATE_AUTHORS", ("gate",))
    monkeypatch.setattr(merge, "WORKSHOP_PATHS", (".github/",))
    repo.write("web/page.ts", "c = 2\n")
    judged = repo.commit()
    repo.write(IMAGE, "neu\n")
    head = repo.commit()
    text = "## Geprüft\nDiff gelesen, Tests ausgeführt, Bilder gesehen\n"
    comments = [
        {
            "author": {"login": "gate"},
            "body": f"<!-- werkstatt-gate v1 sha={judged} urteil={u} -->\n{text}",
        }
        for u in urteile
    ]
    monkeypatch.setattr(merge, "gh_json", lambda *args: {"comments": comments})
    if message is None:
        merge.g8_gate("1", head, "bau", ["web/page.ts", IMAGE])
    else:
        with pytest.raises(merge.Red, match=message):
            merge.g8_gate("1", head, "bau", ["web/page.ts", IMAGE])


@pytest.mark.parametrize(
    ("name", "conclusion", "steps", "red"),
    [
        ("tests", "failure", ["success", "failure"], True),
        ("tests", "cancelled", ["failure", "cancelled"], True),  # erst rot, dann abgebrochen
        ("tests", "timed_out", ["cancelled"], True),
        ("tests", "cancelled", ["success", None, "Zeitgrenze"], True),  # so meldet es GitHub
        ("tests", "cancelled", ["success", "cancelled"], False),
        ("tests", "failure", ["success", None], False),  # Runner verloren
        ("kein-pflicht-check", "failure", ["failure"], False),
    ],
)
def test_neustart_heilt_nur_einen_abbruch(
    merge: Any,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    conclusion: str,
    steps: list[str | None],
    red: bool,
) -> None:
    late = "Zeitgrenze" in steps
    job = {
        "id": 70,
        "name": name,
        "conclusion": conclusion,
        "steps": [{"conclusion": s} for s in steps if s != "Zeitgrenze"],
    }
    note = "The job has exceeded the maximum execution time of 30m0s"

    def fake(*args: str) -> object:
        if "head_sha=abc" in args[1]:
            runs = [{"id": 7, "run_attempt": 3}, {"id": 8, "run_attempt": 1}]
            return {"total_count": 2, "workflow_runs": runs}
        if args[1].endswith("/check-runs/70/annotations"):
            return [{"message": note if late else "The operation was canceled."}]
        assert "/runs/7/attempts/" in args[1] and "/attempts/3/" not in args[1]
        jobs = [job] if "/attempts/2/" in args[1] else []
        return {"total_count": len(jobs), "jobs": jobs}

    monkeypatch.setattr(merge, "gh_json", fake)
    if red:
        with pytest.raises(merge.Red, match="Versuch 2 rot"):
            merge.g1_reruns("abc")
    else:
        merge.g1_reruns("abc")


def test_ohne_stufen_bleibt_alles_beim_alten(merge: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """Vorgabe der Vorlage: STAGE_SCRIPT leer. Dann zaehlt der juengste Lauf, kein Volllauf."""
    assert _load("merge-gruen").STAGE_SCRIPT == ""
    monkeypatch.setattr(merge, "STAGE_SCRIPT", "")
    calls: list[tuple[str, ...]] = []

    def fake(*args: str) -> object:
        calls.append(args)
        return json.loads('[{"conclusion": "failure", "createdAt": "2026-01-01T00:00:00Z"}]')

    monkeypatch.setattr(merge, "gh_json", fake)
    with pytest.raises(merge.Red, match="main ist rot"):
        merge.g6_main_green([])
    assert len(calls) == 1 and "--event" not in calls[0]
