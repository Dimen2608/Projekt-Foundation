# ADR-0023: Abgestufte Prüfung S/M/L in `project-werkstatt`, optional

## Status

Accepted — 2026-12-16

## Context

`project-werkstatt` prüft jeden PR gleich: alle Pflicht-Checks, volles Gate. In der Praxis wurde
damit die CI zum Engpass: Eine Änderung an einer Textstelle der Oberfläche wartet auf dieselben
Server-Tests wie eine Migration. Eine abgestufte Prüfung ist dort seit Dezember 2026 im Einsatz. Die
erste Messung zeigt etwa eine Halbierung der Laufzeit für reine Web-PRs, beruht aber auf je einem Lauf
je Stufe und ist kein Trend.

Das Risiko liegt nicht in der Laufzeit, sondern darin, dass eine entfallene Prüfung nirgends auffällt:
Nichts wird rot. Zu entscheiden ist, wer die Stufe bestimmt, was entfallen darf, und wo es nachgeholt
wird.

## Decision

1. **Drei Stufen, allein aus dem Diff gerechnet** von `templates/stufe.py`, in der Fassung von `main`.
   Kein Label und kein Branch-Name. S verlangt deshalb statt eines Zeichens für „Nacharbeit“, dass
   keine Produktdatei neu ist oder entfernt wird.
2. **Im Zweifel L.** Die Tabellen nennen, was entfallen darf, nicht, was läuft. Ein unbekannter Pfad,
   Job oder Test führt zur vollen Prüfung.
3. **Das Merge-Skript rechnet neu** und lehnt eine gestiegene Stufe ab. G-1 bekommt genau eine
   Ausnahme: `skipped` ist zulässig für Checks, die nach der neuen Rechnung entfallen.
4. **Nachholen ist Teil der Regel.** Jobs im Push-Lauf auf `main`, Tests im Nachtlauf. G-6 verlangt bei
   eingeschalteten Stufen zusätzlich einen grünen Volllauf, höchstens zwei Tage alt. Keiner der beiden
   Läufe deckt den anderen zu. Ohne Vermerk des Merge-Skripts fährt der Push-Lauf alles.
5. **Gekürzt wird das Gate nur in S**, nie die Umsetzer-Kette. „Test belegt die Änderung“ steht jetzt
   ausdrücklich in Prüfpunkt 5 des Gates und gilt in jeder Stufe.
6. **Optional, Vorgabe aus.** `STAGE_SCRIPT` ist leer, und der CI-Job fährt alles, solange das Skript
   nicht auf `main` liegt. Kleine Projekte mit kurzer CI brauchen keine Stufen.
7. **Diese Vorlage hat Tests**, abweichend von ADR-0020 und ADR-0021, nach denen die Python-Skizzen
   nur durch `ruff` laufen. Grund: Ein Fehler in `stufe.py` ist im Zielprojekt unsichtbar.
   `tests/test_werkstatt_stufen.py` deckt `stufe.py` und die neuen Teile von `merge-gruen.py` ab,
   17 Mutanten wurden alle gefangen. Die übrigen Skizzen bleiben ohne `pytest`.
8. **Umfang nach ADR-0011:** zwei neue Dateien. `stufe.py` beantwortet „Welche Prüfung darf bei diesem
   Diff entfallen?“, `reference/stufen.md` „Lohnt es sich hier, und was sind die Grenzen?“.
9. **Merge-Reihe (GA-4)** als kleine Ergänzung in `git-und-dod.md`: parallel bauen, einzeln nachziehen
   und mergen. Sie folgt aus G-3 und gilt auch ohne Stufen.
10. **Keine Validator-Änderung**, keine Finding-ID, `schema_version` bleibt `1`. Beschreibung und
    `when_to_use` des Skills bleiben unverändert, ein neuer Auslöse-Test ist nicht nötig.
11. **Version 0.11.0**, jetzt an allen vier Stellen gleich und durch einen Test gesichert.

Verworfene Alternativen:

- **Pfadfilter von GitHub (`paths:`).** Ein nicht gestarteter Workflow hinterlässt keinen Check; das
  ist von „vergessen“ nicht zu unterscheiden und nach G-1 rot.
- **Voller Push-Lauf nach jedem S- und M-Merge.** Einfacher, verschiebt die Last aber nur vom PR auf
  `main`, wo der nächste Merge darauf wartet.
- **Stufe per Label oder durch das Gate.** Beides ist Selbstauskunft dessen, der schneller mergen
  will.

## Consequences

**Positiv**

- Einseitige PRs warten nicht mehr auf die Prüfungen der anderen Seite.
- Welche Prüfung warum entfiel, steht mit Grund im Lauf.

**Negativ**

- Zwischen Merge und Nachtlauf kann `main` einen Fehler tragen, den die volle Suite im PR gefunden
  hätte.
- Das Projekt pflegt Pfadklassen. Veraltet eine, wird der PR zu L, also langsamer, nicht unsicherer.
  Eine **falsche** Zuordnung dagegen kürzt zu viel; das zeigt erst der Nachtlauf.
- Fällt der Nachtlauf aus, steht nach zwei Tagen der Merge. Das ist gewollt.

**Grenze**

Das Zusammenspiel mit der echten GitHub-API ist nicht erprobt (`reference/stufen.md`). Neu zu
bewerten, wenn der erste Probe-PR die Meldung nicht lesbar macht, wenn ein Fehler durch S oder M auf
`main` kommt, oder wenn eine Messung über mindestens 20 Läufe je Stufe keinen Gewinn zeigt.
