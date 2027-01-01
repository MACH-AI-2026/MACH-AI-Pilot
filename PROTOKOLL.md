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
- **Höchstens 2 Korrekturrunden je Aufgabe** (am Issue und am PR gezählt, ein neuer PR setzt nichts zurück). Gezählt werden nur die `status:korrektur`-Labels, die der Prüfstand (`github-actions[bot]`) gesetzt hat. Claude setzt `status:pruefung` erst **nach** dem Push. Ein Zähler im PR-Text ist nur Information. Danach setzt der Prüfstand `status:blockiert` und `chef-entscheidung`.

## Regeln des Prüfstands (Fassung 4)
- **Zuordnung:** Branch `claude/a-N` (N ohne führende Null), Basisbranch `main` (auch nach Umhängen), PR-Titel beginnt mit `[A-N]` (gleiches N), Autor `MACH-AI-2026`, kein Fork, Issue N offen und `freigegeben` zuletzt von `MACH-AI-Chef` gesetzt. Sonst `status:blockiert` + `chef-entscheidung`; das Issue bleibt unberührt.
- **Erlaubte Änderungen:** nur Dateien unter `stahl/` und `tests/`. Bestehende Testdateien dürfen erweitert werden (die unveränderten main-Tests laufen zusätzlich). Tests löschen oder umbenennen, `tests/__init__.py`, `conftest.py`, `sitecustomize.py`, `usercustomize.py`, `*.pth`, versteckte Dateien und alles andere → `status:blockiert` + `chef-entscheidung`.
- **Tests:** Die Tests des PR **und** die unveränderten Tests aus `main` müssen gegen den PR-Code grün sein (ohne Netz, nur lesend).
- **Codex-Ergebnis:** gilt nur für den aktuellen Head. Jede Codex-Prüfung mit P0/P1 (in Kommentaren oder im Haupttext), mit Status „Änderungen angefordert“, mit gelöschten oder bearbeiteten Kommentaren zählt als Befund. Das „Sauber“-Ergebnis zählt nur als unbearbeitete Codex-Quittung (`<!-- codex-review-receipt:v1 -->`) und nur, wenn die 10-stellige Kennung genau einem Commit des PR entspricht. Meldet der maschinenlesbare Codex-Status (`codex-review-state:v1`, volle Commit-SHA) für diesen Commit offene Befunde, gilt das als Befund; ist die Prüfung dort noch nicht abgeschlossen, wird gewartet.
- **Prüfnachweis:** erste Zeile `<!-- mach-ai:pruefstand v=4 run=<Lauf> sha=<Head> neu=<Status> -->`, nur von `github-actions[bot]`, unbearbeitet, aus dem **ersten Versuch** (kein Re-run) eines Laufs von `pruefstand.yml` auf `main` mit erlaubtem Ereignis und innerhalb dieses Laufs geschrieben; höchstens ein Nachweis je Lauf und PR. Alles andere ist ungültig. Re-runs und Läufe mit veralteter Workflow-Fassung schreiben nichts. Bewusst ohne Schlüssel oder Secret (Projektregel).
- **Wiederherstellung:** Der Prüfstand schreibt zuerst den Nachweis, dann die Labels. Jeder Lauf gleicht die Labels von PR und Issue an den gültigen Nachweis für den aktuellen Head an. `status:fertig` ohne gültigen Nachweis wird auf `status:pruefung` zurückgesetzt. Ein fertig-Nachweis gilt nur, solange die aktuelle Codex-Lage zum selben Head sauber ist; ein späterer P0/P1, angeforderte Änderungen oder eine laufende bzw. widersprüchliche Prüfung führen zur Neubewertung (Nachweise werden nie bearbeitet oder gelöscht). Ein Issue bleibt `status:fertig`, wenn sein zugeordneter, gültig fertig geprüfter PR von `MACH-AI-Chef` gemergt wurde; ein ohne Merge geschlossener PR zählt nicht.
- **Sicherheitswache:** Geprüft werden alle Workflow-Läufe der letzten 24 Stunden (bzw. seit der letzten Quittierung), vollständig. Mehr als 1000 Läufe, Re-runs, Läufe außerhalb von `pruefstand.yml` auf `main` oder mit unerlaubtem Ereignis lösen ein Issue „SICHERHEITSALARM“ mit `NOTBREMSE` aus – auch bei bereits aktiver Notbremse (einzige Ausnahme von der Bremsregel). Nur `MACH-AI-Chef` schließt es; schließt es jemand anderes, gilt die Notbremse weiter. Das Schließen durch den Chef quittiert alle älteren Läufe.
- **Pflicht-Einstellung (Christoph):** Actions-Policy „Workflow execution protections“ mit Ereignis-Allowlist `issues`, `issue_comment`, `schedule`. Erst damit können Workflows aus Branches gar nicht laufen und keine Nachweise fälschen.
- **Restrisiken:** Code unter `stahl/` läuft im selben Prozess wie die Tests und kann ihr Ergebnis beeinflussen; grüne Tests sind ein Qualitätssignal, kein Sicherheitsnachweis. Das teilweise Löschen von Codex-Kommentaren durch ein Konto mit Schreibrechten ist nicht sicher erkennbar. Maßgeblich bleibt Christophs Review des Diffs.
- Agenten setzen nie `status:fertig`, `status:blockiert`, `chef-entscheidung` oder `NOTBREMSE` und ändern nie Kommentare oder Reviews anderer.

## Notbremse
- **Stufe 1:** Christoph öffnet ein Issue mit dem Label `NOTBREMSE`. Jeder Lauf prüft das am Start und vor jedem Push.
- **Stufe 2:** Claude-Aufgaben pausieren und laufende Sitzungen abbrechen (claude.ai/code); Codex-Review ausschalten und laufende Codex-Aufgaben abbrechen (chatgpt.com/codex).
- **Stufe 3:** Pilot-Repo aus den App-Installationen „Claude“ und „ChatGPT Codex Connector“ entfernen.
