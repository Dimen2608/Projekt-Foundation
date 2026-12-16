# Projekt-Foundation

Ein Toolkit, das beliebige Software-Projekte in einen Zustand bringt, in dem Menschen und
AI-Agents ohne Raten daran arbeiten können — mit dem kleinstmöglichen Satz an Dokumenten,
der dafür ausreicht.

> **NO FEATURE WORK ON AN UNRESOLVED FOUNDATION.**
> **The foundation must remain smaller than the system it enables.**

<details>
<summary><b>In English</b> — what this is, and a heads-up about the language</summary>

**The documentation in this repository is written in German.** Only the structural keywords
are English (`PASS` / `BLOCKED`, `Context` / `Decision` / `Consequences`, section names such
as `Purpose`, `Scope`, `MVP`) — a deliberate split, recorded in
[ADR-0005](docs/decisions/ADR-0005-dokumentationssprache.md): everything the validator reads
is English, everything a human reads is German.

**What it does.** Projekt-Foundation prepares a codebase for implementation — by humans or
AI agents — using the smallest set of documents that makes guessing unnecessary. It is an
AI-assisted development foundation, currently optimized for **Claude Code** and **Cursor**;
`AGENTS.md` covers other tools as a shared context file. It ships as:

- a **Claude Code skill** `project-foundation` that walks an agent through
  `DISCOVER → ASSESS → ASK → DECIDE → GENERATE → VALIDATE → AUDIT`, with templates for every
  foundation file;
- a second skill **`project-rethink`** for projects whose documents and code have drifted
  apart — nobody can say what the system does today. It measures the codebase, writes down its
  current behaviour as a specification, registers every gap, turns recurring questions into
  decisions with a filter sentence, and pins the behaviour with characterization tests
  (`MEASURE → MAP → GAPS → DECIDE → GUARD → HANDOFF`). It ends where `project-foundation`
  begins. Three agents (implementer, reviewer as gate, number checker) carry the role split;
- a third skill **`project-orchestrate`** for the work after `FOUNDATION READY`: one main
  session steers worker sessions across one or more repos, hands out work as blocks with a
  testable acceptance criterion, has every block checked by a gate, and keeps handoffs and state
  in its home repo (`SETUP → PLAN → DISPATCH → GATE → INTEGRATE`). Workers are real sessions —
  in other repos, on other machines — that you open with Remote Control; orchestrator and
  workers talk via `SendMessage`. Two agents (block worker, gate) carry the split;
- a fourth skill **`project-werkstatt`** for repos where an AI build session merges green PRs
  on its own: four role templates (implementer, test author, gate, retrospective), a definition
  of "green" checked by a merge script instead of branch protection, a blocking AI gate bound to
  the head SHA, locked rule paths with signed human commits, guardrails as deny rules outside the
  repo, an ASVS-based security catalog, isolated dev environments per worktree, a definition of
  done with git workflow, every instruction loading path locked, ready-to-copy templates for
  agents, hooks, skills with evals, `CLAUDE.md` and rules file, optional review tiers (S/M/L)
  computed from the diff, with every skipped check caught up on `main` or in the nightly run, staging automatic and prod only by
  a human, followed by a walking skeleton as a separate phase;
- a **CLI** (`foundation-validate <path>`) that checks a project for structure, missing
  answers and contradictions. Exit code `0` means `FOUNDATION VALID`, `1` means at least
  one structural blocker.

The validator only checks what is machine-decidable: file existence, structure, permitted
status values, and contradictions between the source-of-truth documents. It therefore says
`FOUNDATION VALID`, never `FOUNDATION READY` — that verdict is the result of the full
process: machine validation, then a qualitative review, then the human decisions that
neither of those can make.

Which files a project needs follows from the questions it must answer, not from a fixed
list: an ADR is required only when a load-bearing decision exists, and `STATUS.md` only
when the current state is not otherwise visible.

