# Stufen S, M, L (optional)

> Wie viel Prüfung ein PR vor dem Merge braucht, gerechnet aus dem Diff. Entschieden in ADR-0023.
> Werkzeug: [stufe.py](../templates/stufe.py), eingebaut in
> [ci-werkstatt.yml](../templates/ci-werkstatt.yml) und [merge-gruen.py](../templates/merge-gruen.py).

## Für wen

Stufen sparen nur, wo die volle CI der Engpass ist. **Ein Projekt mit kurzer CI braucht sie nicht**;
dort kosten sie eine Regel mehr, die stimmen muss. Faustregel dieses Skills, kein Messwert: erst ab
etwa 15 Minuten PR-Lauf, oder wenn PRs auf Runner warten, und nur, wenn das Projekt zwei klar
getrennte Seiten hat (Server und Web). Vorgabe der Vorlagen ist „aus“ (`STAGE_SCRIPT = ""`).

Erste Messung an einem Projekt mit 38 Minuten PR-Lauf (Median aus 23 Läufen): je ein reiner Web-PR
in S und in M brauchte rund 17 Minuten. Zwei Läufe sind kein Trend, und L blieb unverändert.

## Die drei Stufen

| Stufe | Wann (alles aus dem Diff) | CI im PR | Gate |
| --- | --- | --- | --- |
| **S** | Kleine Nacharbeit: höchstens 8 Dateien und 300 Zeilen, höchstens eine Seite, kein kritischer Pfad, keine neue oder entfernte Produktdatei, keine Binärdatei | nach Seite; nur neutrale Pfade: ohne Vertrags- und Oberflächentests | verkürzt: ohne Redundanz, tote Pfade, Abstraktionshöhe; „Test belegt die Änderung“ bleibt |
| **M** | Eine Seite, höchstens 2.500 Zeilen, kein kritischer Pfad | nach Seite | voll |
| **L** | Beide Seiten, Migration oder anderer kritischer Pfad, zu groß, leer, **oder ein Pfad ohne eindeutige Zuordnung** | alles | voll |

Die Zahlen sind Startwerte und stehen oben in `stufe.py`. Sperrpfade brauchen keine Stufe: Sie sind
nach G-4 in jeder rot. Die Umsetzer-Kette bleibt in allen Stufen gleich; gekürzt wird nur, was sich
nachholen lässt.

## Regeln

1. **Die Stufe rechnet das Skript, niemand setzt sie.** Kein Label, kein Branch-Name, kein Feld im
   PR-Text. Es läuft in der Fassung von `main`, auch in der CI.
2. **Das Merge-Skript rechnet neu.** Ist die Stufe höher als im CI-Lauf oder ist eine Seite
   dazugekommen, ist der PR rot (G-1). Ein Pflicht-Check darf nur `skipped` sein, wenn er nach dieser
   Rechnung entfällt; ein fehlender Check bleibt rot.
3. **Im Zweifel die volle Prüfung.** Unbekannter Pfad, ein einziger unersetzter Platzhalter,
   leerer Diff: L.
   Eine Umbenennung zählt am alten und am neuen Pfad. Ein Job oder Test ohne Einordnung läuft immer:
   Die Tabellen nennen nur, was entfallen darf.
4. **Was entfällt, wird nachgeholt.** Entfallene **Jobs** fährt der Push-Lauf auf `main`, entfallene
   **Tests** der Nachtlauf, der alle Prüfjobs fährt. Der Push-Lauf lässt nur weg, was am selben Baum
   schon grün lief; fehlt der Vermerk des Merge-Skripts, trägt `main` einen anderen Baum oder mehrere
   Merges, fährt er alles. So fehlt kein
   Pflicht-Check in allen Läufen.
