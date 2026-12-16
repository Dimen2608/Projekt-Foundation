# Architektur — Projekt-Foundation

> Source of Truth für **wie** das System strukturiert ist. Das *Warum* einzelner
> Entscheidungen steht in `docs/decisions/`.

## Bereichsbewertung

Jeder Bereich ist bewertet mit `RELEVANT`, `NOT REQUIRED`, `FUTURE` oder `UNKNOWN`.
`UNKNOWN` bei Authentication, Authorization oder Secrets ist ein Blocker.

| Bereich | Bewertung | Begründung |
| --- | --- | --- |
| Application Architecture | RELEVANT | Vier Skills + Vorlagen + fünf Agents + CLI-Validator, siehe unten. |
| Frontend | NOT REQUIRED | Kein UI. Bedienung über Agent und Terminal. |
| Backend | NOT REQUIRED | Kein Server, kein Dienst. |
| Database | NOT REQUIRED | Kein persistenter Zustand über den Lauf hinaus. |
| Data Model | NOT REQUIRED | Nur In-Memory-Datentypen (`Finding`, `Result`). |
| Authentication | NOT REQUIRED | Lokales CLI ohne Nutzerkonzept. |
| Authorization | NOT REQUIRED | Rechte sind die des ausführenden Betriebssystem-Nutzers. |
| APIs | NOT REQUIRED | Keine Netzwerk-API. Die öffentliche Schnittstelle ist das CLI. |
| External Services | NOT REQUIRED | Keine externen Aufrufe zur Laufzeit. |
| Deployment | RELEVANT | Verteilung als Claude-Code-Plugin, siehe ADR-0001. |
| Security | RELEVANT | Secret-Hygiene in fremden Projekten (`.env`), kein Secret Scanning — und der Validator schreibt dort nie. |
| Configuration | RELEVANT | `.project-foundation.yml` im Zielprojekt. |
| Secrets | NOT REQUIRED | Das Toolkit selbst braucht keine Secrets. |
| Architecture Decisions | REQUIRED | Verteilung, Sprache, Manifest-Rolle und Report-Wortlaut sind tragende Entscheidungen — ADR-0001 bis ADR-0022. |
| Storage | NOT REQUIRED | Nur Dateisystem-Lesezugriffe im Zielprojekt. |
| Background Jobs | NOT REQUIRED | Ein Lauf ist synchron und in Millisekunden fertig. |
| Messaging / Events | NOT REQUIRED | Kein verteiltes System. |
| Caching | NOT REQUIRED | Keine teuren Operationen. |
| Multi-Tenancy | NOT REQUIRED | Ein Lauf, ein Projekt. |
| Observability | NOT REQUIRED | Ausgabe und Exit-Code sind die vollständige Beobachtbarkeit. |
| Scalability | NOT REQUIRED | Repos in dieser Größenordnung sind kein Skalierungsproblem. |
| Backup / Recovery | NOT REQUIRED | Git ist das Backup. Kein eigener Zustand. |

## Aufbau

Das Repository enthält drei Artefakte mit klar getrennten Aufgaben, dazu eine Kopiervorlage:

```
Projekt-Foundation
├── plugins/project-foundation/     Prozesswissen (4 Skills, Vorlagen, 5 Agents) → Agent liest
├── src/foundation_validate/        Maschinelle Prüfung               → CI/Mensch führt aus
├── docs/, examples/                Anwendung des Prozesses auf sich selbst
└── kits/pa/                        Kopiervorlage PA-Ebene             → Mensch kopiert einmal
```

**PA-Kit.** `kits/pa/` ist kein Teil des Plugins: ein Gerüst für eine Meta-Session über allen
Projekten, das einmal kopiert und dann gelebt wird. Die Meta-Vorlage heißt `meta-CLAUDE.md`, der
Agent liegt unter `kits/pa/agents/`, damit keine Session in diesem Repo sie als eigene Anweisung
lädt (ADR-0022).

