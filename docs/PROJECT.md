# Projekt-Definition — Projekt-Foundation

> Source of Truth für **was** gebaut wird. Architektur steht in `docs/ARCHITECTURE.md`,
> der aktuelle Zustand in `STATUS.md`.

## Purpose

Ein wiederverwendbares Toolkit, das beliebige Software-Projekte in einen Zustand bringt,
in dem Menschen und AI-Agents ohne Rückfragen und ohne Raten arbeiten können — mit dem
kleinstmöglichen Satz an Dokumenten, der dafür ausreicht — und das, wenn ein Vorhaben größer ist
als eine Session, die Ausführung danach in Blöcken über mehrere Sessions steuert.

## Problem

Neue Projekte starten typischerweise mit einem von zwei Fehlern:

1. **Zu wenig Foundation** — kein definierter Scope, keine dokumentierte Architektur,
   keine festgehaltenen Entscheidungen. Agents und neue Teammitglieder erfinden
   Anforderungen, treffen implizit Architekturentscheidungen und produzieren Drift.
2. **Zu viel Foundation** — Kubernetes, Microservices und sechs Observability-Tools für
   eine App mit zwölf Nutzern; Dokumentation, die sich selbst widerspricht, weil dieselbe
   Information an vier Stellen steht.

Beides kostet mehr, als es einbringt. Es fehlt ein reproduzierbarer Prozess, der die
Foundation *ausreichend* und gleichzeitig *klein* macht — und der prüfbar ist statt
Meinungssache.

## Target Users

- **Primär:** Entwickler und Tech Leads, die ein neues Projekt aufsetzen oder ein
  bestehendes für AI-gestützte Entwicklung nachrüsten.
- **Sekundär:** AI-Agents (Claude Code, Cursor), die den Prozess selbst ausführen und
  dabei an Stop-Conditions gebunden sind.

## Core Value

Eine belastbare Ja/Nein-Aussage mit benannten Blockern statt einer Prozentzahl — kein
„92 % fertig". Auf zwei getrennten Ebenen, damit keine davon mehr behauptet, als sie
belegen kann: **FOUNDATION VALID** (maschinell, durch das CLI) und **FOUNDATION READY**
(inhaltlich, durch Review und Mensch). Siehe ADR-0010.

## Scope

### MVP

- Skill `project-foundation`, der den vollständigen Prozess
  DISCOVER → ASSESS → ASK → DECIDE → GENERATE → VALIDATE → AUDIT führt.
- Skill `project-rethink` (seit 0.4.0, ADR-0013), der ein Projekt, dessen Dokumente und Code
  auseinandergelaufen sind, durch MEASURE → MAP → GAPS → DECIDE → GUARD → HANDOFF in den
  Zustand bringt, ab dem `project-foundation` ohne Raten übernehmen kann — mit eigenen
  Vorlagen und drei Agents (Umsetzer, Gutachter als Tor, Zahlenprüfer).
- Skill `project-orchestrate` (seit 0.5.0, ADR-0014), der nach `FOUNDATION READY` die
  Ausführung über mehrere Sessions und Repos steuert: SETUP → PLAN → DISPATCH → GATE →
  INTEGRATE, Aufgaben als Blöcke mit prüfbarem Abnahmekriterium, Tor je Block, Übergaben und
  Stand im Heimat-Repo — mit eigenen Vorlagen und zwei Agents (Blockarbeiter, Tor).
- Skill `project-werkstatt` (seit 0.8.0, ADR-0018), der in einem Repo festlegt, was „grün"
  heißt, wenn eine KI-Bau-Session selbst mergt — vier Rollen als Vorlagen, Grün-Definition mit
  Merge-Skript, blockierendes Gate, Sperrpfade, Leitplanken außerhalb des Repos, Sicherheitskatalog
  nach ASVS, isolierte Dev-Umgebungen je Worktree (seit 0.9.0, ADR-0020), Definition of Done, Git-Ablauf,
  gesperrte Ladewege und ausformulierte Vorlagen aller Sperrpfade (seit 0.10.0, ADR-0021), optional abgestufte Prüfung S/M/L aus dem Diff
  (seit 0.11.0, ADR-0023), Deploy-Weg, danach der
  Walking Skeleton als eigene Phase.
- Vorlagen für alle Foundation-Dateien (`PROJECT.md`, `ARCHITECTURE.md`, ADR, `STATUS.md`,
  `CLAUDE.md`, `AGENTS.md`, Cursor-Rule, `.env.example`, CI-Workflow, Manifest).
