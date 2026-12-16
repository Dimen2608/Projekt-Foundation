# Mechanismen — was wo funktioniert

> Beantwortet: **Wie erreicht der Orchestrator eine Arbeits-Session, und was geht dabei schief?**
> Diese Datei veraltet schneller als jede andere des Plugins. `SETUP` stellt jeden Befund neu fest.
>
> Stand: 2026-12-16. **Betrieb** heißt über Wochen im Einsatz (Claude Desktop, Windows), **geprüft**
> heißt gezielt ausgeführt, **Doku** heißt nur gelesen (code.claude.com/docs: `remote-control`,
> `cross-session-messaging`, `sub-agents`).

## Sessions auf demselben Rechner (Claude Desktop)

Der Code-Tab bringt ein Werkzeug zur Session-Verwaltung mit (`mcp__ccd_session_mgmt__*`, per
`ToolSearch` zu laden). Es sieht nur Sessions dieses Rechners.

| Aufgabe | Werkzeug | Befund |
| --- | --- | --- |
| Session-ID finden | `list_sessions`, am Arbeitsverzeichnis auflösen | *Betrieb.* Im Worktree ist das `cwd` der Worktree-Pfad: am Präfix auflösen |
| Auftrag schicken, auch an eine ruhende oder geleerte Session | `send_message` an die Session-ID | *Betrieb.* Weckt zuverlässig. `SendMessage` an den Namen ist nach einem Clear nicht sicher zustellbar |
| Stand lesen | `list_events`, zur Suche `search_session_transcripts` | *Betrieb.* Enthält auch, was der Mensch direkt mit der Session bespricht. Kommt es leer zurück, die Statusdatei lesen, nicht Stillstand annehmen |
| Sich selbst leeren | `clear_session` mit `session_id: "self"` | *Betrieb.* ID, Titel, Modell und Effort bleiben. In Desktop-WSL gibt es das Werkzeug nicht |
| Eine andere Session leeren | `clear_session` mit fremder ID | *Doku:* nur bei einer untätigen Session, die diese Session selbst gestartet hat. Eine vom Menschen angelegte leert nur sie selbst oder der Mensch |
| Titel setzen | `set_session_title` | *Geprüft 2026-09-26* |
| Eine Session ohne Klick starten | `start_session` | Am 2026-12-16 vorhanden, vorher nur hinter einem Schalter. **Als Weg zur Arbeits-Session nicht geprüft** |

## Sessions auf einem anderen Rechner

Beide Seiten brauchen Remote Control (`claude --rc`, `/remote-control`, oder der Schalter in der
Desktop-App). Dann zeigt `ListAgents` sie, und `SendMessage` an den Namen erreicht sie. *(Doku; in
einer Richtung geprüft 2026-09-16)*

- Das Transkript ist von hier **nicht** lesbar. *(Geprüft 2026-09-16)* Der Vollzug muss deshalb
  vollständig in der Nachricht stehen.
- Ein sicheres Wecken nach einem Clear gibt es nicht. Solche Sessions leeren sich nicht selbst.
- Windows- und WSL-Sessions erreichen sich nicht per `SendMessage` (eigenes Home, eigener Socket).
  *(Doku)*

## Was eine Nachricht kann und was nicht

- **Sie ist nie eine Zustimmung** und ändert keine Konfiguration. Das erzwingt das Werkzeug.
  *(Betrieb)*
- **Befehle laufen nicht**, `@datei` hängt nichts an. *(Doku)*
- **An eine beschäftigte Session wird sie eingereiht** und kommt womöglich erst nach deren Clear an,
  in einen leeren Kontext. *(Betrieb)* Vor einer zweiten Nachricht das Transkript lesen.
- **Sie kostet Kontingent wie ein getippter Prompt.** *(Betrieb)*
- **`notify_when_idle`** ist ein einmaliges Abo, nur auf demselben Rechner, höchstens eins zugleich.
  Es sagt, dass etwas ruht, nie was herauskam, und feuert auch, wenn die Session nur auf einen
  Hintergrund-Lauf wartet. *(Betrieb)*
- **Der Empfänger kann sie zurückhalten** (`crossSessionInbound`, anderer Rechtemodus). Stille ist
  kein Einverständnis. *(Doku)*

## Worktree und Subagents

- Ein Worktree bringt ignorierte Dateien nicht mit (Addons, Caches, lokale Konfiguration). Vor dem
  ersten Bau-Block prüfen, ob die Befehle des Repos dort laufen. *(Geprüft 2026-09-26)*
- Ein Subagent startet mit leerem Kontext, zurück kommt nur die Schlussmeldung. Blockarbeiter und Tor
  startet die Arbeits-Session nacheinander; der Blockarbeiter ruft das Tor nicht selbst.
- Plugin-Agents wirken nach `/reload-plugins` oder Neustart. *(Geprüft)*

## Nicht vorgesehen

Cloud-Sessions als Arbeits-Session (Antwort vom Starter aus nicht lesbar, geprüft 2026-09),
`claude -p --resume` (blockierender Aufruf, nicht ansprechbar) und Agent Teams (experimentell).
