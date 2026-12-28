# Arbeitsprotokoll Claude ↔ Codex (Pilot, verbindlich)

## Zustände
Jedes Aufgaben-Issue trägt **genau ein** Status-Label:

| Label | Bedeutung | Wer setzt es |
|---|---|---|
| `status:offen` | bereit, wartet auf Übernahme | Christoph (zusammen mit `freigegeben`) |
| `status:in-arbeit` | Claude entwickelt | Claude |
| `status:pruefung` | PR offen, wartet auf Codex-Review und Prüfstand | Claude |
| `status:korrektur` | Codex-Befund oder Prüfstand rot, Claude korrigiert | Prüfstand-Workflow |
| `status:limitpause` | Lauf ohne Abschluss beendet (Limit, Abbruch, Absturz), wird fortgesetzt | Dispatcher (Wächter) |
| `status:blockiert` | Rundengrenze erreicht oder Chef-Frage; dazu `chef-entscheidung` | Prüfstand-Workflow oder Claude |
| `status:fertig` | Codex ohne P0/P1 **und** Prüfstand grün, wartet auf Christophs Merge | Prüfstand-Workflow |

Nur Issues mit Label **`freigegeben`** dürfen übernommen werden. Status-Labels stehen gleichlautend auch am PR.

## Kennungen
- Aufgaben-ID = Issue-Nummer. Branch: **`claude/a-<issue>`**. PR-Titel beginnt mit `[A-<issue>]`.
- Lauf-ID = Session-URL. Sie steht in jedem Übernahme- und Prüfpunkt-Kommentar und als Commit-Trailer `Claude-Session:`.

## Übernahme (Schutz gegen Doppelstart)
1. Notbremse prüfen (offenes Issue mit Label `NOTBREMSE`): wenn ja, beenden.
2. **WIP-Grenze 1:** Gibt es irgendein Issue mit `status:in-arbeit` oder `status:korrektur` und einer gültigen, nicht abgelaufenen Übernahme, keine neue Aufgabe beginnen.
3. Übernahme-Kommentar schreiben:
   `<!-- mach-ai:claim aufgabe=#N lauf=<Session-URL> bis=<UTC jetzt+90min> -->`
   Danach alle Kommentare **neu lesen**. Gilt nur die **früheste** gültige Übernahme. Ist es nicht die eigene: Kommentar „Übernahme zurückgezogen (Doppelstart)“ und beenden.
4. Vor jedem Push `git fetch` ausführen. Ist der Remote-Branch neuer als der eigene Stand, **nicht** pushen (kein Überschreiben, kein Force-Push), sondern beenden und kommentieren.

## Prüfpunkte und Fortsetzen
- Nach jedem Teilschritt: Commit, Push, Kommentar `<!-- mach-ai:checkpoint aufgabe=#N schritt=k/n lauf=… bis=<jetzt+90min> -->`.
- **Wächter (Dispatcher):** Ist eine Frist abgelaufen, wird das Issue nicht sofort neu vergeben. Zuerst `status:limitpause` setzen und Kommentar `<!-- mach-ai:wartezeit bis=<jetzt+30min> -->`. Erst nach dieser zusätzlichen Wartezeit **und** wenn seit der Frist kein Commit und kein Kommentar der alten Sitzung kam, darf ein neuer Lauf übernehmen. Er setzt **auf demselben Branch ab dem letzten Prüfpunkt** fort. (Eine abgelaufene Frist allein beweist nicht, dass die alte Sitzung beendet ist.)

## Prüfrunden
- Nach dem PR: Label `status:pruefung`. Codex prüft automatisch beim Öffnen. Der Workflow „Prüfstand“ (läuft nur von `main`) führt die Tests aus, prüft Schutzdateien und wertet das Codex-Review aus.
- Korrektur: nur Befunde des Bots `chatgpt-codex-connector[bot]` und des Prüfstands beheben, pushen, Rundenzähler im PR-Text erhöhen (`<!-- mach-ai:runde=K -->`) und **`@codex review`** kommentieren. Danach `status:pruefung`.
- **Höchstens 2 Korrekturrunden.** Danach setzt der Prüfstand `status:blockiert` und `chef-entscheidung`.

## Notbremse
- **Stufe 1:** Christoph öffnet ein Issue mit dem Label `NOTBREMSE`. Jeder Lauf prüft das am Start und vor jedem Push.
- **Stufe 2:** Claude-Aufgaben pausieren und laufende Sitzungen abbrechen (claude.ai/code); Codex-Review ausschalten und laufende Codex-Aufgaben abbrechen (chatgpt.com/codex).
- **Stufe 3:** Pilot-Repo aus den App-Installationen „Claude“ und „ChatGPT Codex Connector“ entfernen.