- CLI `foundation-validate`, das die maschinell prüfbaren Regeln durchsetzt und den
  Audit-Report im festgelegten Format erzeugt.
- Verteilung als Claude-Code-Plugin über einen Marketplace im selben Repo.
- Ein vollständig ausgefülltes Beispielprojekt unter `examples/`.
- PA-Kit unter `kits/pa/` (ADR-0022): Gerüst für einen persönlichen Assistenten über allen
  Projekten — Meta-`CLAUDE.md`, PA-Ordner, Agent `task-manager`, Einrichtung und gemessene
  Grenzen. Kopiervorlage, nicht Teil des Plugins.

### V1

- Weitere Review-Skills (`architecture-review`, `security-review`), sobald sie sich in
  der Anwendung als wiederkehrend erweisen — nicht vorab. Der erste Zuwachs war kein
  Review-Skill, sondern `project-rethink`: der Prozess **vor** DISCOVER, in einem
  Fremdprojekt entstanden und dort bewährt, bevor er hier aufgenommen wurde (ADR-0013). Der
  zweite war `project-orchestrate`, der Prozess **nach** `FOUNDATION READY` (ADR-0014).
- Manifest-Schemaversionierung mit Migrationspfad, sobald `schema_version` 2 nötig wird.

**FUTURE IDEA** (nicht umgesetzt, nicht eingeplant): den Pflichtumfang aus `project.type`
und `project.maturity` ableiten, statt ihn für alle Projekte gleich zu halten. Braucht
Erfahrungswerte aus mehreren Fremdprojekten — vorher wäre die Zuordnung erfunden
(ADR-0011).

### Out of Scope

- Code-Generierung für Zielprojekte. Die Foundation ermöglicht Implementierung, sie
  ersetzt sie nicht. `project-orchestrate` steuert Sessions, die mit den Skills des
  Zielprojekts bauen; er selbst erzeugt keinen Code.
- Projektmanagement, Ticketing, Roadmaps, Zeitschätzung. Auch `project-orchestrate` ist das
  nicht: Sein Blockplan ist ein Ausführungsvertrag ohne Termine und Prioritäten auf Zeit
  (ADR-0014). Das PA-Kit unter `kits/pa/` (ADR-0022) ändert das nicht: Es ist eine
  Kopiervorlage für die Meta-Session eines Menschen; das Toolkit selbst führt kein Board.
- Inhaltliche Bewertung von Architekturqualität durch den Validator. Er prüft Struktur
  und Widersprüche; die fachliche Bewertung bleibt beim Review.
- Sprach- oder Framework-spezifische Scaffolds (kein `create-react-app`-Ersatz).
- Secret Scanning. Der Validator prüft Secret-*Hygiene* (`.env` nicht committet, `.env`
  ignoriert) und behauptet nie, ein Projekt sei frei von Secrets. Wer das braucht, nutzt
  GitHub Secret Scanning oder `gitleaks`.
- Veröffentlichung des Validators auf PyPI (siehe ADR-0006).

## Functional Requirements

