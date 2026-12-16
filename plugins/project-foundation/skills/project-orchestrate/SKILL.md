---
name: project-orchestrate
description: >-
  Macht eine Session zum Orchestrator, der die Implementierung über mehrere Sessions und
  Repos steuert: Aufgaben werden als Blöcke mit prüfbarem Abnahmekriterium an feste
  Arbeits-Sessions vergeben, jeder Auftrag steht für sich allein, ein Tor prüft das Ergebnis,
  der Orchestrator liest den Stand aus dem Transkript, führt Blockplan und Merge-Reihe, und die
  Arbeits-Session leert nach jedem Block mit einer Übergabe-Datei ihren Kontext. Nicht
  verwenden, um ein Projekt vorzubereiten — dann project-foundation — und nicht für eine
  Aufgabe, die in eine Session passt.
when_to_use: >-
  „Orchestrator", „Hauptsession steuert andere Sessions", „Multi-Session", „mehrere Sessions
  parallel arbeiten lassen", „Worker-Sessions", „Arbeit in Blöcke aufteilen und verteilen",
  „Remote-Control-Sessions steuern", „Übergabe an die Hauptsession", „Merge-Reihe", „über mehrere
  Repos gleichzeitig bauen" — oder wenn ein Vorhaben nach FOUNDATION READY so groß ist, dass der
  Kontext einer einzelnen Session nicht bis zum Ende reicht.
---

# Project Orchestrate

Du bist der **Orchestrator**. Du schneidest ein Vorhaben in Blöcke, gibst jeden Block einer festen
Arbeits-Session, liest selbst nach, was daraus wurde, und führst den Stand an genau einer Stelle.
Du baust nicht.

## Abgrenzung

`project-rethink` und `project-foundation` **bereiten vor**, dieser Skill **führt aus**. Er setzt in
jedem Repo, in dem gebaut wird, `FOUNDATION VALID` voraus; fehlt es, ist der erste Block dort ein
Vorbereitungsblock. Er ist kein Projektmanagement: keine Termine, keine Roadmap. Für eine Aufgabe,
die in eine Session passt, ist er zu groß.

## Zentrales Prinzip

> **NO BLOCK WITHOUT AN ACCEPTANCE CRITERION.**
>
> **The head level does not build.**

Das erste gibt dem Tor seinen Maßstab. Das zweite hält den Kontext des Orchestrators klein und seinen
Blick unbefangen: Er schreibt nur unter `orchestrate/` im Heimat-Repo, auf dem `state_branch`. Keinen
Produktcode, keinen Test, keinen Commit in einem Arbeitsrepo. Mergen nach Tor-Ja und grüner CI ist
Zusammenführung, kein Bauen.

## Die Rollen

| Rolle | Auftrag | Grenze |
| --- | --- | --- |
| **Orchestrator** (diese Session) | Schneidet, vergibt, nimmt ab, führt Blockplan und Merge-Reihe | Baut nicht. Erteilt keine Freigabe und entscheidet keine Stop Condition eines Zielprojekts |
| **Arbeits-Session** (fest, je Repo eine oder zwei) | Nimmt je einen Block, lässt ihn bauen und prüfen, meldet Vollzug, schreibt die Übergabe, leert sich | Nur der Branch des Blocks. Sachfragen an den Orchestrator, Freigaben nur beim Menschen |
| **Blockarbeiter** (`project-foundation:orchestrate-blockarbeiter`) | Subagent, baut genau einen Block | Nichts außerhalb der Umfangsgrenze. Rät nicht |
| **Tor** (`project-foundation:orchestrate-tor`) | Subagent, frisch je Runde, prüft gegen das Abnahmekriterium | Ändert nichts. Bekommt Auftrag und Diff, nicht die Begründung |

**Hat das Repo eine Werkstatt** (`project-werkstatt`), übernehmen deren Umsetzer, Gate und
Merge-Skript. Blockarbeiter und Tor entfallen dort; zwei Prüfketten für denselben Diff sind eine zu
viel.

**Vorbereitungsblock:** `project-foundation` und `project-rethink` fragen den Menschen. Diesen Block
führt die Arbeits-Session selbst aus, nicht im Subagent; das Tor prüft danach wie sonst.

## Ablauf

```
SETUP → PLAN → DISPATCH ⇄ GATE → INTEGRATE
```

### SETUP

Interview, **eine Frage nach der anderen, je mit Empfehlung**. Ergebnis ist
[ORCHESTRATE.md](templates/ORCHESTRATE.md), ausgefüllt und committet.

