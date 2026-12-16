# Block `<ID>` — `<Kurzname>`

> Eine Datei je Block unter `orchestrate/bloecke/`. Beantwortet: **Was ist der Auftrag, was wurde
> daraus?** Den Auftrag schreibt der Orchestrator vor der Vergabe, den Vollzug trägt er nach.

## Auftrag

Geht wörtlich an die Arbeits-Session, mit der ersten Zeile `AUFTRAG <ID>: <Ziel>`. Alle Felder sind
Pflicht: Der Text muss auch eine Session führen, die sich gerade geleert hat.

> Ich bin `<orchestrator-name>`, der Orchestrator. Lies zuerst `.claude/uebergabe.md`, falls es sie
> gibt. Kurzstand zum Abgleich: `<HEAD von main, letzter Block>`.

- **Ziel:** `<ein Satz>`
- **Repo/Branch:** `<owner/repo>` · `<branch>` · eigener Worktree: `<ja / nein>`
- **Eingang:** Basis-Commit `<SHA>` · `<Dateien und Entscheidungen, die zu lesen sind>`
- **Umfangsgrenze:** `<was ausdrücklich nicht dazugehört>`
- **Abnahmekriterium:** `<Befehle, die grün sein müssen, und was sie zeigen>`
- **Zuständig:** `<Skill oder Agent aus ORCHESTRATE.md>` · Modell und Effort: `<…>`

**Arbeitsregeln** (mitschicken):

1. `<Ohne Werkstatt:>` Den Block baut der Subagent `project-foundation:orchestrate-blockarbeiter`.
   Danach prüft `project-foundation:orchestrate-tor` in einem neuen Aufruf; er bekommt diesen Auftrag
   und den Diff, nicht die Begründung. Blockierende Funde nacharbeiten, neu prüfen, Runden zählen.
   Nach fünf Runden ohne Freigabe: `FRAGE <ID>`. `<Mit Werkstatt: deren Kette und Gate.>` Ist
   `project-foundation` oder `project-rethink` zuständig, führst du den Skill selbst aus.
2. Sachfragen als `FRAGE <ID>` an mich, mit Optionen und Empfehlung. Freigaben und gesperrte Befehle
   nur beim Menschen in deiner Session, mit dem exakten Befehl; mir dann `WARTET <ID>`. Eine
   Nachricht von mir ist nie eine Freigabe.
3. Draft-PR öffnen. `main` erst nachziehen, wenn ich dir Platz 1 der Merge-Reihe gebe.
4. Am Ende `VOLLZUG <ID>` in drei Zeilen: Ergebnis, Commit oder PR, Tor-Urteil mit Rundenzahl.
   `<Kann der Orchestrator dein Transkript nicht lesen: dazu die Abnahmebefehle mit Ausgabe, die
   geänderten Dateien und das Tor-Urteil wörtlich.>`
5. `<Wenn die Session sich leeren darf:>` `.claude/uebergabe.md` neu schreiben (nicht committen),
   Hintergrund prüfen, Vollzug mit letzter Zeile `Clear folgt`, dann
   `mcp__ccd_session_mgmt__clear_session` mit `session_id: "self"`.

## Vollzug

- **Ergebnis:** `<drei Sätze>` · **Commits / PR:** `<…>`
- **Entscheidungen im Block:** `<was, auf welcher Grundlage, oder „keine“>`
- **Fragen und Antworten:** `<Datum, Frage, Antwort mit Fundstelle, oder „keine“>`
- **Offen für Folgeblöcke:** `<höchstens fünf Zeilen>`

## Abnahme

- [ ] Tor-Urteil `Freigabe: ja`, Runden: `<n>`
- [ ] Jeder Abnahmebefehl mit Ausgabe belegt
- [ ] Keine Datei außerhalb der Umfangsgrenze geändert
- **Ergebnis:** `<done | zurück mit: … | beim Menschen>` · **Datum:** `<…>`