5. **Ohne Volllauf kein Merge.** Ist der letzte Volllauf rot oder älter als zwei Tage, mergt das
   Skript nur `nacharbeit` (G-6). Dasselbe gilt, solange der Push-Lauf zum Kopf von `main` noch läuft:
   Was er nachholt, ist bis dahin ungeprüft. Push-Lauf und Volllauf müssen je für sich grün sein:
   Keiner deckt den anderen zu, denn `merge-vermerk` läuft nur beim Push. Nach der
   Behebung den Volllauf von Hand starten (`workflow_dispatch`), nicht auf die Nacht warten.
6. **Feste Querkanten.** Vertragstests laufen bei jeder Server-Änderung, Oberflächentests bei jeder
   Web-Änderung, auch in S. Sie fangen, was die Trennung nach Seiten übersieht.
7. **Die Regel schützt sich selbst.** `stufe.py` und der Workflow stehen in den kritischen Pfaden
   und in der Werkstatt-Pfadliste: Wer sie ändert, bekommt L und einen Werkstatt-PR (G-7).

## Vor der Einführung messen

1. `python stufe.py --messen 50` stuft die letzten 50 Merges ein, mit Grund je Merge.
2. Für die **geplanten** Blöcke dasselbe von Hand: Seite, Migration, kritischer Pfad aus dem
   Zuschnitt. Die Vergangenheit täuscht, wenn als Nächstes etwas anderes gebaut wird.
3. Steht fast überall L, bringt die Einführung nichts. Dann zuerst die Gründe ansehen: Macht eine
   Pfadklasse ohne Not L, oder sind die Blöcke über beide Seiten geschnitten? **Server und Web
   getrennt zu schneiden bringt mehr als jeder Grenzwert.**

## Danach verfolgen

Je Stufe, mit Zahl der Läufe daneben (`gh run view <id> --json createdAt,jobs`):

| Kennzahl | Rechnung |
| --- | --- |
| Laufzeit | letztes `completedAt` minus `createdAt` des Laufs |
| Runner-Minuten | Summe aus `completedAt` minus `startedAt` über alle Jobs |
| Wartezeit | erstes `startedAt` minus `createdAt` |

Dazu die wichtigste Zahl: **Fehler, die erst Push- oder Nachtlauf fand.** Jeder ist ein Fund gegen die
Einordnung und geht als Korrektur in die Tabelle. Der Push-Lauf zählt mit: Was vom PR dorthin
wandert, ist verschoben, nicht gespart.

## Grenzen, offen benannt

- Zwischen Merge und Nachtlauf kann `main` einen Fehler tragen, den die volle Suite im PR gefunden
  hätte. Das ist der Preis der Stufen.
- S erkennt „klein“, nicht „harmlos“. Eine falsche Zeile außerhalb der kritischen Pfade bekommt das
  kurze Gate.
- Die Meldung des CI-Laufs kommt aus dem Workflow des PR. Fälschen kann sie nur, wer den Workflow
  ändert, und der ist L und Werkstatt-PR.
- Erprobt sind Skript und CI-Schritt lokal, mit Tests und Mutationsprobe. Das Lesen der Meldung über
  die GitHub-API ist **offen**, bis der erste Probe-PR läuft.

## Feuert-Nachweis beim Aufsetzen

Probe-PR nur Web → S oder M, `vertragstests` ist `skipped`, Merge-Skript grün; Push-Lauf fährt
`vertragstests`. Probe-PR mit unbekanntem Pfad → L. Datei aus einem kritischen Pfad umbenannt → L.
Grenzwert auf `main` gesenkt, PR ohne neuen CI-Lauf → rot (G-3 oder G-1). Pflicht-Check von Hand per
`if: false` abgeschaltet → rot. Volllauf auf `main` rot → Merge verweigert.

## Filtersatz

Es prallen ab: eine von Hand gesetzte Stufe, „zur Sicherheit“ alles in jedem PR bei eingeschalteten
Stufen, eine Kürzung des Nachtlaufs. **Neu aufzumachen**, wenn ein Fehler durch S oder M auf `main`
kommt, den die volle Suite gefunden hätte, oder wenn ein Pflicht-Check in keinem Lauf echt lief.
