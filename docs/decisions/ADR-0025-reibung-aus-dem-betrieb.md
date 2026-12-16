# ADR-0025: Wartezeit aus der Merge-Reihe und dem Gate nehmen, ohne eine Prüfung zu lockern

## Status

Accepted — 2026-12-16

## Context

Merge-Reihe (GA-4), SHA-Bindung des Gates (G-8) und gesperrte Regelpfade tragen den Schutz, wenn eine
KI-Session selbst mergt. Im Betrieb kosteten sie an sechs Stellen Zeit, ohne etwas zu fangen: doppelte
Migrationsnummern paralleler Blöcke, ein neues Gate-Urteil nach reinen Soll-Bildern, Leerlauf beim
Warten auf Platz 1, einzelne Änderungen an Sperrpfaden, ganze CI-Läufe nach einem Abbruch, und wer nur zu
lange PR-Prüfungen hatte, fand den Skill nicht.

## Decision

1. **Auslöser** für zu lange PR-Prüfungen in `project-werkstatt`; er führt direkt zu den Stufen.
2. **GA-5:** Nummer und Vorgänger einer Migration setzt erst der vorderste PR der Merge-Reihe. D-6 prüft
   das Ergebnis, ein neuer Check entsteht nicht.
3. **Gate-Urteil überdauert reine Soll-Bild-Commits**, Vorgabe aus (`REFERENCE_IMAGES`). Das Merge-Skript
   prüft je Commit am Diff. G-4 bleibt ohne Ausnahme.
4. **Vorlauf:** Eine wartende Session bereitet den nächsten unabhängigen Block vor, ohne PR.
5. **Einspielfenster:** Änderungen an Sperrpfaden gebündelt an einem festen Termin, außer ein Wächter
   lässt fälschlich durch oder der Bau steht.
6. **Neustart nur nach Abbruch**, nur der betroffene Job. `g1_reruns` liest frühere Versuche nach: Ein
   roter Pflicht-Check bleibt auf derselben SHA rot. Das ist eine **Verschärfung**; bisher ließ sich ein
   roter Test bis „grün“ neu starten.

Keine Validator-Änderung, keine Finding-ID, `schema_version` bleibt `1`. Version 0.13.0.

Verworfen:

- **Soll-Bilder aus den Sperrpfaden nehmen oder G-4 für sie öffnen.** Dann nähme die Bau-Session ihr
  eigenes Soll ab, und der Bildvergleich prüfte nichts mehr.
- **Nur den Gesamtdiff seit dem Urteil ansehen.** Ein Code-Commit, den ein späterer zurücknimmt, bliebe
  unsichtbar. Geprüft wird deshalb jeder Commit.
- **Fehlalarme vom Neustart-Verbot ausnehmen.** Ob ein Rot wacklig ist, müsste die Session beurteilen, die
  grün werden will.

## Consequences

- Ein wackliger Pflicht-Check hält den PR an, bis er behoben oder der PR einen neuen Commit hat. Das ist
  gewollt und kann zu Beginn bremsen.
- Wer `merge-gruen.py` schon einsetzt, bekommt 3 und 6 erst mit der neuen Fassung der Vorlage.
- Nicht an einem echten PR geprobt: der verlorene Runner (`failure` ohne gescheiterten Schritt) und das
  Nachlesen früherer Versuche eines Laufs mit Neustart.
- **Neu prüfen, wenn** das Neustart-Verbot mehr als einen PR je Woche anhält, ohne dass ein Fehler dahinter
  stand, oder wenn ein Bild-Commit eine Regression auf `main` gebracht hat.
