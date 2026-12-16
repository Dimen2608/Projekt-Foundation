"""Stufe eines PR aus dem Diff rechnen -- Skizze aus project-werkstatt (optional, ADR-0023).

S, M oder L entscheidet, welche Pflicht-Checks und Testgruppen im PR-Lauf entfallen duerfen und wie
ausfuehrlich das Gate prueft. Die Stufe setzt niemand von Hand. Im Zweifel ist sie L, und L heisst:
alles laeuft. Herleitung und Grenzen: reference/stufen.md.

Laeuft immer in der Fassung von main, nie in der des PR:

    git show origin/main:{{STUFE_SKRIPT_PFAD}} | python - --basis origin/main --kopf <sha>

Aufrufe:
    --basis <ref> --kopf <sha>     PR: Stufe und was entfaellt, als JSON
    --nachholen <vorher> <sha>     Push auf main: alles ausser dem, was der PR-Lauf schon fuhr
    --messen <n>                   die letzten n Merges auf HEAD einstufen (vor der Einfuehrung)
    --ci                           zusaetzlich GITHUB_OUTPUT und die Meldung fuers Merge-Skript

Dieses Skript und der Workflow stehen in CRITICAL_PATHS: Wer die Regel aendert, bekommt L.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from typing import NamedTuple

# Startwerte, keine Messwerte. Je Projekt einstellen, nachdem --messen gelaufen ist.
S_MAX_FILES = 8
S_MAX_LINES = 300
M_MAX_LINES = 2500

# Pfad-Praefixe. Ein Pfad gehoert zu genau einer Seite oder zu NEUTRAL_PATHS; keine oder mehrere
# Zuordnungen machen den PR zu L.
SIDES: dict[str, tuple[str, ...]] = {
    "server": ("{{SERVER_PFADE}}",),  # z. B. "src/", "tests/server/", "tests/vertrag/"
    "web": ("{{WEB_PFADE}}",),  # z. B. "web/", "tests/oberflaeche/"
}
NEUTRAL_PATHS = ("{{NEUTRALE_PFADE}}",)  # z. B. "docs/", "README.md"
# Immer L, ohne Unterschied der Gross- und Kleinschreibung: Migrationen, Anmeldung und Rechte,
# Schnittstellenvertrag, Deploy, alle Werkstatt-Pfade samt diesem Skript.
CRITICAL_PATHS = ("{{KRITISCHE_PFADE}}",)
TEST_PATHS = ("{{TEST_PFADE}}",)  # neue Dateien hier verhindern S nicht

# Welche Seite einen Job oder eine Testgruppe noetig macht. ALWAYS: in jeder Stufe. Leere Menge:
# nur in L und im Nachtlauf. Was hier fehlt, laeuft immer. Feste Querkanten, nicht lockern:
# Vertragstests bei jeder Server-Aenderung, Oberflaechentests bei jeder Web-Aenderung.
ALWAYS = "immer"
CHECKS: dict[str, set[str]] = {
    "lint": {ALWAYS},
    "typen": {ALWAYS},
    "tests": {ALWAYS},
    "diff-coverage": {ALWAYS},
    "sicherheit": {ALWAYS},
    "vertragstests": {"server"},
    "oberflaechentests": {"web"},
}
# Testgruppen innerhalb des Jobs "tests", Pfad-Praefix -> Seiten. Holt der Nachtlauf nach.
TEST_GROUPS: dict[str, set[str]] = {
    "{{SERVER_TESTS}}": {"server"},  # z. B. "tests/server/"
}


class Change(NamedTuple):
    path: str
    status: str  # A, M, D, T
    lines: int | None  # None: Binaerdatei


class Result(NamedTuple):
    stage: str
    sides: list[str]
    reason: str


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, encoding="utf-8", errors="surrogateescape"
    ).stdout


def changes(base: str, head: str) -> list[Change]:
    """--no-renames: Eine Umbenennung zaehlt am alten und am neuen Pfad. -z: Pfade unmaskiert."""
    span = f"{base}...{head}"
    lines: dict[str, int | None] = {}
    for entry in git("diff", "--no-renames", "--numstat", "-z", span).split("\0"):
        if entry:
            added, deleted, path = entry.split("\t", 2)
            lines[path] = None if added == "-" else int(added) + int(deleted)
    fields = git("diff", "--no-renames", "--name-status", "-z", span).split("\0")
    pairs = zip(fields[::2], fields[1::2], strict=False)
    return [Change(path, status, lines.get(path)) for status, path in pairs]


def large(reason: str) -> Result:
    return Result("L", sorted(SIDES), reason)


def has_placeholder() -> bool:
    """Ein vergessener Platzhalter, etwa in CRITICAL_PATHS, wuerde sonst still kuerzen."""
    prefixes = [NEUTRAL_PATHS, CRITICAL_PATHS, TEST_PATHS, tuple(TEST_GROUPS), *SIDES.values()]
    return any("{{" in prefix for group in prefixes for prefix in group)


def classify(changed: list[Change]) -> Result:
    if has_placeholder():
        return large("Platzhalter nicht ersetzt")
    if not changed:
        return large("leerer Diff")
    sides: set[str] = set()
    critical = tuple(p.lower() for p in CRITICAL_PATHS)
    for change in changed:
        if change.path.lower().startswith(critical):
            return large(f"kritischer Pfad: {change.path}")
        found = {side for side, prefixes in SIDES.items() if change.path.startswith(prefixes)}
        if len(found) + change.path.startswith(NEUTRAL_PATHS) != 1:
            return large(f"Pfad ohne eindeutige Zuordnung: {change.path}")
        sides |= found
    if len(sides) > 1:
        return large("beide Seiten")
    total = sum(change.lines or 0 for change in changed)
    if total > M_MAX_LINES:
        return large(f"{total} Zeilen")
    only = sorted(sides)
    if len(changed) > S_MAX_FILES or total > S_MAX_LINES:
        return Result("M", only, f"{len(changed)} Dateien, {total} Zeilen")
    for change in changed:
        if change.lines is None:
            return Result("M", only, f"Binaerdatei: {change.path}")
        # S ist Nacharbeit an Bestehendem: Neu duerfen nur Tests und neutrale Dateien sein.
        new_allowed = change.path.startswith((*TEST_PATHS, *NEUTRAL_PATHS))
        if change.status != "M" and not (change.status == "A" and new_allowed):
            return Result("M", only, f"Datei neu oder entfernt: {change.path}")
    return Result("S", only, f"{len(changed)} Dateien, {total} Zeilen")


def dropped(table: dict[str, set[str]], result: Result) -> list[str]:
    """Eintraege der Tabelle, die im PR-Lauf entfallen. In L entfaellt nichts."""
    if result.stage == "L":
        return []
    active = {ALWAYS, *result.sides}
    return sorted(name for name, needed_by in table.items() if not active & needed_by)


def report(result: Result, checks: list[str], tests: list[str]) -> dict[str, object]:
    return {
        "stufe": result.stage,
        "seiten": result.sides,
        "grund": result.reason,
        "entfaellt": checks,
        "tests_aus": tests,
    }


def for_pull_request(base: str, head: str) -> dict[str, object]:
    result = classify(changes(base, head))
    return report(result, dropped(CHECKS, result), dropped(TEST_GROUPS, result))


def for_push(before: str, head: str) -> dict[str, object]:
    """Nur die im PR entfallenen Jobs, wenn das Merge-Skript genau diesen Baum gemergt hat.

    Ohne seinen Vermerk ist nicht belegt, dass der PR-Lauf gruen war: dann alles.
    """
    parents = git("rev-list", "--parents", "-n", "1", head).split()[1:]
    if len(parents) != 2 or parents[0] != before:
        return report(large("kein einzelner Merge"), [], [])
    if git("rev-parse", f"{head}^{{tree}}") != git("rev-parse", f"{parents[1]}^{{tree}}"):
        return report(large("Baum weicht vom PR-Kopf ab"), [], [])
    message = git("log", "-1", "--format=%B", head).splitlines()
    if f"Gemergt-durch: merge-gruen {parents[1]}" not in message:
        return report(large("Merge ohne Vermerk des Merge-Skripts"), [], [])
    result = classify(changes(parents[0], parents[1]))
    if result.stage == "L":
        return report(result, [], [])
    already_run = set(CHECKS) - set(dropped(CHECKS, result))
    return report(result, sorted(already_run), [])


def measure(count: int) -> None:
    stages: Counter[str] = Counter()
    merges = git("rev-list", "--first-parent", "--merges", "-n", str(count), "HEAD").split()
    for commit in merges:
        result = classify(changes(f"{commit}^1", f"{commit}^2"))
        stages[result.stage] += 1
        print(f"{commit[:10]} {result.stage} {','.join(result.sides) or '-'}: {result.reason}")
    print(f"{len(merges)} Merges: " + ", ".join(f"{s} {stages[s]}" for s in "SML"))


def write_ci(data: dict[str, object], sides: list[str]) -> None:
    """Das Merge-Skript liest die Meldung mit Titel "stufe" als Annotation des Check-Runs."""
    print(f"::notice title=stufe::{data['stufe']} {','.join(sides) or '-'}")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        for key in ("stufe", "entfaellt", "tests_aus"):
            value = data[key]
            out.write(f"{key}={value if isinstance(value, str) else json.dumps(value)}\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Stufe S, M oder L aus dem Diff")
    parser.add_argument("--basis")
    parser.add_argument("--kopf")
    parser.add_argument("--nachholen", nargs=2, metavar=("VORHER", "SHA"))
    parser.add_argument("--messen", type=int)
    parser.add_argument("--ci", action="store_true")
    args = parser.parse_args(argv)
    if args.messen:
        measure(args.messen)
        return 0
    if args.nachholen:
        data = for_push(*args.nachholen)
    elif args.basis and args.kopf:
        data = for_pull_request(args.basis, args.kopf)
    else:
        parser.error("--basis mit --kopf, --nachholen oder --messen angeben")
    print(json.dumps(data))
    if args.ci:
        sides = data["seiten"]
        assert isinstance(sides, list)
        write_ci(data, sides)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
