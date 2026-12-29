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

## Übernahme (Schutz gegen Doppelstart, repo-weit)
1. Notbremse prüfen (offenes Issue mit Label `NOTBREMSE`): wenn ja, beenden.
2. **Zentrale Vergabe:** Alle Übernahmen stehen als Kommentar im **einen** Issue mit dem Titel **„Vergabe“** (Label `vergabe`), nicht im Aufgaben-Issue. Gibt es dort eine gültige, nicht abgelaufene Übernahme eines anderen Laufs (für irgendeine Aufgabe): keine neue Aufgabe beginnen (WIP-Grenze 1 repo-weit).
3. Übernahme-Kommentar im Vergabe-Issue schreiben:
   `<!-- mach-ai:claim aufgabe=#N lauf=<Session-URL> bis=<UTC jetzt+90min> -->`
   Danach die Kommentare des Vergabe-Issues **neu lesen**. Es gilt nur die **früheste** gültige Übernahme im ganzen Repo. Ist es nicht die eigene: Kommentar „Übernahme zurückgezogen (Doppelstart)“ und beenden. Erst dann im Aufgaben-Issue `status:in-arbeit` setzen.
4. Vor jedem Push `git fetch` ausführen. Ist der Remote-Branch neuer als der eigene Stand, **nicht** pushen (kein Überschreiben, kein Force-Push), sondern beenden und kommentieren. Force-Push und Löschen sind zusätzlich per Ruleset für alle Branches gesperrt.
5. Abschluss oder Abgabe: Kommentar `<!-- mach-ai:release aufgabe=#N lauf=… -->` im Vergabe-Issue.

## Prüfpunkte und Fortsetzen
- Nach jedem Teilschritt: Commit, Push, Kommentar `<!-- mach-ai:checkpoint aufgabe=#N schritt=k/n lauf=… bis=<jetzt+90min> -->` im Vergabe-Issue (verlängert die Übernahme).
- **Wächter (Dispatcher):** Ist eine Frist abgelaufen, wird das Issue nicht sofort neu vergeben. Zuerst `status:limitpause` setzen und Kommentar `<!-- mach-ai:wartezeit bis=<jetzt+30min> -->`. Erst nach dieser zusätzlichen Wartezeit **und** wenn seit der Frist kein Commit und kein Kommentar der alten Sitzung kam, darf ein neuer Lauf übernehmen. Er setzt **auf demselben Branch ab dem letzten Prüfpunkt** fort. (Eine abgelaufene Frist allein beweist nicht, dass die alte Sitzung beendet ist.)

## Prüfrunden
- Nach dem PR: Label `status:pruefung`. Codex prüft automatisch beim Öffnen. Der Workflow „Prüfstand“ (läuft nur von `main`) führt die Tests aus, prüft Schutzdateien und wertet das Codex-Review aus.
- **Auslöser des Prüfstands** (immer in der Fassung auf `main`): Kommentar des Bots `chatgpt-codex-connector[bot]` am PR, Label `status:pruefung` am Aufgaben-Issue, Weck-Label `pruefstand-wecken` an einem Issue, dazu der Zeitplan alle 30 Minuten als Rückfallebene.
- **Weckruf:** Steht ein PR mit Codex-Ergebnis länger als 30 Minuten ohne `mach-ai:pruefstand`-Nachweis für seinen aktuellen Head, setzt der Arbeiter (oder Christoph) am zugehörigen **Issue** (nie am PR – dort löst es nichts aus und wird nicht entfernt) das Label `pruefstand-wecken` – nur nach bestandener Notbremsen-Prüfung, höchstens einmal je Lauf. Ist es schon gesetzt, wird kein zweites gesetzt; hängt es dort länger als 30 Minuten, darf es einmal entfernt und neu gesetzt werden. Der Prüfstand entfernt es bei jedem Lauf, der nicht durch die Notbremse gestoppt wird. Der Weckruf startet nur die Prüfung; er ändert keinen Status.
- Korrektur: nur Befunde des Bots `chatgpt-codex-connector[bot]` und des Prüfstands beheben, pushen, Rundenzähler im PR-Text erhöhen (`<!-- mach-ai:runde=K -->`) und **`@codex review`** kommentieren. Danach `status:pruefung`.
- **Höchstens 2 Korrekturrunden.** Danach setzt der Prüfstand `status:blockiert` und `chef-entscheidung`.

## Notbremse
- **Stufe 1:** Christoph öffnet ein Issue mit dem Label `NOTBREMSE`. Jeder Lauf prüft das am Start und vor jedem Push.
- **Stufe 2:** Claude-Aufgaben pausieren und laufende Sitzungen abbrechen (claude.ai/code); Codex-Review ausschalten und laufende Codex-Aufgaben abbrechen (chatgpt.com/codex).
- **Stufe 3:** Pilot-Repo aus den App-Installationen „Claude“ und „ChatGPT Codex Connector“ entfernen.