The path convention is strict on purpose: a missing `docs/PROJECT.md` is not satisfied by an
existing `KONZEPT.md`. The validator names the near miss in its message, but the finding stays
blocking — see [ADR-0008](docs/decisions/ADR-0008-strikte-pfade-mit-beinahe-treffern.md) for
the reasoning. The one exception is the location of ADRs: a project that keeps them in
`docs/adr/` or in a single decisions file states that path in its `Architecture Decisions` row
([ADR-0012](docs/decisions/ADR-0012-entscheidungsort-ist-deklarierbar.md)) instead of
restructuring.

Everything is read-only: the validator never writes into a project it inspects.

</details>

Es besteht aus fünf Teilen:

- **Skill `project-foundation`** — führt einen Agenten durch
  `DISCOVER → ASSESS → ASK → DECIDE → GENERATE → VALIDATE → AUDIT`, inklusive Vorlagen
  für alle Foundation-Dateien.
- **Skill `project-rethink`** — der Weg davor, für ein Projekt, dessen Dokumente und Code
  auseinandergelaufen sind: `MEASURE → MAP → GAPS → DECIDE → GUARD → HANDOFF`. Misst den
  Bestand, schreibt fest, was das System heute tut, registriert Lücken, entscheidet
  Grundsatzfragen als Filter und nagelt das Verhalten mit absichernden Tests fest. Endet dort,
  wo `project-foundation` anfängt. Drei Agents (Umsetzer, Gutachter als Tor, Zahlenprüfer)
  tragen die Rollentrennung.
- **Skill `project-orchestrate`** — der Weg danach, für Vorhaben, die größer sind als eine
  Session: `SETUP → PLAN → DISPATCH → GATE → INTEGRATE`. Eine Hauptsession (Orchestrator)
  steuert Worker-Sessions über ein oder mehrere Repos, vergibt Aufgaben als Blöcke mit
  prüfbarem Abnahmekriterium, lässt jeden Block durch ein Tor prüfen und führt Übergaben und
  Stand im Heimat-Repo. Worker sind echte Sessions, auch in anderen Repos und auf anderen
  Rechnern, per Remote Control erreichbar; gesprochen wird per `SendMessage`. Zwei Agents
  (Blockarbeiter, Tor) tragen die Trennung (ADR-0014).
- **Skill `project-werkstatt`** — für ein Repo, in dem eine KI-Bau-Session grüne PRs selbst
  mergt: vier Rollen als Vorlagen (Umsetzer, Test-Autor, Gate, Rückschau), eine Grün-Definition,
  die ein Merge-Skript statt eines Branch-Schutzes prüft, ein blockierendes KI-Gate mit
  SHA-Bindung, gesperrte Regelpfade mit signierten Commits des Menschen, Leitplanken als
  Deny-Regeln außerhalb des Repos, ein Sicherheitskatalog nach ASVS mit Level-Wahl, isolierte
  Dev-Umgebungen je Worktree, Staging automatisch und Prod nur durch den Menschen, danach ein
  Walking Skeleton als eigene Phase (ADR-0018, ADR-0020). Seit ADR-0021 mit Definition of Done,
  Git-Ablauf, gesperrten Ladewegen und ausformulierten Vorlagen für Agents, Hooks, Skills mit Evals,
  `CLAUDE.md` und Regeldatei. Seit ADR-0023 optional mit abgestufter Prüfung: Ein Skript rechnet aus
  dem Diff die Stufe S, M oder L und damit, was im PR entfällt und später nachläuft. Offene Teile sind als
  offen markiert.
- **CLI `foundation-validate`** — prüft ein Projekt maschinell auf Struktur, fehlende
  Entscheidungen und Widersprüche und erzeugt den Audit-Report.

## Voraussetzungen

- Python ≥ 3.11 (nur für das CLI)
- Claude Code (nur für den Skill)

## Installation

### Skill in einem anderen Projekt

```bash
/plugin marketplace add Dimen2608/Projekt-Foundation
/plugin install project-foundation@projekt-foundation
```

