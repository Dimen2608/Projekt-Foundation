# Orchestrierung — Konfiguration

> Ergebnis von `SETUP`. Beantwortet: **Welche Repos und Sessions, wer mergt, wer ist wofür
> zuständig?** Ändert sich davon etwas, `SETUP` wiederholen.

- **Heimat-Repo / `state_branch`:** `<owner/repo>` · `<orchestrate>`
- **Orchestrator:** `<Session-Name>` · Claude Code `<Version>` · festgestellt am `<Datum>`
- **Merge:** `<human | orchestrator | Merge-Skript der Werkstatt — warum>`
- **Bauspuren je Repo:** `<1 oder 2>`

## Repos und Arbeits-Sessions

Die Session-ID wird vor jedem Auftrag am Ordner neu aufgelöst. Sie steht hier zum Abgleich.

| Session | Repo, Ordner | Rechner | Session-ID | Foundation | Werkstatt | Transkript lesbar | Leert sich selbst |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<name>` | `<owner/repo>`, `<Pfad>` | `<…>` | `<…>` | `<VALID / NOT VALID>` | `<ja / nein>` | `<ja / nein>` | `<ja / nein>` |

„Leert sich selbst“ ist nur `ja`, wenn der Orchestrator sie danach per Session-ID wecken kann.

## Zuständigkeiten

| Aufgabenart | Zuständig | Herkunft | Warum dieser |
| --- | --- | --- | --- |
| `<Art>` | `<Skill/Agent>` | `<vorhanden / installiert am … / general-purpose>` | `<ein Satz>` |

**Vorgeschlagen, nicht installiert:** `<Name — warum abgelehnt oder vertagt>`