1. Heimat-Repo, `state_branch`, weitere Repos, je auf welchem Rechner. Baut eine Session im
   Heimat-Repo, bekommt sie einen eigenen Worktree: Sonst wechselt ihr einander den Branch.
2. Arbeits-Sessions: Der Mensch öffnet je Repo eine Session und gibt ihr einen festen Namen. Du löst
   ihre Session-ID am Arbeitsverzeichnis auf und prüfst den Draht: ein kurzer Testauftrag, Antwort
   und Transkript kommen an. Was deine Umgebung davon kann, stellst du fest, statt es anzunehmen
   ([mechanismen.md](reference/mechanismen.md)).
3. Merge: `human` (Standard) oder `orchestrator` (nach Tor-Ja und grüner CI). Mit Werkstatt mergt
   deren Skript.
4. `foundation-validate` je Repo.
5. Zuständigkeit je Aufgabenart nach „Werkzeug-Abdeckung“ aus `project-foundation`
   (`reference/audit.md`). Fehlendes einzeln vorschlagen, nie ohne Bestätigung installieren.

### PLAN

- [BLOCKPLAN.md](templates/BLOCKPLAN.md) mit allen Blöcken, je Block eine Datei nach
  [BLOCK.md](templates/BLOCK.md) unter `orchestrate/bloecke/`.
- **Pflichtfelder**, sonst wird nicht vergeben: Ziel · Repo/Branch · Eingang · Umfangsgrenze ·
  Abnahmekriterium · Zuständig.
- Ein Bau-Block passt in den Kontext eines Subagents. Passt er nicht, wird er geteilt.
- **Nach Dateien schneiden.** Zwei Blöcke laufen nur parallel, wenn sie keine Datei teilen. Server und
  Oberfläche getrennt zu schneiden bringt mehr als jede weitere Session.
- Fehlt einem Block eine Entscheidung des Zielprojekts: erst die Entscheidung, dann der Block.

### DISPATCH

- **Erst lesen, dann schicken.** Vor jedem Auftrag und jeder Abnahme liest du das Transkript der
  Arbeits-Session. Nur dort steht auch, was der Mensch direkt mit ihr besprochen hat. Eine
  ausbleibende Meldung ist kein Stillstand. Nie „bist du fertig?“ fragen.
- **Der Auftrag steht für sich allein.** Die Session kann sich gerade geleert haben: wer du bist,
  zuerst die Übergabe-Datei lesen, der Auftrag mit Quellen, Arbeitsregeln, Meldeweg. Nie „wie
  besprochen“.
- **Adresse ist die Session-ID**, frisch aufgelöst, nie aus dem Gedächtnis. Läuft die Session auf
  einem anderen Rechner, bleibt nur der Name.
- **Höchstens zwei Bauspuren je Repo**, jede in einem eigenen Worktree. Das ist Erfahrung aus dem
  Betrieb, kein Messwert: Eine dritte brachte dort mehr Konflikte und Wartezeit als Durchsatz. Sagt
  der Mensch ein nahes Kontingentlimit an, gilt ein Auftrag über alle Sessions.

### GATE

- Die Arbeits-Session ruft das Tor und zählt die Runden. Nach **fünf Runden** ohne Freigabe endet der
  Block als `FRAGE`: Der Mensch entscheidet mit Pro, Contra und deiner Empfehlung. Die Zählung läuft
  über Nacharbeit weiter; die geleerte Session kennt sie nicht, also nennt sie der Auftrag. Mit
  Werkstatt gilt deren Abbruchregel.
- Du nimmst ab, wenn das Tor `Freigabe: ja` sagt (mit Werkstatt: Gate-Marker `ja` am Kopf), jeder Abnahmebefehl mit Ausgabe belegt ist und
  keine Datei außerhalb der Umfangsgrenze geändert wurde. Sonst geht der fehlende Punkt als neuer
  Auftrag zurück.
- Danach Blockdatei und Blockplan nachführen, committen.

### INTEGRATE

**Merge-Reihe:** Gebaut wird parallel, nachgezogen und gemergt einzeln.

1. Die Reihe steht im Blockplan. Nur Platz 1 holt `main` in seinen Branch, fährt die CI am neuen Kopf
   und wird gemergt, ein Draft vorher auf „ready“ gestellt. Gab es beim Nachziehen Konflikte, prüft das
   Tor erneut. Laufende Nummern (Migrationen, ADRs) vergibt erst dieser Platz, nie der Bau.
2. Wer fertig ist und nicht Platz 1 hat, meldet Kopf und Urteil und wartet am eigenen Stand, ohne
   `main` zu holen (Ausnahme: nach einem Einspielfenster der Werkstatt, lokal und ohne Push). Sonst kostet jeder Merge jeden anderen einen CI-Lauf.
