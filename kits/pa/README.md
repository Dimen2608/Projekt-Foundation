# PA-Kit — persönlicher Assistent über allen Projekten

Ein PA ist eine Session auf der **Meta-Ebene**, dem Ordner über allen Projekten. Sie plant, sortiert
und entscheidet mit dem Menschen, führt Board und Entscheidungen und steuert die Arbeits-Sessions
der Projekte: Aufträge per Nachricht, Rückweg über deren Transkript, Selbst-Clear mit
Übergabe-Datei. Gebaut wird drüben, nicht hier.

Das Kit ist ein Gerüst zum Kopieren, kein Teil des Plugins. Warum: ADR-0022, Aufbau seit 0.12.0:
ADR-0024.

## Inhalt

| Datei im Kit | Ziel auf der Meta-Ebene | Beantwortet |
| --- | --- | --- |
| `meta-CLAUDE.md` | `CLAUDE.md` | Was ist der PA, was darf er, wie spricht er mit den Sessions? |
| `PA/pa-CLAUDE.md` | `PA\CLAUDE.md` | Welche Regeln braucht nur der PA? |
| `PA/BOARD.md` | `PA\BOARD.md` | Was ist heute, diese Woche, bei wem wartet was? |
| `PA/todo/projekt.md` | `PA\todo\<projekt>.md` | Was liegt je Projekt im Backlog? |
| `PA/ziel.md` | `PA\ziel.md` | Woran wird gerade gebaut, und wer mergt als Nächstes? |
| `PA/waechter-prompt.md` | `PA\waechter-prompt.md` | Was prüft der PA regelmäßig von selbst? |
| `PA/INBOX.md` | `PA\INBOX.md` | Wo landet Ungeordnetes, bis es sortiert wird? |
| `PA/PROJEKTE.md` | `PA\PROJEKTE.md` | Wo steht jedes Projekt, und wo liest man seinen Stand? |
| `PA/ENTSCHEIDUNGEN.md` | `PA\ENTSCHEIDUNGEN.md` | Was ist entschieden und prallt künftig ab? |
| `PA/uebergabe.md` | `PA\uebergabe.md` | Was weiß der PA nach einem Clear noch? |
| `PA/logbuch.md` | `PA\logbuch.md` | Was haben die Sessions vollzogen? |
| `PA/prompts/README.md` | `PA\prompts\` | Wie kommt Arbeit in ein Projekt ohne eigene Session? |
| `agents/task-manager.md` | `.claude\agents\task-manager.md` | Stimmt das Board mit der Wirklichkeit überein? |
| `output-styles/Knapp.md` | `%USERPROFILE%\.claude\output-styles\Knapp.md` | In welcher Form antworten die Sessions? |

`meta-CLAUDE.md` und `pa-CLAUDE.md` heißen im Kit bewusst nicht `CLAUDE.md`: Sonst lädt jede Session,
die im Kit liest, sie als eigene Anweisung.

**Warum zwei Regeldateien:** Die Meta-`CLAUDE.md` lädt in jede Projekt-Session. Was nur der PA braucht,
kostete dort in jeder Session Kontext, ohne zu nützen. `PA\CLAUDE.md` lädt erst, wenn eine Session eine
Datei unter `PA\` liest.

**Wie viel davon:** Zum Start reichen Board, Projekte, Entscheidungen und Übergabe. `ziel.md` und der
Wächter lohnen sich erst, wenn der PA Arbeits-Sessions ohne Rückfrage weiterbeauftragen soll.

## Einrichtung (Windows, Claude Desktop, Code-Tab)

1. **Meta-Ordner festlegen.** Alle Projekte liegen als Unterordner darin, zum Beispiel
   `C:\Users\<name>\Claude\Projects\<projekt>`. Das ist tragend: Eine Session lädt jede `CLAUDE.md`
   oberhalb ihres Arbeitsverzeichnisses, auch nach einem Clear. So gelten die Regeln zum Draht auch
   in den Arbeits-Sessions.
2. **Kit kopieren.** Repo `Dimen2608/Projekt-Foundation` als ZIP laden (GitHub, „Code“ →
   „Download ZIP“) oder klonen. Aus `kits/pa/` in den Meta-Ordner:
   `meta-CLAUDE.md` → `CLAUDE.md`, `PA/` → `PA\`, darin `pa-CLAUDE.md` → `CLAUDE.md`,
   `agents/task-manager.md` → `.claude\agents\task-manager.md`. `README.md` bleibt im Kit.
3. **Plugin installieren** (für die Arbeits-Sessions: `project-foundation`, `project-orchestrate`
   und die anderen Skills). Mit Claude Code CLI im Terminal:

   ```bash
   claude plugin marketplace add Dimen2608/Projekt-Foundation
   ```

   ```bash
   claude plugin install project-foundation@projekt-foundation
   ```

   Ohne CLI: in einer Session der Desktop-App `/plugin` öffnen, Marketplace hinzufügen, Plugin
   installieren (nicht geprüft, Stand 2026-10-03). Wirkt in neuen Sessions bzw. nach
   `/reload-plugins`.
4. **Session `pa` starten.** Desktop-App → Code → neue Session, Ordner = Meta-Ordner. Modell und
   Effort bewusst wählen (Empfehlung: das stärkste Modell, Effort high). Session umbenennen in `pa`.
   Erster Auftrag: „Lies `CLAUDE.md` und `PA\`. Füll mit mir die Platzhalter `{{…}}` aus, eine
   Frage nach der anderen.“ Danach steht kein `{{` mehr in `CLAUDE.md` und `PA\`. Felder in
   spitzen Klammern (`<…>`) sind Musterzeilen für spätere Einträge und bleiben stehen.
5. **Arbeits-Sessions mit festen Namen.** Je Projekt eine Desktop-Session mit dem Projektordner als
   Ordner, umbenannt auf einen kurzen festen Namen (`/rename <name>` oder in der Seitenleiste). In
   die Tabelle unter „Draht zu den Sessions“ in `CLAUDE.md` eintragen. Die sessionId löst der PA
   per `list_sessions` am Ordner auf, nie aus dem Gedächtnis.
6. **Draht prüfen.** Der PA schickt einer Arbeits-Session einen kurzen Testauftrag („antworte pa mit
   einer Zeile per SendMessage“) und liest danach ihr Transkript per `list_events`. Kommt beides an,
   steht der Draht.
7. **Agent prüfen.** „Tagesstart“ sagen. Der PA ruft `task-manager` auf. Erscheint er nicht, die
   Session neu starten.
8. **Ausgabestil „Knapp“ einrichten.** `output-styles/Knapp.md` nach `~/.claude/output-styles/Knapp.md`
   kopieren (Windows `%USERPROFILE%\.claude\output-styles\`). Dann in `~/.claude/settings.json`
   `"outputStyle": "Knapp"` setzen oder den Stil in der Desktop-App unter Einstellungen → Claude Code
   wählen. Wirkt in neuen Sessions. Eine Session im WSL-Modus hat ein eigenes `~/.claude` und braucht
   die Datei dort ebenfalls.

Was die Menschen selbst einstellen, nicht der PA: Berechtigungen, Hooks, Plugins, Remote Control,
Push-Benachrichtigungen am Handy. Eine Nachricht des PA kann keine dieser Einstellungen ändern.

## Ehrliche Grenzen

Stand 2026-12-16, Claude Desktop (Windows). **Betrieb** heißt im laufenden Einsatz beobachtet, **Doku**
heißt nur gelesen. Was Nachrichten, Transkript und `clear_session` können, steht mit Datum an einer
Stelle: `plugins/project-foundation/skills/project-orchestrate/reference/mechanismen.md`. Hier nur, was
darüber hinaus den PA betrifft:

- **Der PA leert keine Session, die der Mensch angelegt hat.** Arbeits-Sessions leeren sich selbst, oder
  der Mensch tippt `/clear`. *(Doku)*
- **Sessions in Desktop-WSL haben kein `clear_session`**, und eine WSL-Session aus dem Terminal ist für
  den PA unsichtbar. Soll er sie ansprechen, wird sie in der Desktop-App im WSL-Modus gestartet.
  *(Betrieb)*
- **Der Classifier blockiert, wenn sich ein PA selbst Befugnisse über andere Sessions verschafft**
  (Schlüssel, sudo, eigene Rechte-Tabelle). Das ist die Schutzlinie. *(Betrieb)*
- **Der Wächter-Cron stirbt** mit jedem Clear und jedem Neustart der App. *(Betrieb)*
- **Der Task-Manager sieht keinen Chat.** Was nur dort entschieden wurde, muss der PA ihm mitgeben,
  sonst meldet er Erledigtes als offen. *(Betrieb)*
- **Das Logbuch wächst schnell.** Nie ganz lesen lassen, sondern gezielt suchen. *(Betrieb)*
