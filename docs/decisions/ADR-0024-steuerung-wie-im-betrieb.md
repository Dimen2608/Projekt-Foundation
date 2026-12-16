# ADR-0024: `project-orchestrate` und PA-Kit auf das gekürzt, was im Betrieb trägt

## Status

Accepted — 2026-12-16. Löst aus ADR-0014 das Worker-Protokoll und die Startverfahren ab, aus ADR-0015
das Worker-Gedächtnis `.claude/worker.md` und das Verfahren `chip`, aus ADR-0022 Umfang und Aufbau des
Kits. Rollen, Blockprinzip, Tor und der Ort des Kits gelten weiter.

## Context

`project-orchestrate` beschreibt seit September neun Nachrichtentypen, drei Startverfahren, einen
Startprompt von hundert Zeilen und eine Gedächtnisdatei je Worker. Der Betrieb, aus dem die Lehren in
ADR-0015 stammen, steuert seit Monaten mehrere Sessions, braucht davon aber fast nichts: Die
Arbeits-Sessions sind fest, jeder Auftrag steht für sich allein, der Orchestrator liest das Transkript,
und das Gedächtnis ist die Übergabe-Datei. Ein Beleg, dass das volle Protokoll je gelaufen ist, fehlt.
Dafür fehlt im Skill, was im Betrieb den Durchsatz bestimmt: der Schnitt nach Dateien, eine Obergrenze
für parallele Bauspuren und die Merge-Reihe.

Das PA-Kit bildet den Stand von Anfang Oktober ab. Seitdem haben sich im selben Betrieb mehrere Regeln
geändert: Der PA leert sich nicht mehr von selbst, der Backlog liegt je Projekt, seine eigenen Regeln
stehen in einer eigenen Datei.

## Decision

1. **Feste Arbeits-Sessions** statt an- und abgebundener Worker. Der Mensch legt sie an. `chip` und
   `local_bg` entfallen; `start_session` bleibt als ungeprüfter Befund in `mechanismen.md`.
2. **Vier Nachrichten** statt neun: `AUFTRAG`, `VOLLZUG`, `FRAGE`, `WARTET`. Nacharbeit und Antworten
   sind neue Aufträge; die Rundenzahl steht darin, damit die Obergrenze aus ADR-0014 weiter gilt. `WORKER-START.md` entfällt, die Arbeitsregeln stehen im Auftrag (`BLOCK.md`).
3. **Gedächtnis ist `.claude/uebergabe.md`**, nach jedem Block neu geschrieben, dann Clear.
4. **Höchstens zwei Bauspuren je Repo**, Schnitt nach Dateien, **Merge-Reihe**: parallel bauen, einzeln
   nachziehen und mergen. Die Zahl zwei ist Erfahrung eines Betriebs, kein Messwert.
5. **Mit Werkstatt prüft die Werkstatt.** Blockarbeiter und Tor entfallen in einem solchen Repo.
6. **PA-Kit:** eigene `PA/CLAUDE.md` für Regeln, die nur der PA braucht; die Meta-`CLAUDE.md` lädt in
   jede Projekt-Session und bleibt deshalb kurz. Neu sind `todo/` je Projekt, `ziel.md` mit
   Merge-Reihe, Stand-Block und Wächter. Der PA leert sich nur auf Wort des Menschen.
7. **`PROGRESS.md` nennt je Version einen Absatz.** Ausführliches steht in ADRs und Git.
8. **Keine Validator-Änderung**, keine Finding-ID, `schema_version` bleibt `1`. Version 0.12.0.

Verworfen:

- **`project-orchestrate` streichen und auf das PA-Kit verweisen.** Das Kit führt alle Projekte eines
  Menschen, der Skill ein Vorhaben. Wer nur eines hat, braucht kein Board.
- **Das volle Protokoll als Option behalten.** Ungenutzter Text altert und kostet bei jedem Laden.

## Consequences

- Skill, Agents und Befehle behalten ihre Namen. **Bruch:** Ein laufender Lauf nach altem
  Nachrichtenformat wird mit der alten Version zu Ende geführt oder neu aufgesetzt.
- Ohne lesbares Transkript (anderer Rechner) trägt der Vollzug die Belege als Text. Dieser Weg ist
  nicht erprobt.
- Wer das Kit schon kopiert hat, behält seine Fassung. Übernehmen lohnt sich je Abschnitt.
- **Neu prüfen, wenn** `start_session` als Weg zur Arbeits-Session erprobt ist oder ein Betrieb mit mehr
  als zwei Bauspuren je Repo messbar schneller ist.