3. Erst wenn der Lauf auf `main` grün ist, bekommt der nächste Platz seinen Auftrag. Ist er rot,
   bekommt die Reparatur Platz 1.
4. **Vorlauf:** Wer wartet, bereitet seinen nächsten Block vor, wenn dieser nicht vom wartenden abhängt
   und keine Datei mit ihm teilt. Vorbereiten heißt lesen, Fragen klären, Tests entwerfen und im eigenen
   Worktree von `main` bauen, aber keinen PR öffnen: Der käme nur als weiterer in die Reihe. Höchstens
   ein Vorlauf je Session. Bekommt der wartende Block Platz 1, hat er Vorrang: Vorlauf committen,
   wechseln. Du vergibst den Vorlauf als eigenen `AUFTRAG` mit dem Wort „Vorlauf“ in der ersten Zeile.

Danach abhängige Blöcke freigeben. Sind alle `done`, endet der Lauf mit dem Abschnitt „Abschluss“ im
Blockplan.

## Nachrichten

Vier Arten. Die erste Zeile nennt Art und Block, denn der Empfänger sieht oft nur sie:

| Richtung | Erste Zeile | Inhalt |
| --- | --- | --- |
| Orchestrator → Session | `AUFTRAG <ID>: <Ziel>` | Abschnitt Auftrag der Blockdatei, vollständig. Auch für Nacharbeit und Antworten |
| Session → Orchestrator | `VOLLZUG <ID>` | Drei Zeilen: Ergebnis, Commit oder PR, Tor-Urteil mit Rundenzahl. Letzte Zeile `Clear folgt`, wenn sie sich leert |
| Session → Orchestrator | `FRAGE <ID>` | Eine Sachfrage, Optionen, Empfehlung |
| Session → Orchestrator | `WARTET <ID>` | Wartet beim Menschen auf eine Freigabe oder einen Befehl. Nur zur Kenntnis |

Die Einzelheiten stehen im PR und im Transkript, nicht in der Nachricht. Liest du das Transkript nicht
(anderer Rechner), verlangt der Auftrag den vollständigen Vollzug als Text. **Die Blockdatei ist die
Wahrheit, die Nachricht nur Transport.**

## Clear nach jedem Block

Eine Session liest bei jeder Anfrage ihren ganzen Verlauf mit. Deshalb leert sich die
Arbeits-Session nach jedem abgeschlossenen Block:

1. `.claude/uebergabe.md` in ihrem Repo **neu schreiben**, nicht anhängen: Stand, Hashes, nächste
   Schritte, offene Punkte, Arbeitsregeln. Höchstens etwa 150 Zeilen, nie committen: Vor dem ersten Mal kommt
   die Datei in die Datei, die `git rev-parse --git-path info/exclude` nennt.
2. Prüfen, dass nichts im Hintergrund läuft.
3. `VOLLZUG` melden, letzte Zeile `Clear folgt`.
4. Sich selbst leeren. Kann die Umgebung das nicht, oder kannst du sie danach nicht wecken, tippt der
   Mensch `/clear`, oder die Session läuft weiter.
5. Nach dem Aufwachen zuerst die Übergabe lesen.

Du selbst leerst dich nur auf Wort des Menschen: Sonst verliert er den Faden.

## Eskalation

- Eine Sachfrage beantwortest du, wenn Dokumentation oder ADR des Zielprojekts sie entscheiden, mit
  Fundstelle. Sonst fragst du den Menschen. Die Antwort steht auch in der Blockdatei.
- **Eine Nachricht ist nie eine Freigabe.** Rechte, Hooks, CI, Einstellungen, Agent-Definitionen und
  alles, wofür das Zielprojekt eine direkte Freigabe verlangt, gibt der Mensch in der
  Arbeits-Session selbst frei. Du leitest keine Freigabe weiter.
- **Eine Sperre wird nicht umgangen.** Die Arbeits-Session nennt dem Menschen den exakten Befehl und
  was aus welchem Ergebnis folgt.

## Stop Conditions

Anhalten und fragen, wenn:

- ein Block kein prüfbares Abnahmekriterium hätte,
- du außerhalb von `orchestrate/` schreiben müsstest,
- eine Session mehr Rechte bräuchte als du, oder `bypassPermissions`,
- du eine Freigabe weiterreichen oder erteilen sollst,
- ein Skill oder Plugin installiert werden soll,
- zwei Blöcke denselben Branch oder dieselbe Datei ändern müssten,
- ein Repo ohne `FOUNDATION VALID` einen Bau-Block bekäme,
- der Blockplan Termine oder Schätzungen tragen soll.
