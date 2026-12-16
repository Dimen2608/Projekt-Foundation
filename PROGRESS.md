# Progress — Projekt-Foundation

> Was je Version geschah, ein Absatz. **Niemals Source of Truth** für Architektur oder aktuellen
> Zustand, dafür sind `docs/ARCHITECTURE.md` und `STATUS.md` zuständig. Begründungen stehen in den ADRs,
> der ausführliche Verlauf bis 0.11.0 in der Git-Historie dieser Datei.
>
> Neueste Einträge oben.

## 2026-12-16 — 0.13.0: Wartezeit ohne Lockerung

Sechs Reibungen aus dem Betrieb (ADR-0025): Auslöser für zu lange PR-Prüfungen, Migrationsnummer erst beim
Nachziehen, Gate-„ja“ überdauert reine Soll-Bild-Commits (Vorgabe aus), Vorlauf für wartende Sessions,
Einspielfenster für Sperrpfade, Neustart nur nach Abbruch. Verschärft: Ein roter Pflicht-Check bleibt auf
derselben SHA rot, auch nach einem grünen Neustart. **Offen:** Probe an einem echten PR.

## 2026-12-16 — 0.12.0: auf den Betrieb gekürzt

`project-orchestrate` und das PA-Kit beschreiben nur noch, was im Betrieb trägt (ADR-0024): feste
Arbeits-Sessions, vier statt neun Nachrichten, Übergabe-Datei, höchstens zwei Bauspuren je Repo,
Merge-Reihe. `WORKER-START.md` entfällt. Behoben in `merge-gruen.py`: Mit Stufen galt `main` als grün,
während der Push-Lauf mit den nachgeholten Checks noch lief. Diese Datei und die README sind gekürzt. Namen fremder Projekte
und deren interne Entscheidungsnummern sind aus allen Dateien entfernt, auch aus ADR-0012, 0017, 0018,
0020 und 0021; Inhalt, Entscheidung, Datum und Status dieser ADRs sind unverändert. **Offen:** Steuerung
über Rechnergrenzen, `start_session` als Weg zur Arbeits-Session.

## 2026-12-16 — 0.11.0: abgestufte Prüfung S/M/L

`project-werkstatt` rechnet auf Wunsch aus dem Diff, was ein PR vor dem Merge prüft; was entfällt, läuft
auf `main` oder im Nachtlauf nach (ADR-0023). Behoben: auseinandergelaufene Versionen (ein Test hält sie
jetzt gleich), Sperrpfade mit Umlaut im Namen, Kodierung und Paginierung von `gh` in `merge-gruen.py`.
Actions auf v7. Aussagen über Claude Code an der Doku nachgeprüft. **Offen:** erster Probe-PR mit Stufen
an GitHub.

## 2026-10-04 — 0.10.1 bis 0.10.3: PA-Kit

Kopiervorlage `kits/pa/` für eine Meta-Session über allen Projekten (ADR-0022), danach die Berichtigung,
dass `clear_session` fremde Sessions nur leert, wenn die eigene sie gestartet hat, und der Ausgabestil
„Knapp“.

## 2026-10-03 — 0.10.0: Definition of Done, Regeldateien, Vorlagen

`project-werkstatt` mit Git-Ablauf, Definition of Done, gesperrten Ladewegen, Hook-Skripten,
ausformulierten Agent- und Skill-Vorlagen und Evals (ADR-0021). Hook-Skripte ohne Modell geprobt: 24
Proben, 0 Abweichungen. **Offen:** Hooks mit echtem Payload, Proben der Leitplanken und der Isolation,
Lizenzfrage der ASVS-CSV.

## 2026-10-02 — 0.9.0: Leitplanken, ASVS-Baseline, Isolation

Deny-Regeln außerhalb des Repos, Sicherheitskatalog mit Level-Wahl, isolierte Dev-Umgebungen je Worktree
(ADR-0020).

## 2026-10-01 — 0.8.0: vierter Skill `project-werkstatt`

Das Muster aus einem Neubau als eigener Skill: vier Rollen als Vorlagen, Grün-Definition mit
Merge-Skript, blockierendes Gate, Sperrpfade (ADR-0018, ADR-0019).

## 2026-09-26 — 0.7.0: fremde ADR-Formate

`NNNN-titel.md` und deutsche Gliederung gelten gleichwertig (ADR-0017). Anlass war ein Bestandsprojekt
mit 21 deutschen ADRs: 21 Warnungen wurden 0, dafür kam ein echter Fund zutage.

## 2026-09-26 — 0.6.0: Werkzeug-Abdeckung im Review

Das Review ordnet Aufgabenarten vorhandene Skills und Agents zu und schlägt fehlende einzeln vor
(ADR-0016). Für dieses Repo kam so `plugin-dev` dazu.

## 2026-09-26 — 0.5.0 bis 0.5.3: dritter Skill `project-orchestrate`

Eine Hauptsession steuert andere in Blöcken mit Tor (ADR-0014), ergänzt um Befunde aus dem Betrieb auf
Claude Desktop (ADR-0015). Das Worker-Protokoll daraus ist seit 0.12.0 abgelöst.

## 2026-09-11 — 0.4.0: zweiter Skill `project-rethink`

Der Weg vor der Foundation, für Projekte, deren Dokumente und Code auseinandergelaufen sind, mit drei
Agents (ADR-0013). Auf diesem gesunden Repo erklärte sich der Skill für unzuständig, wie gewollt.

## 2026-09-03 — 0.3.0: Ort der Entscheidungen deklarierbar

Ein fremdes Bestandsprojekt führt 45 ADRs in einer Sammeldatei; der Ort darf jetzt genannt werden
(ADR-0012, OD-2). Derselbe Fremdtest verglich drei Modelle im Review: Zwei verschiedene Reviewer fanden
zusammen 10 belegte Blocker, der beste einzelne 7. Daraus die Regel *Nicht gefunden ist nicht fehlt*.
Dazu `STAT-003`, `DEF-050` und `DEF-051` zurückgezogen.

## 2026-09-02 — 0.2.0: Ehrlichkeit statt Reichweite

Der Validator sagt `FOUNDATION VALID`, nie `READY`, und `NOT CHECKED` für Domänen ohne Regel (ADR-0010).
ADRs und `STATUS.md` sind bedingt statt Pflicht, das Manifest schrumpft auf zwei Pflichtfelder (ADR-0011).
Der zweite Fremdtest fand eine falsche Aussage in `ADR-010`, behoben.

## 2026-09-01 — 0.1.0: Foundation aufgesetzt

Skill, Validator, Vorlagen, Beispielprojekt (ADR-0001 bis ADR-0006). Der erste Einsatz gegen ein
Fremdprojekt zeigte den Absturz auf der Windows-Konsole (ADR-0007), zwei reine Benennungsdifferenzen als
Blocker (ADR-0008) und acht gleiche Warnungen für eine Ursache.
