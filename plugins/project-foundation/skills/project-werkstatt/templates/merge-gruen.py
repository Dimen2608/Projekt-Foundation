"""Merge-Skript der Werkstatt -- Skizze aus project-werkstatt.

Einziger Weg zum Merge. Laeuft immer in der Fassung von origin/main:

    git fetch origin && git show origin/main:{{MERGE_SKRIPT_PFAD}} | python - <pr-nummer>

Prueft G-1 bis G-8 in dieser Reihenfolge und bricht beim ersten Fehlschlag ab. Die Meldung
nennt den Punkt. Mit --pruefen laeuft alles ausser dem Merge (Pruefmodus fuer Proben und
Rueckschau).

Die geaenderten Dateien kommen aus einem lokalen `git diff --no-renames` gegen origin/main,
nicht aus `gh pr view --json files`: Die API-Liste kann gekappt sein, und eine Umbenennung aus
einem Sperrpfad heraus muss als Aenderung am alten Pfad zaehlen.

Stufen (optional, ADR-0023): Ist STAGE_SCRIPT gesetzt, rechnet das Skript die Stufe S, M oder L mit
der Fassung aus origin/main neu. Ein Pflicht-Check darf nur dann `skipped` sein, wenn er in dieser
Stufe entfaellt, und eine hoehere Stufe als im CI-Lauf ist rot. Ist es leer, gibt es keine Stufen.

Offen (im Aufsetz-Block festzulegen, die Probe-PRs sind das Abnahmekriterium):
- G-2: Vergleich der SHA im Testbericht mit dem PR-Kopf (der Merge selbst ist per
  --match-head-commit gebunden).
- G-4: Waechter gegen aufgeweichte Tests und Workflow-Lockerung, Skip-Erlaubnisliste.
  Der Arbeitskopie-Abgleich (g4_working_copy) ist ausgefuehrt; seine Proben stehen in
  reference/leitplanken.md.
- G-5: Wie das Lebenszeichen je Check gelesen wird (Job-Zusammenfassung, Artefakt).
- G-7: Pruefung der Abweichungsliste.
- G-8: die Erlaubnisliste der Gate-Autoren. Das Marker-Format v1 steht (gleich gate_stop.py).
  Grenze: Schreibt das Gate unter derselben Identitaet, die mergt, bleibt der Marker
  Selbstauskunft; die Autorpruefung faengt nur Kommentare fremder Konten.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from typing import Any

REPO_SLUG = "{{REPO_SLUG}}"  # owner/name
REQUIRED_CHECKS_FILE = "{{PFLICHT_CHECK_LISTE}}"  # Datei im Repo, ein Check-Name je Zeile
WORKFLOW = "{{WORKFLOW_DATEI}}"  # z. B. pr.yml
WORKSHOP_PATHS = ("{{WERKSTATT_PFADE}}",)  # z. B. ".github/workflows/", Waechter, Listen
GATE_AUTHORS = ("{{GATE_AUTOREN}}",)  # Logins, deren Gate-Kommentare zaehlen
STAGE_SCRIPT = ""  # Pfad von stufe.py im Repo; leer: keine Stufen, jeder Pflicht-Check laeuft
STAGE_CHECK = "stufe"  # Job in ci-werkstatt.yml, zugleich Titel seiner Meldung
FULL_RUN_MAX_AGE = timedelta(days=2)  # nur mit Stufen: so alt darf der letzte Volllauf sein
# Sperrpfade: die Pruefer (Agents, Skills, Hooks, Einstellungen) und jeder Ladeweg fuer
# Anweisungen -- CLAUDE.md, CLAUDE.local.md und AGENTS.md in jedem Ordner, .claude/rules/ in
# jedem Ordner, Output-Styles, Agent-Memory. Gleich der Liste in ci-werkstatt.yml (zweimal).
LOCKED_PATHS = re.compile(
    r"^\.claude/(agents|skills|hooks|output-styles)/|^\.claude/settings[^/]*\.json$"
    r"|^\.claude/agent-memory[^/]*/|(^|/)\.claude/rules/|(^|/)(CLAUDE|CLAUDE\.local|AGENTS)\.md$",
    re.IGNORECASE,
)
# Weitere einzelne Dateien des Projekts per Entscheidung, z. B. eine Token-Datei, die ein
# Bildvergleich byte-gleich verlangt. Regeldatei und jede CLAUDE.md deckt LOCKED_PATHS ab.
LOCKED_FILES: tuple[str, ...] = ()
# Soll-Bilder, die das Gate-Ja ueberdauern duerfen, z. B. re.compile(r"^tests/bilder/.+\.png$").
# None: Jeder neue Commit braucht ein neues Urteil. Siehe reference/gruen-und-gate.md.
REFERENCE_IMAGES: re.Pattern[str] | None = None
# --ignore-submodules=none: Sonst verschweigt `ignore = all` in .gitmodules einen neuen Stand.
DIFF = ("--no-renames", "--ignore-submodules=none", "-z")
LOCKED_DIRS = (
    ":(icase).claude/agents",
    ":(icase).claude/hooks",
    ":(icase).claude/skills",
    ":(icase).claude/output-styles",
    ":(glob,icase).claude/agent-memory*/**",
)
LOADING_PATHS = (
    ":(glob,icase)**/CLAUDE.md",
    ":(glob,icase)**/CLAUDE.local.md",
    ":(glob,icase)**/AGENTS.md",
    ":(glob,icase)**/.claude/rules/**",
)
SETTINGS_GLOB = ":(glob,icase).claude/settings*.json"
SETTINGS_ALLOWED_UNTRACKED = (".claude/settings.local.json",)
# Gate-Marker v1: erste Zeile des Kommentars, gleich dem Muster in gate_stop.py.
GATE_MARKER = re.compile(r"\A<!-- werkstatt-gate v1 sha=([0-9a-f]{40}) urteil=(ja|nein) -->$", re.M)
# Abschnitt "## Geprueft" reicht bis zur naechsten Ueberschrift "## ".
SCOPE_SECTION = re.compile(r"^## Gepr(?:ü|ue)ft[ \t]*$(.*?)(?=^## |\Z)", re.DOTALL | re.MULTILINE)
MIN_SCOPE_CHARS = 20  # Buchstaben/Ziffern im Abschnitt "Geprueft"
DEPENDABOT_LOGINS = ("dependabot[bot]", "app/dependabot", "dependabot")


class Red(Exception):
    """Ein G-Punkt ist nicht erfuellt; der Text nennt ihn."""


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, encoding="utf-8").stdout


def gh_json(*args: str) -> object:
    return json.loads(run("gh", *args))


def required_checks() -> list[str]:
    text = run("git", "show", f"origin/main:{REQUIRED_CHECKS_FILE}")
    return [z.strip() for z in text.splitlines() if z.strip() and not z.startswith("#")]


def changed_files(pr: str, sha: str) -> list[str]:
    run("git", "fetch", "origin", f"pull/{pr}/head")
    fetched = run("git", "rev-parse", "FETCH_HEAD").strip()
    if fetched != sha:
        raise Red(f"G-2: PR-Kopf hat sich bewegt ({sha} gegen geholt {fetched}) -- neu starten")
    # -z: Ohne das maskiert git Pfade mit Umlauten in Anfuehrungszeichen, und ein Sperrpfad-Muster
    # mit ^ greift nicht mehr.
    diff = run("git", "diff", *DIFF, "--name-only", f"origin/main...{sha}")
    return [path for path in diff.split("\0") if path]


def check_runs(sha: str) -> dict[str, dict[str, object]]:
    data = gh_json("api", f"repos/{REPO_SLUG}/commits/{sha}/check-runs?per_page=100")
    assert isinstance(data, dict)
    if data["total_count"] > len(data["check_runs"]):
        raise Red(f"G-1: mehr als {len(data['check_runs'])} Check-Runs, Liste unvollstaendig")
    # Derselbe Name kann mehrfach vorkommen, etwa durch workflow_dispatch auf dem PR-Branch. Rot
    # oder offen schlaegt gruen; die Reihenfolge der API entscheidet nicht.
    rank = {"skipped": 0, "success": 1}

    def badness(check: dict[str, object]) -> int:
        return rank.get(str(check["conclusion"]), 2)

    worst: dict[str, dict[str, object]] = {}
    for check in data["check_runs"]:
        known = worst.get(check["name"])
        if known is None or badness(check) > badness(known):
            worst[check["name"]] = check
    return worst


def compute_stage(sha: str) -> dict[str, object]:
    """Stufe mit der Regel aus origin/main, nicht mit der des PR."""
    rule = run("git", "show", f"origin/main:{STAGE_SCRIPT}")
    result = subprocess.run(
        [sys.executable, "-", "--basis", "origin/main", "--kopf", sha],
        input=rule, check=True, capture_output=True, encoding="utf-8",
    )  # fmt: skip
    data = json.loads(result.stdout)
    assert isinstance(data, dict)
    return data


def g1_stage(runs: dict[str, dict[str, object]], stage: dict[str, object]) -> None:
    """Mit welcher Stufe lief die CI? Testauswahl und Gate-Umfang haengen daran."""
    check = runs.get(STAGE_CHECK, {})
    if check.get("conclusion") != "success":
        raise Red(f"G-1: Check {STAGE_CHECK!r} ist {check.get('conclusion')!r}, nicht success")
    notes = gh_json("api", f"repos/{REPO_SLUG}/check-runs/{check['id']}/annotations")
    assert isinstance(notes, list)
    found = [n["message"] for n in notes if n.get("title") == STAGE_CHECK]
    match = re.fullmatch(r"([SML]) (\S+)", found[0]) if len(found) == 1 else None
    if not match:
        raise Red(f"G-1: Stufe des CI-Laufs nicht lesbar: {found}")
    now, sides = str(stage["stufe"]), stage["seiten"]
    assert isinstance(sides, list)
    if "SML".index(now) > "SML".index(match[1]) or not set(sides) <= set(match[2].split(",")):
        raise Red(f"G-1: Stufe gestiegen: CI lief mit {found[0]}, jetzt {now} {','.join(sides)}")


def g1_checks(runs: dict[str, dict[str, object]], may_skip: object = ()) -> None:
    assert isinstance(may_skip, (list, tuple))
    for name in required_checks():
        conclusion = runs.get(name, {}).get("conclusion")
        if conclusion == "skipped" and name in may_skip:
            continue
        if conclusion != "success":
            raise Red(f"G-1: Pflicht-Check {name!r} ist {conclusion!r}, nicht success")


def was_red(job: dict[str, Any]) -> bool:
    """Gescheitert, nicht nur abgebrochen? Ein verlorener Runner hat keinen roten Schritt."""
    if any(step["conclusion"] == "failure" for step in job.get("steps") or []):
        return True
    if job["conclusion"] != "cancelled":
        return bool(job["conclusion"] == "timed_out")
    # Die Zeitgrenze meldet GitHub als `cancelled`; nur die Annotation verraet sie. Ein haengender
    # Test ist ein Fund, kein Abbruch.
    url = f"repos/{REPO_SLUG}/check-runs/{job['id']}/annotations?per_page=100"
    notes = gh_json("api", url)
    assert isinstance(notes, list)
    return any("maximum execution time" in (note["message"] or "") for note in notes)


def g1_reruns(sha: str) -> None:
    """Ein roter Pflicht-Check bleibt rot, auch wenn ein Neustart auf derselben SHA gruen wird.

    Neu starten darf man nur nach einem Abbruch. Die API zeigt am Commit nur den letzten Versuch,
    deshalb liest das Skript die frueheren nach.
    """
    required = required_checks()
    data = gh_json("api", f"repos/{REPO_SLUG}/actions/runs?head_sha={sha}&per_page=100")
    assert isinstance(data, dict)
    if data["total_count"] > len(data["workflow_runs"]):
        raise Red("G-1: zu viele Laeufe zum PR-Kopf, Liste unvollstaendig")
    for ci_run in data["workflow_runs"]:
        for attempt in range(1, ci_run["run_attempt"]):
            url = f"repos/{REPO_SLUG}/actions/runs/{ci_run['id']}/attempts/{attempt}/jobs"
            page = gh_json("api", f"{url}?per_page=100")
            assert isinstance(page, dict)
            if page["total_count"] > len(page["jobs"]):
                raise Red("G-1: zu viele Jobs im Lauf, Liste unvollstaendig")
            for job in page["jobs"]:
                if job["name"] in required and was_red(job):
                    raise Red(
                        f"G-1: {job['name']!r} war in Versuch {attempt} rot, ein Neustart hebt "
                        "das nicht auf -- beheben, neuer Commit"
                    )


def g3_up_to_date(sha: str) -> None:
    probe = subprocess.run(["git", "merge-base", "--is-ancestor", "origin/main", sha])
    if probe.returncode != 0:
        raise Red("G-3: PR-Kopf enthaelt origin/main nicht -- gh pr update-branch, kein Rebase")


def is_locked(path: str) -> bool:
    locked_files = {f.lower() for f in LOCKED_FILES}
    return bool(LOCKED_PATHS.search(path)) or path.lower() in locked_files


def g4_locked_paths(files: list[str]) -> None:
    touched = [f for f in files if is_locked(f)]
    if touched:
        raise Red(f"G-4: Sperrpfad beruehrt: {', '.join(touched)}")
    # Offen: Waechter und Skip-Erlaubnisliste aus origin/main gegen den PR-Diff ausfuehren.


def worktree_paths() -> list[str]:
    porcelain = run("git", "worktree", "list", "--porcelain")
    paths = [z.split(" ", 1)[1] for z in porcelain.splitlines() if z.startswith("worktree ")]
    missing = [p for p in paths if not os.path.isdir(p)]
    if missing:
        raise Red(f"G-4: Worktree fehlt ({', '.join(missing)}) -- git worktree prune, neu starten")
    return paths


def g4_working_copy() -> None:
    """Arbeitskopie-Abgleich: G-4 schuetzt den Commit-Weg, nicht die laufende Session."""
    locked = [*LOCKED_DIRS, *LOADING_PATHS, SETTINGS_GLOB, *LOCKED_FILES]
    for wt in worktree_paths():
        changed = run("git", "-C", wt, "diff", "--name-only", "origin/main", "--", *locked)
        if changed.strip():
            raise Red(f"G-4: Sperrpfad in der Arbeitskopie {wt} geaendert: {changed.splitlines()}")
        # Ohne --exclude-standard: ignorierte Dateien zaehlen mit.
        # Auch __pycache__ zaehlt: Eine passende .pyc ersetzt beim Import die Quelle. Hooks
        # laufen deshalb mit `python -B` (LP-8), dann entsteht legitim keine.
        untracked = run(
            "git", "-C", wt, "ls-files", "--others", "--", *LOCKED_DIRS, *LOADING_PATHS
        ).splitlines()
        if untracked:
            raise Red(f"G-4: ungetrackte Datei unter einem Sperrpfad in {wt}: {untracked}")
        settings = run("git", "-C", wt, "ls-files", "--others", "--", SETTINGS_GLOB).splitlines()
        foreign = [s for s in settings if s not in SETTINGS_ALLOWED_UNTRACKED]
        if foreign:
            raise Red(f"G-4: fremde ungetrackte Einstellungsdatei in {wt}: {foreign}")
        for name in [
            *settings,
            *run("git", "-C", wt, "ls-files", "--", SETTINGS_GLOB).splitlines(),
        ]:
            with open(f"{wt}/{name}", encoding="utf-8") as datei:
                if "disableAllHooks" in datei.read():
                    raise Red(f"G-4: disableAllHooks in {wt}/{name}")


def last_run(*events: str) -> dict[str, str] | None:
    """Juengster abgeschlossener Lauf auf main; ohne Ereignis der juengste ueberhaupt."""
    found: list[dict[str, str]] = []
    for selector in [("--event", event) for event in events] or [()]:
        runs = gh_json(
            "run", "list", "--workflow", WORKFLOW, "--branch", "main", *selector,
            "--status", "completed", "--limit", "1", "--json", "conclusion,createdAt",
        )  # fmt: skip
        assert isinstance(runs, list)
        found += runs
    return max(found, key=lambda r: r["createdAt"], default=None)


def g6_push_run() -> None:
    """Nur mit Stufen: Pflicht-Checks laufen erst im Push-Lauf, also muss er fertig sein."""
    runs = gh_json(
        "run", "list", "--workflow", WORKFLOW, "--branch", "main", "--event", "push",
        "--limit", "1", "--json", "status,conclusion,headSha",
    )  # fmt: skip
    assert isinstance(runs, list)
    if not runs or runs[0]["headSha"] != run("git", "rev-parse", "origin/main").strip():
        raise Red("G-6: kein Push-Lauf zum Kopf von main -- abwarten; sonst Label nacharbeit")
    if runs[0]["status"] != "completed":
        raise Red("G-6: Push-Lauf auf main laeuft noch -- abwarten")
    if runs[0]["conclusion"] != "success":
        raise Red("G-6: main ist rot -- nur PRs mit Label nacharbeit")


def g6_main_green(labels: list[str]) -> None:
    if "nacharbeit" in labels:
        return
    if STAGE_SCRIPT:
        # Der Push-Lauf nach S und M holt nur Jobs nach. Entfallene Tests faehrt erst der Volllauf:
        # Fehlt er oder ist er rot, deckt ein gruener Push-Lauf das nicht zu. Umgekehrt auch nicht:
        # merge-vermerk laeuft nur beim Push. Beide muessen fuer sich gruen sein.
        full = last_run("schedule", "workflow_dispatch")
        oldest = datetime.now(UTC) - FULL_RUN_MAX_AGE
        if full is None or datetime.fromisoformat(full["createdAt"]) < oldest:
            raise Red("G-6: kein aktueller Volllauf auf main -- von Hand starten")
        if full["conclusion"] != "success":
            raise Red("G-6: letzter Volllauf auf main ist rot -- nur PRs mit Label nacharbeit")
        g6_push_run()
        return
    latest = last_run()
    if latest and latest["conclusion"] != "success":
        raise Red("G-6: main ist rot -- nur PRs mit Label nacharbeit")


def is_workshop(path: str) -> bool:
    return any(path.startswith(p) for p in WORKSHOP_PATHS)


def g7_workshop(files: list[str]) -> None:
    if any("{{" in path for path in WORKSHOP_PATHS):
        raise Red("G-7: Platzhalter in WORKSHOP_PATHS nicht ersetzt")
    workshop = [f for f in files if is_workshop(f)]
    if workshop and len(workshop) != len(files):
        raise Red("G-7: Werkstatt-PR mit Dateien ausserhalb der Werkstatt-Pfade")
    # Offen: Lockerung nur mit genau einem vollstaendigen Abweichungseintrag; Werte aus
    # Entscheidungen nie lockerbar.


def scope_is_filled(body: str) -> bool:
    match = SCOPE_SECTION.search(body)
    if not match:
        return False
    return len(re.findall(r"[^\W_]", match.group(1))) >= MIN_SCOPE_CHARS


def only_reference_images(commit: str) -> bool:
    """Aendert dieser Commit nur Soll-Bilder? Ein Merge, eine Loeschung oder ein Symlink: nein."""
    if REFERENCE_IMAGES is None or len(run("git", "log", "-1", "--format=%P", commit).split()) != 1:
        return False
    raw = run("git", "diff", *DIFF, "--raw", f"{commit}^", commit).split("\0")
    changes = list(zip(raw[0::2], raw[1::2], strict=False))  # ":alt neu sha sha Art", Pfad
    for meta, path in changes:
        # Modus 100644 vorher (oder neu) und nachher: kein Symlink, kein Submodul, keine Loeschung.
        old, new = meta.lstrip(":").split()[:2]
        regular = new == "100644" and old in ("000000", "100644")
        if not regular or not REFERENCE_IMAGES.search(path):
            return False
    return bool(changes)


def judged_commit(sha: str, marked: set[str]) -> str:
    """Juengster Commit mit Urteil, wenn danach nur Soll-Bilder kamen; sonst der PR-Kopf."""
    commit = sha
    while commit not in marked:
        if not only_reference_images(commit):
            return sha
        commit = run("git", "rev-parse", f"{commit}^").strip()
    return commit


def g8_gate(pr: str, sha: str, author: str, files: list[str]) -> None:
    if author in DEPENDABOT_LOGINS and not any(is_workshop(f) for f in files):
        return
    data = gh_json("pr", "view", pr, "--json", "comments")
    assert isinstance(data, dict)
    verdicts: list[tuple[str, str, str]] = []
    for comment in data["comments"]:
        match = GATE_MARKER.search(comment["body"].strip())
        if not match:
            continue
        login = (comment.get("author") or {}).get("login")
        if login not in GATE_AUTHORS:
            continue  # Marker fremder oder geloeschter Konten zaehlen nicht
        verdicts.append((match.group(1), match.group(2), comment["body"]))
    if sum(1 for _, verdict, _ in verdicts if verdict == "nein") >= 2:
        raise Red("G-8: zweites Gate-nein im PR -- PR bleibt ungemergt, naechster Block")
    judged = judged_commit(sha, {v[0] for v in verdicts})
    at_head = [v for v in verdicts if v[0] == judged]
    if len(at_head) != 1:
        raise Red(f"G-8: {len(at_head)} Gate-Marker zu {judged}, verlangt genau einer")
    _, verdict, body = at_head[0]
    if verdict != "ja":
        raise Red(f"G-8: Gate-Urteil zu {judged} ist nein")
    if not scope_is_filled(body):
        raise Red("G-8: Gate-Urteil ohne Pruefumfang")


def main(argv: list[str]) -> int:
    check_only = "--pruefen" in argv
    pr = next(a for a in argv if not a.startswith("--"))
    run("git", "fetch", "origin")
    info = gh_json("pr", "view", pr, "--json", "headRefOid,labels,author")
    assert isinstance(info, dict)
    sha: str = info["headRefOid"]
    labels = [label["name"] for label in info["labels"]]
    author: str = info["author"]["login"]
    try:
        files = changed_files(pr, sha)
        runs = check_runs(sha)
        stage = compute_stage(sha) if STAGE_SCRIPT else None
        if stage:
            g1_stage(runs, stage)
        g1_checks(runs, stage["entfaellt"] if stage else ())
        g1_reruns(sha)
        # G-2: Merge per --match-head-commit; SHA-Vergleich des Testberichts offen (Docstring).
        g3_up_to_date(sha)
        g4_locked_paths(files)
        g4_working_copy()
        # G-5 offen: Lebenszeichen je Pflicht-Check > 0.
        g6_main_green(labels)
        g7_workshop(files)
        g8_gate(pr, sha, author, files)
    except Red as reason:
        print(f"ROT {reason}")
        return 1
    if check_only:
        print(f"GRUEN {sha} (Pruefmodus, kein Merge)")
        return 0
    run(
        "gh", "pr", "merge", pr, "--merge", "--match-head-commit", sha,
        "--body", f"Gemergt-durch: merge-gruen {sha}",
    )  # fmt: skip
    print(f"GEMERGT {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