**Warum getrennt:** Der Skill ist Prompt-Material und verändert sich mit dem Prozess.
Der Validator ist ausführbarer Code und verändert sich mit den prüfbaren Regeln. Beide
zusammen in eine Datei zu legen würde bedeuten, Prosa und Logik gemeinsam zu versionieren.

### Plugin (`plugins/project-foundation/`)

```
plugins/project-foundation/
├── skills/project-foundation/   DISCOVER → ASSESS → ASK → DECIDE → GENERATE → VALIDATE → AUDIT
├── skills/project-rethink/      MEASURE → MAP → GAPS → DECIDE → GUARD → HANDOFF
├── skills/project-orchestrate/  SETUP → PLAN → DISPATCH → GATE → INTEGRATE
├── skills/project-werkstatt/    KLÄREN → RAHMEN → ROLLEN → GATES → SPERREN → PROBEN → ÜBERGABE → WALKING SKELETON
└── agents/                      rethink-umsetzer, rethink-gutachter, rethink-zahlenpruefer,
                                 orchestrate-blockarbeiter, orchestrate-tor
```

Jeder Skill hat denselben Schnitt:

- `SKILL.md` — Einstiegspunkt, Phasenreihenfolge, absolute Regeln, Stop-Conditions.
- `reference/` — Vertiefung, die erst bei Bedarf gelesen wird.
- `templates/` — die Vorlagen, die im Zielprojekt landen.

Ein Skill lädt bewusst nur `SKILL.md` vorab; `reference/` und `templates/` werden gezielt
nachgeladen. Das hält den Kontextverbrauch klein.

