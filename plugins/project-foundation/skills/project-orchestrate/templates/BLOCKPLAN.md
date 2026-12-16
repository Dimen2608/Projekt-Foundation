# Blockplan

> Der **eine Ort** für den Stand aller Blöcke. Beantwortet: **Welche Blöcke gibt es, in welchem
> Zustand, wer arbeitet woran, wer mergt als Nächstes?** Nur der Orchestrator schreibt hier; nach
> jeder Änderung wird committet. Termine gibt es hier nicht.

## Jetzt

| | |
| --- | --- |
| **Vorhaben** | `<ein Satz, mit Verweis auf die Quelle im Zielprojekt>` |
| **Läuft** | `<Block-ID mit Session>` |
| **Wartet auf** | `<wen, worauf, seit wann>` |
| **Als Nächstes** | `<Block-IDs, deren Abhängigkeiten erfüllt sind>` |

## Merge-Reihe

Nur Platz 1 holt `main`, fährt die CI und wird gemergt. Der nächste folgt, wenn `main` grün ist; ist es rot,
bekommt die Reparatur Platz 1.

1. `<Block, PR, Kopf-SHA, Tor-Urteil>`

## Blöcke

| ID | Ziel (ein Satz) | Repo/Branch | Hängt ab von | Zuständig | Session | Status | PR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B01` | `<…>` | `<…>` | `—` | `<Skill/Agent>` | `<name>` | `open` | `—` |

**Status:** `open` (alle Pflichtfelder da, Abhängigkeiten `done`) · `assigned` · `vorlauf` (in Arbeit, noch
ohne PR, weil der vorige Block der Session in der Reihe steht) · `blocked` (Frage oder
Freigabe offen) · `merge` (abgenommen, in der Reihe) · `done`.

## Abschluss

`<Wenn alle Blöcke done sind: was ist erreicht, welche PRs, was bleibt bewusst offen.>`