| ID | Anforderung |
| --- | --- |
| FR-1 | Der Skill führt den Foundation-Prozess in fester Phasenreihenfolge aus und beginnt keine **Feature-Implementierung** vor `FOUNDATION READY`. Foundation Work und Bugfixes mit bekanntem Scope sind davon ausgenommen. |
| FR-2 | Der Skill fragt nach, statt kritische Entscheidungen zu erfinden. |
| FR-3 | Für jede Foundation-Datei existiert genau eine Vorlage. |
| FR-4 | `foundation-validate <pfad>` prüft ein beliebiges Zielprojekt. |
| FR-5 | Der Validator erkennt Widersprüche zwischen Manifest und `STATUS.md`. |
| FR-6 | Sicherheitsrelevante `UNKNOWN`-Entscheidungen führen zu einem Blocker. |
| FR-7 | Der Validator gibt Exit-Code 0 bei `FOUNDATION VALID`, 1 bei Blockern, 2 bei ungültigem Pfad. |
| FR-10 | Der Validator behauptet nichts, was er nicht geprüft hat: kein `FOUNDATION READY`, kein `PASS` für ungeprüfte Domänen, keine Aussage über Secret-Freiheit. |
| FR-11 | Pflicht ist ein Artefakt nur, wenn ohne es eine notwendige Frage unbeantwortet bliebe. ADRs und `STATUS.md` sind bedingt, nicht pauschal. |
| FR-8 | Jeder Blocker nennt ID, Reason, Required Action und Affected Area. |
| FR-9 | Das Toolkit ist per `/plugin marketplace add` in fremden Projekten installierbar. |
| FR-12 | `project-rethink` endet, wo `project-foundation` beginnt: Sein Ausgang ist der Eingang von DISCOVER. Seine Artefakte sind keine Pflichtstellen des Validators. |
| FR-13 | `project-orchestrate` vergibt keinen Block ohne prüfbares Abnahmekriterium, keinen Bau-Block in ein Repo ohne `FOUNDATION VALID` und nimmt keinen Block ohne Tor-Freigabe ab. Der Orchestrator baut nicht; seine Artefakte sind keine Pflichtstellen des Validators. |
| FR-14 | Das Review von `project-foundation` prüft die Werkzeug-Abdeckung: Es ordnet wiederkehrenden Aufgabenarten vorhandene Skills oder Agents zu, sucht für Arten ohne Zuständigen im Marketplace und schlägt Funde einzeln vor, nie ohne Bestätigung installiert. Eine Art ohne Fund bleibt ohne Zuständigen und ist keine Warnung. Kein Validator-Teil, keine Pflichtdatei. |
| FR-15 | `project-werkstatt` liefert keine Prüfung ohne Feuert-Nachweis, lässt Prod und Rechte beim Menschen, sperrt die Regelpfade für die Bau-Session und markiert, was die Quelle offen lässt, als offen. Seine Vorlagen sind keine Pflichtstellen des Validators. |

## Non-Functional Requirements

| ID | Anforderung |
| --- | --- |
| NFR-1 | Der Validator läuft ohne Netzwerkzugriff und ohne Projekt-Kontext des Zielprojekts. |
| NFR-2 | Genau eine Laufzeit-Abhängigkeit (`PyYAML`). Jede weitere braucht eine Begründung. |
| NFR-3 | Die Foundation dieses Repos bleibt kleiner als das System, das sie ermöglicht. |
| NFR-4 | Der Validator schreibt nie in das geprüfte Projekt — reine Lesezugriffe. |
| NFR-5 | Der Validator läuft auf einer Windows-Standardkonsole (cp1252) ohne Absturz. |

## Constraints

- Python ≥ 3.11 (siehe ADR-0003).
- Dokumentation: Deutsch im Fließtext, englische Struktur-Keywords (siehe ADR-0005).
- Keine Secrets im Repository; der Validator erzwingt das für Zielprojekte.

## Open Decisions

Aktuell keine offenen Entscheidungen mit Blocking-Charakter.

| ID | Frage | Status |
| --- | --- | --- |
| OD-1 | Ob zusätzliche Review-Skills nötig sind | vertagt bis V1, entscheidet sich durch Anwendung |
| OD-2 | Ob ein fremdes ADR-Verzeichnis bei `Architecture Decisions: REQUIRED` weiter blockieren soll | entschieden 2026-09-03: B, der Ort ist deklarierbar (ADR-0012) |

**Zu OD-2.** Der Fremdtest am 2026-09-02 hat eine Schieflage gezeigt: Ein Projekt, das seine
ADRs in `docs/adr/` hält, bekommt bei ehrlichem `REQUIRED` einen Blocker (`STRUCT-010`,
ADR-0008) — schweigt es zur Frage, nur eine Warnung. Damit ist die ehrlichere Antwort die
teurere.

Entschieden wurde **A**: Es bleibt so, die Strenge von ADR-0008 wird nicht aufgeweicht. Die
Warnung `ADR-010` nennt seit demselben Tag das gefundene Verzeichnis samt Anzahl und warnt
ausdrücklich vor dem Blocker, den `REQUIRED` auslösen würde. Damit ist die Lage wenigstens
sichtbar, statt eine Falle zu sein.

**Neu entschieden am 2026-09-03, nach dem dritten Fremdtest: B.** Ein fremdes Bestandsprojekt führt 45
ADRs in einer Sammeldatei und kann nicht umbenennen; die Annahme hinter A hielt nicht. Der Ort
darf jetzt in der Zeile `Architecture Decisions` stehen (ADR-0012). Die Strenge bleibt für die
vier anderen Pflichtstellen, weil sie dort Fragen erzwingt — der Fremdtest hat gezeigt, dass
genau `Out of Scope` und die Security-Tabelle dem Projekt fehlten.
