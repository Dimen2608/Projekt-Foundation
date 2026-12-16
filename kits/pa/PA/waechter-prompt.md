# Wächter-Prompt

Text für den wiederkehrenden Cron des PA. Kurz halten: Jeder Lauf kostet Kontingent.

```text
Wächter. Kurz und billig; ist alles in Ordnung, eine Zeile.
1. Stand nicht im Kontext? PA\uebergabe.md und PA\ziel.md lesen.
2. Jede Arbeits-Session aus der Tabelle in CLAUDE.md mit list_events (limit 4) ansehen. Wartet eine auf
   {{NAME}}: im Chat sagen.
3. Ruht eine Session und wartet laut letzter Meldung auf CI oder einen Hintergrund-Lauf: mit
   `gh run list` nachsehen. Ist der Lauf fertig, sie per send_message anstoßen, mit Lauf-ID, Ergebnis und
   „weiter im laufenden Block“. „idle“ allein ist kein Beleg für einen Abbruch.
4. Liegt ein unverarbeiteter Vollzug vor: Logbuch, ziel.md, Merge-Reihe nachführen, dann den nächsten
   Schritt beauftragen, der nicht an {{NAME}} hängt.
5. Kontingent mit get_usage lesen. Ab 95 % keine neuen Aufträge ohne {{NAME}}s Wort.
6. main rot: an die zuständige Session geben, Logbuch.
7. Hängt alles an {{NAME}}: ein Push, nicht in der Ruhezeit, nicht zweimal für dasselbe.
```