Danach greift `project-foundation` automatisch bei Anfragen wie „setz das Projekt auf",
„bau die Foundation" oder „ist das Repo bereit für Implementierung" — und `project-rethink`
bei „die Doku stimmt nicht mehr mit dem Code überein", „wo stehen wir wirklich" oder „Neubau
oder Umbau" — und `project-orchestrate` bei „Hauptsession soll andere Sessions steuern" oder
„Arbeit in Blöcke aufteilen und verteilen" — und `project-werkstatt` bei „Werkstatt aufsetzen"
oder „grün heißt mergen absichern". Die Agents sind nach `/reload-plugins` oder einem
Neustart verfügbar.

### CLI

```bash
git clone https://github.com/Dimen2608/Projekt-Foundation.git
cd Projekt-Foundation
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Nutzung

```bash
foundation-validate /pfad/zum/projekt
```

Ohne Installation:

```bash
python -m foundation_validate /pfad/zum/projekt
```

Exit-Codes:

| Code | Bedeutung |
| --- | --- |
| 0 | Keine strukturellen Blocker — `FOUNDATION VALID` |
| 1 | Mindestens ein struktureller Blocker — `FOUNDATION INVALID` |
| 2 | Ungültiger Pfad |

Beispielausgabe:

```
╔══════════════════════════════════════╗
║    PROJECT FOUNDATION VALIDATION     ║
╚══════════════════════════════════════╝

Project Definition       OK
Architecture             OK
Development Setup        NOT CHECKED
...

OK = no structural finding. NOT CHECKED = no machine-checkable rule here.

Blocking Issues: 0
Warnings: 0

========================================