**Vier Skills, eine Reihenfolge.** `project-rethink` endet dort, wo `project-foundation`
anfängt: Sein `HANDOFF` ist der Eingang von `DISCOVER`. Weil beide auf derselben Ebene liegen,
gibt es keine Vorrangregel — die Abgrenzung lebt in den beiden `description`-Feldern, die
aufeinander zeigen (ADR-0013). `project-orchestrate` beginnt nach `FOUNDATION READY` und setzt
in jedem Repo, in dem gebaut wird, `FOUNDATION VALID` voraus. Seine Trigger („mehrere Sessions
steuern") überschneiden sich nicht mit denen der Vorbereitung; die Abgrenzung steht deshalb nur
in seiner eigenen `description` (ADR-0014). `project-werkstatt` legt in einem Repo fest, was
„grün" heißt, wenn eine KI-Bau-Session selbst mergt: Rollen, Grün-Definition mit Merge-Skript,
blockierendes Gate, gesperrte Regelpfade, Leitplanken außerhalb des Repos, Sicherheitskatalog nach
ASVS, isolierte Dev-Umgebungen je Worktree (ADR-0020), Definition of Done und gesperrte Ladewege
(ADR-0021), Deploy-Weg, danach der Walking Skeleton als eigene Phase. Seine vier
Rollen sind **Vorlagen** für `.claude/agents/` im Zielprojekt, keine Plugin-Agents, weil das Muster
auf Frontmatter-Hooks beruht, die Plugin-Agents ignorieren; die Vorlagen dürfen deshalb `skills`
und `hooks` tragen (ADR-0018, ADR-0019). Seine Abgrenzung steht nur in seiner eigenen
`description`.

**Agents.** Die drei Rollen des Rethink-Prozesses sind Agent-Definitionen, keine Textbausteine:
Nur so bekommen sie eigenen Kontext, eine erzwungene Werkzeugliste und Isolation. Sie
registrieren sich als `project-foundation:rethink-<rolle>`. Die lesenden Rollen (Gutachter,
Zahlenprüfer) haben kein `Write`/`Edit`, `isolation: worktree` und die Prompt-Regel „Shell nur
lesend" — die Sperre ist damit begrenzt, nicht erzwungen, weil `Bash` bleibt.
Änderungen an einer Agent-Definition wirken erst nach `/reload-plugins` oder Neustart.

**Orchestrate.** Der Orchestrator ist eine Session im Heimat-Repo, die Worker sind
eigenständige Sessions — keine Agents dieses Plugins —, auch in anderen Repos und auf anderen
Rechnern; alle mit Remote Control verbunden und per `SendMessage` im Gespräch. Die Agents `orchestrate-blockarbeiter`
(schreibt) und `orchestrate-tor` (lesend, `isolation: worktree`) laufen als Subagents **im
Worker**: Der Blockarbeiter führt einen Block in frischem Kontext aus, der mit seinem Ende
verfällt; das Tor prüft danach in einem neuen Aufruf. Ein Vorbereitungsblock (`project-foundation`
oder `project-rethink`) läuft als einzige Ausnahme im Worker selbst. Übergaben kommen per
`SendMessage`; die Wahrheit ist die Blockdatei unter `orchestrate/` im Heimat-Repo. Welche Start- und Rückkanäle in welcher Umgebung funktionieren,
steht mit Quelle, Datum und Version in `skills/project-orchestrate/reference/mechanismen.md` (ADR-0014); die Befunde aus dem Betrieb auf Claude Desktop — Wecken per Session-ID, Transkript als Rückweg, Selbst-Leeren, Worker-Gedächtnis in `.claude/worker.md` — kamen mit ADR-0015 dazu.

### Validator (`src/foundation_validate/`)

```
cli.py        Argumente, Exit-Codes
report.py     Rendering des Audit-Reports
validator.py  Regeln (Struktur, Manifest, ADRs, Status, Secrets, Konsistenz)
model.py      Finding, Severity, Domain und die erlaubten Statuswerte
```

Datenfluss ist linear und ohne Seiteneffekte:

```
Projektpfad → validate() → Result(findings, domain_status) → render() → stdout + Exit-Code
```

Jede Prüfung liefert `Finding`-Objekte mit stabiler ID. Der Domänenstatus wird abgeleitet:
ein `BLOCKING`-Finding macht die Domäne `BLOCKED`, ein `WARNING` macht sie `WARNING`,
sonst gilt der in `STATUS.md` erklärte Wert.

**Bewusste Grenze:** Der Validator prüft nur, was maschinell entscheidbar ist. Ob ein
`PROJECT.md` inhaltlich gut ist, kann er nicht beurteilen — er stellt nur sicher, dass die
Frage überhaupt beantwortet wurde. Deshalb endet er auf `FOUNDATION VALID`, nie auf
`FOUNDATION READY` (ADR-0010), meldet Domänen ohne eigene Regel als `NOT CHECKED` und
leitet den Domänenstatus ausschließlich aus eigenen Befunden ab.

Der Validator ist Ebene 1 von dreien (Validierung → Review → Mensch); die Ebenen sind in
`SKILL.md` definiert. Ebene 1 ist Voraussetzung für Ebene 2, nie Ersatz. Der Code kennt
Ebene 2 und 3 nicht.

## Configuration

`.project-foundation.yml` ist ein **Index**, keine Source of Truth. Es fasst maschinenlesbar
zusammen, was in den Dokumenten steht. Widersprüche zwischen Manifest und `STATUS.md` sind
Blocker — die Dokumente gewinnen. Siehe ADR-0004.

## Deployment

Kein Deployment im klassischen Sinn. Das Toolkit wird als Claude-Code-Plugin aus diesem
Repository installiert:

```
/plugin marketplace add Dimen2608/Projekt-Foundation
/plugin install project-foundation@projekt-foundation
```

Der Validator wird im Zielprojekt bei Bedarf per `pip install` aus dem geklonten Repo
eingebunden oder direkt mit `python -m foundation_validate <pfad>` ausgeführt.

## Security

Relevant sind zwei Punkte, beide betreffen fremde Projekte:

1. **Secret-Hygiene.** Eine vorhandene `.env` und ein `.gitignore` ohne `.env`-Eintrag
   sind Blocker (`SEC-001`, `SEC-002`). Das ist ausdrücklich **kein** Secret Scanning:
   Der Validator liest keine Dateiinhalte auf Geheimnisse hin und behauptet nie, ein
   Projekt sei frei von Secrets. Projekte, die diese Zusicherung brauchen, richten ein
   dafür gebautes Werkzeug ein (GitHub Secret Scanning, `gitleaks`).
2. **Nur-Lesen.** Der Validator schreibt nie in das geprüfte Projekt. Ein Prüfwerkzeug,
   das Dateien verändert, wäre in fremden Repos nicht vertretbar.

Ungeklärte sicherheitsrelevante Entscheidungen im Zielprojekt (`Authentication`,
`Authorization`, `Secrets` auf `UNKNOWN`) blockieren `FOUNDATION VALID` — und damit
alles, was darauf aufbaut.

## Quality Gates

| Gate | Wann | Bedingungen |
| --- | --- | --- |
| Foundation Gate | Vor Feature-Arbeit (nicht vor Bugfixes) | `foundation-validate` meldet `FOUNDATION VALID`, Review ohne Blocker |
| Change Gate | Vor jedem Commit | Format, Lint, Typecheck, Tests grün; keine bekannte Regression |
| Architecture Gate | Bei Struktur-/Schnittstellenänderung | ADR erstellt oder aktualisiert, `ARCHITECTURE.md` nachgezogen |
| Security Gate | Bei Änderungen an Secret-/Pfadlogik | Nur-Lesen-Eigenschaft geprüft, keine Secrets im Diff |

## Teststrategie

Risikobasiert. Getestet wird, was über `FOUNDATION VALID` entscheidet.

| Level | Status | Begründung |
| --- | --- | --- |
| Unit | aktiv | Jede Blocking-Regel hat genau einen Test, erzwungen durch `tests/test_regelabdeckung.py`. |
| Integration | aktiv | CLI-Tests prüfen Exit-Code und Reportstruktur — die Schnittstelle, auf die CI sich verlässt. |
| E2E | NOT REQUIRED | Es gibt keine Schicht jenseits des CLI. |
| Contract | NOT REQUIRED | Keine externen Schnittstellenpartner. |
| Performance | NOT REQUIRED | Laufzeit im Millisekundenbereich. |
| Mutation | NOT REQUIRED | Die Frage dahinter — hat jede Regel einen Test? — beantwortet der Abdeckungstest direkt (ADR-0009). |

Nicht getestet werden bewusst: Getter, Dataclass-Konstruktion, YAML-Parsing von PyYAML,
`argparse`-Verhalten. Das wäre Test von Framework-Verhalten ohne Schutzwirkung.

Skills und Agents sind Prompt-Material und haben keine Tests (ADR-0009). Geprüft werden sie mit
`claude plugin validate --strict plugins/project-foundation` (Manifest, Frontmatter) und durch
den Auslöse-Test nach jeder Änderung an einer `description`: ein Satz, der `project-foundation`
ziehen muss, einer, der `project-rethink` ziehen muss (ADR-0013), einer, der
`project-orchestrate` ziehen muss (ADR-0014), einer, der `project-werkstatt` ziehen muss
(ADR-0018). Die Python-Skizzen `templates/merge-gruen.py`, `templates/dev-env.py` und `templates/hooks/*.py` von
`project-werkstatt` laufen durch `ruff`, nicht durch `mypy`: Sie sind Vorlage, kein Code des
Validators (ADR-0020, ADR-0021). Ausnahme beim Testen: `templates/stufe.py` und die Stufen-Teile von
`merge-gruen.py` deckt `tests/test_werkstatt_stufen.py` ab, weil ein Fehler dort im Zielprojekt
unsichtbar bliebe (ADR-0023).