FOUNDATION VALID
```

## Drei Ebenen

Der Validator ist Ebene 1: Existenz, Struktur, erlaubte Statuswerte, Widersprüche. Ebene 2
ist das inhaltliche Review durch den Skill, Ebene 3 der Mensch mit den Entscheidungen, die
keine Maschine treffen darf. `FOUNDATION READY` ist das Ergebnis aller drei — **nie die
Ausgabe eines Programms** (ADR-0010). Die Ebenen im Einzelnen definiert der Skill
(`plugins/project-foundation/skills/project-foundation/SKILL.md`).

Was der Validator ausdrücklich **nicht** kann:

- beurteilen, ob Architektur, Scope oder Teststrategie taugen;
- erkennen, ob ein Dokument inhaltlich stimmt oder nur ausgefüllt aussieht;
- zusichern, dass ein Projekt frei von Secrets ist. Er prüft Secret-*Hygiene*
  (`.env` nicht committet, `.env` in `.gitignore`). Wer die Zusicherung braucht, nutzt
  GitHub Secret Scanning oder `gitleaks`.

## Welche Dateien ein Projekt braucht

Nicht jedes Projekt braucht denselben Satz. Pflicht ist ein Artefakt, wenn ohne es eine
notwendige Frage unbeantwortet bliebe (ADR-0011):

| Frage | Artefakt | Wann |
| --- | --- | --- |
| Wie starte und benutze ich es? | `README.md` | immer |
| Was bauen wir, was nicht? | `docs/PROJECT.md` | immer |
| Wie ist es strukturiert? | `docs/ARCHITECTURE.md` | immer |
| Woran erkennt ein Werkzeug die Foundation? | `.project-foundation.yml` | immer |
| Was muss ein AI-Agent wissen? | `CLAUDE.md` oder `AGENTS.md` | immer |
| Warum wurde so entschieden? | `docs/decisions/` | nur bei tragender Entscheidung |
| Was gilt gerade? | `STATUS.md` | wenn der Zustand nicht ohnehin sichtbar ist |

Ob ADRs nötig sind, beantwortet das Projekt selbst — mit einer Zeile
`Architecture Decisions | REQUIRED` oder `NOT REQUIRED` in `docs/ARCHITECTURE.md`. Liegen die
ADRs woanders als in `docs/decisions/`, nennt dieselbe Zeile den Ort (ADR-0012).

## Wann Implementierung blockiert ist

Nicht pauschal. **Foundation Work** (Dokumente, ADRs, Aufräumen) ist immer erlaubt,
**Bugfixes** sind erlaubt, sobald Scope und Kontext klar sind — nur **Feature-Arbeit**
wartet auf `FOUNDATION READY`. Die Regel richtet sich gegen Architekturentscheidungen,
die stillschweigend durch Code getroffen werden, nicht gegen einen Einzeiler-Fix.

## Wenn niemand mehr sagen kann, was das System tut

`project-foundation` setzt voraus, dass sich der Ist-Zustand beschreiben lässt. Ist das nicht
mehr der Fall — die Dokumente beschreiben ein System, das der Code nicht mehr ist; jede
Prüfrunde findet dieselben Themen und macht daraus neue Aufgaben —, dann zuerst
`project-rethink`. Er erzeugt genau das Wissen, das die Discovery sonst raten müsste, und
übergibt an `DISCOVER`. Ein Projekt, das beschreiben kann, was es tut, braucht ihn nicht
(ADR-0013).

## Wenn ein Vorhaben größer ist als eine Session

Nach `FOUNDATION READY` kann `project-orchestrate` die Ausführung übernehmen. `SETUP` ist ein
geführtes Interview: Heimat-Repo, weitere Repos, Merge-Modus (Standard: du mergst), ob der
Orchestrator per Remote Control erreichbar ist, und welcher Skill oder Agent für welche Aufgabenart zuständig ist — fehlende werden
gesucht und einzeln zur Installation vorgeschlagen. Danach schneidet der Orchestrator Blöcke,
vergibt sie an Worker-Sessions, die du mit Remote Control in den Ziel-Repos öffnest und die sich
per `SendMessage` melden, nimmt Übergaben erst nach dem Tor ab und führt alles unter `orchestrate/` im
Heimat-Repo. Er baut selbst nicht, und er ist kein Projektmanagement: keine Termine, keine
Roadmap (ADR-0014).

## Ein persönlicher Assistent über allen Projekten

`kits/pa/` ist ein Gerüst für eine Meta-Session über allen Projekten: Sie plant und
entscheidet mit dir, führt Board und Entscheidungen und steuert die Arbeits-Sessions der
Projekte. Kopiervorlage, nicht Teil des Plugins; Einrichtung und ehrliche Grenzen in
[kits/pa/README.md](kits/pa/README.md) (ADR-0022).

## AI-Unterstützung

Ausgelegt auf **Claude Code** (Skill, `CLAUDE.md`) und **Cursor** (`.cursor/rules/`),
plus `AGENTS.md` als werkzeugübergreifende Datei. Kein universelles Agent-System — was
darüber hinaus geht, müsste ein anderes Projekt bauen.

## Entwicklung

```bash
pip install -e ".[dev]"     # install
ruff format .               # format
ruff check .                # lint
mypy                        # typecheck
pytest                      # test
```

Es gibt keinen Build-Schritt — das Projekt erzeugt kein Artefakt (siehe ADR-0006).

## Aufbau

```
plugins/project-foundation/   Das Plugin: vier Skills (Reference, Vorlagen), fünf Agents
src/foundation_validate/      Der Validator
examples/taskflow/            Ein vollständig ausgefülltes Beispielprojekt
kits/pa/                      Kopiervorlage für einen persönlichen Assistenten (PA)
docs/                         Foundation dieses Repos (Dogfooding)
```

## Dokumentation

| Frage | Datei |
| --- | --- |
| Was bauen wir? | `docs/PROJECT.md` |
| Wie ist es strukturiert? | `docs/ARCHITECTURE.md` |
| Warum wurde so entschieden? | `docs/decisions/` |
| Was gilt gerade? | `STATUS.md` |
| Was ist passiert? | `PROGRESS.md` |

## Lizenz

MIT
