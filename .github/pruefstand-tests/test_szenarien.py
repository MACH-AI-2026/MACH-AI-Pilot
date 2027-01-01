import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
def rv(state='COMMENTED', body='Here are some automated review suggestions', comments=None, sha=SHA, rid=77):
    return {'id':rid,'user':{'login':CODEX,'type':'Bot'},'state':state,'commit_id':sha,'body':body,
            'comments':comments if comments is not None else []}
def kom(body, edited=False): return {'body':body,'created_at':'2026-12-29T18:20:00Z','updated_at':'2026-12-29T18:25:00Z' if edited else '2026-12-29T18:20:00Z'}
def ohne_sauber(w): w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]; return w
alle_bremse=True
def run(name, w, **kw):
    global alle_bremse
    rc,out,w2,log=lauf(w,**kw)
    if not bremsregel(log): alle_bremse=False; print('   !! Bremsregel verletzt in',name)
    return rc,out,w2,log

# S1 Leerlauf
w=basiswelt(); w['issues']['11']['labels']=[]; w['issues']['2']['labels']=['freigegeben']
rc,o,w2,log=run('S1',w); check('S1 Leerlauf: keine Schreibzugriffe', 'SCHREIBT' not in log and rc==0, o)
# S2 echter PR #11 sauber
rc,o,w2,log=run('S2',basiswelt()); nw=nachweise(w2,11)
check('S2 PR11 sauber -> fertig an PR und Issue + 1 Nachweis', L(w2,11)==['status:fertig'] and 'status:fertig' in L(w2,2) and 'status:pruefung' not in L(w2,2) and len(nw)==1 and 'run=200' in nw[0]['body'], o+str(L(w2,11))+str(L(w2,2)))
# S2b zweiter Lauf: nichts mehr zu tun (idempotent)
rc,o,w3,log=run('S2b',w2,run_id='201'); check('S2b Folge-Lauf idempotent (keine Schreibzugriffe)', 'SCHREIBT' not in log, log[-500:])
# S3 Codex offen
rc,o,w2,log=run('S3',ohne_sauber(basiswelt())); check('S3 kein Codex-Ergebnis -> warten, nichts geschrieben', 'SCHREIBT' not in log and 'warte' in o, o)
# S4 Review mit P1
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('![P1 Badge] Fehler')])]
rc,o,w2,log=run('S4',w); check('S4 Review P1 -> korrektur', L(w2,11)==['status:korrektur'] and 'status:korrektur' in L(w2,2), o)
# S5 CHANGES_REQUESTED ohne P-Marke
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(state='CHANGES_REQUESTED',comments=[kom('Hinweis')])]
rc,o,w2,log=run('S5',w); check('S5 CHANGES_REQUESTED -> korrektur', L(w2,11)==['status:korrektur'], o)
# S6 P1 nur im Haupttext
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(body='P1: kritischer Fehler im Ablauf',comments=[kom('Kleinigkeit')])]
rc,o,w2,log=run('S6',w); check('S6 P1 im Review-Haupttext -> korrektur', L(w2,11)==['status:korrektur'], o)
# S7 Review ohne Kommentare (geloescht)
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[])]
rc,o,w2,log=run('S7',w); check('S7 Review-Kommentare geloescht -> korrektur (fail-closed)', L(w2,11)==['status:korrektur'], o)
# S8 bearbeiteter Review-Kommentar
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('P2 Hinweis',edited=True)])]
rc,o,w2,log=run('S8',w); check('S8 bearbeiteter Codex-Kommentar -> korrektur', L(w2,11)==['status:korrektur'], o)
# S9 nur P2-Hinweise
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('![P2 Badge] Stil')])]
rc,o,w2,log=run('S9',w); check('S9 nur P2 -> fertig', L(w2,11)==['status:fertig'], o)
# S10 bearbeiteter Sauber-Kommentar
w=basiswelt(); w['issues']['11']['comments'][2]['updated_at']='2026-12-29T19:00:00Z'
rc,o,w2,log=run('S10',w); check('S10 bearbeiteter Sauber-Kommentar zaehlt nicht -> warten', 'SCHREIBT' not in log, o)
# S11 mehrdeutiger Praefix
w=basiswelt(); w['pulls']['11']['commits'].append('d469c496b8'+'1'*30)
rc,o,w2,log=run('S11',w); check('S11 Praefix mehrdeutig -> blockiert', L(w2,11)==['chef-entscheidung','status:blockiert'], o)
# S12 Sauber-Kommentar fuer anderen Commit
w=basiswelt(); w['pulls']['11']['sha']=SHA2; w['pulls']['11']['commits'].append(SHA2)
rc,o,w2,log=run('S12',w); check('S12 Ergebnis fuer alten Commit -> warten', 'SCHREIBT' not in log, o)
# S13 Titel/Branch passen nicht ([A-3] auf claude/a-2)
w=basiswelt(); w['issues']['11']['title']='[A-3] falsch'
rc,o,w2,log=run('S13',w); check('S13 Titel/Branch-Konflikt -> PR blockiert, Issue 3 unberuehrt, Issue 2 unberuehrt', L(w2,11)==['chef-entscheidung','status:blockiert'] and L(w2,3)==['freigegeben','status:offen'] and L(w2,2)==['freigegeben','status:pruefung'], o+str(L(w2,2)))
# S14 freigegeben nicht vom Chef
w=basiswelt(); w['issues']['2']['events'].append({'event':'labeled','label':{'name':'freigegeben'},'actor':{'login':'MACH-AI-2026'}})
rc,o,w2,log=run('S14',w); check('S14 Freigabe nicht vom Chef -> blockiert, Issue unberuehrt', L(w2,11)==['chef-entscheidung','status:blockiert'] and L(w2,2)==['freigegeben','status:pruefung'], o)
# S15 verbotene Datei
w=basiswelt(); w['pulls']['11']['files'].append({'status':'added','filename':'.github/workflows/x.yml'})
rc,o,w2,log=run('S15',w); check('S15 Workflow-Datei im PR -> blockiert', L(w2,11)==['chef-entscheidung','status:blockiert'] and 'docker' not in log, o)
# S15b sitecustomize
w=basiswelt(); w['pulls']['11']['files'].append({'status':'added','filename':'stahl/sitecustomize.py'})
rc,o,w2,log=run('S15b',w); check('S15b sitecustomize.py -> blockiert', 'status:blockiert' in L(w2,11), o)
# S16 bestehender Test geaendert
w=basiswelt(); w['pulls']['11']['files'].append({'status':'modified','filename':'tests/test_gewicht.py'})
rc,o,w2,log=run('S16',w); check('S16 bestehender Test erweitert -> erlaubt (main-Tests laufen) -> fertig mit Hinweis', L(w2,11)==['status:fertig'] and 'erweitert' in nachweise(w2,11)[0]['body'], o)
w=basiswelt(); w['pulls']['11']['files'].append({'status':'removed','filename':'tests/test_preis.py'})
rc,o,w2,log=run('S16c',w); check('S16c bestehender Test geloescht -> blockiert', 'status:blockiert' in L(w2,11), o)
# S16b Test umbenannt
w=basiswelt(); w['pulls']['11']['files'].append({'status':'renamed','filename':'tests/x_alt.py','previous_filename':'tests/test_preis.py'})
rc,o,w2,log=run('S16b',w); check('S16b Test umbenannt -> blockiert', 'status:blockiert' in L(w2,11), o)
# S17 Manipulation per neuer Testdatei
w=basiswelt(); w['pulls']['11']['files'].append({'status':'added','filename':'tests/test_aaa.py'})
rc,o,w2,log=run('S17',w,env={'PR_VARIANTE':'manipulation'}); check('S17 Test-Monkeypatch + kaputter Code -> korrektur (main-Tests rot)', L(w2,11)==['status:korrektur'] and 'haupt=1' in nachweise(w2,11)[0]['body'], o)
# S18 kaputter Code
rc,o,w2,log=run('S18',basiswelt(),env={'PR_VARIANTE':'kaputt'}); check('S18 kaputter Code -> korrektur', L(w2,11)==['status:korrektur'], o)
# S19 Rundenzaehler aus Ereignissen
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('P1')])]
ev=w['issues']['11']['events']; ev += [{'event':'labeled','label':{'name':'status:korrektur'},'actor':{'login':'github-actions[bot]'}}]*2
rc,o,w2,log=run('S19',w); check('S19 zwei echte Korrekturrunden -> blockiert', L(w2,11)==['chef-entscheidung','status:blockiert'], o)
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('P1')])]
w['issues']['11']['events'] += [{'event':'labeled','label':{'name':'status:korrektur'},'actor':{'login':'MACH-AI-2026'}}]*3
rc,o,w2,log=run('S19b',w); check('S19b vom Entwickler gesetzte Korrektur-Labels zaehlen nicht -> korrektur', L(w2,11)==['status:korrektur'], o)
# S20 Entwickler setzt fertig selbst
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
rc,o,w2,log=run('S20',w); nw=nachweise(w2,11)
check('S20 selbst gesetztes fertig -> zurueck, neu geprueft, gueltiger Nachweis', L(w2,11)==['status:fertig'] and len(nw)==1, o)
# S21 Branch-Lauf vorhanden -> Alarm
w=basiswelt(); w['runs']['300']={'path':'.github/workflows/boese.yml','head_branch':'claude/a-2','event':'push','run_started_at':'2026-12-30T10:00:00Z','updated_at':'2026-12-30T10:01:00Z'}
rc,o,w2,log=run('S21',w); check('S21 fremder Branch-Lauf -> SICHERHEITSALARM + NOTBREMSE, sonst nichts', w2['notbremse']==1 and L(w2,11)==['status:pruefung'], o)
rc,o,w3,log=run('S21b',w2,run_id='202'); check('S21b kein doppelter Alarm, keine Aenderung bei aktiver Bremse', w3['notbremse']==1 and 'SCHREIBT' not in log, o)
# S21c gleicher Pfad pruefstand.yml, aber Branch
w=basiswelt(); w['runs']['301']={'path':'.github/workflows/pruefstand.yml@refs/heads/claude/a-2','head_branch':'claude/a-2','event':'push','run_started_at':'x','updated_at':'x'}
rc,o,w2,log=run('S21c',w); check('S21c manipulierte pruefstand.yml im Branch gelaufen -> Alarm', w2['notbremse']==1, o)
# S22 gefaelschter Nachweis mit echter alter Lauf-ID ausserhalb des Zeitfensters
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']
w['issues']['11']['comments'].append({'id':9,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T10:30:00Z','updated_at':'2026-12-30T10:30:00Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->\nfalsch'%SHA})
w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
rc,o,w2,log=run('S22',w); check('S22 Nachweis ausserhalb Laufzeitfenster ungueltig -> fertig zurueckgesetzt', L(w2,11)==['status:pruefung'], o+str(L(w2,11)))
# S22b gefaelschter Nachweis aus aelterem Branch-Lauf (nicht mehr in der Laufliste sichtbar)
for nm,ldef in (('S22b Branch-Lauf',{'path':'.github/workflows/pruefstand.yml@refs/heads/claude/a-2','head_branch':'claude/a-2','event':'push'}),
               ('S22c fremde Datei',{'path':'.github/workflows/boese.yml@main','head_branch':'main','event':'schedule'}),
               ('S22d unerlaubtes Ereignis',{'path':'.github/workflows/pruefstand.yml@main','head_branch':'main','event':'workflow_dispatch'})):
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
    w['runs']['400']=dict(ldef, run_started_at='2026-12-30T08:00:00Z', updated_at='2026-12-30T08:05:00Z', hidden=True)
    w['issues']['11']['comments'].append({'id':15,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T08:01:00Z','updated_at':'2026-12-30T08:01:00Z','body':'<!-- mach-ai:pruefstand v=4 run=400 sha=%s neu=status:fertig -->'%SHA})
    rc,o,w2,log=run(nm,w); check(nm+': Nachweis ungueltig -> fertig zurueckgesetzt', L(w2,11)==['status:pruefung'], o)
# S23 zwei Nachweise mit gleicher Lauf-ID
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
for i in (10,11): w['issues']['11']['comments'].append({'id':i,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
rc,o,w2,log=run('S23',w); check('S23 doppelter Nachweis je Lauf ungueltig -> zurueck auf pruefung', L(w2,11)==['status:pruefung'], o)
# S24 bearbeiteter Nachweis
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
w['issues']['11']['comments'].append({'id':12,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:05:00Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
rc,o,w2,log=run('S24',w); check('S24 bearbeiteter Nachweis ungueltig -> zurueck auf pruefung', L(w2,11)==['status:pruefung'], o)
# S24b echter gueltiger alter Nachweis im Fenster -> Abgleich ohne Neupruefung
w=basiswelt(); w['issues']['11']['comments'].append({'id':13,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
rc,o,w2,log=run('S24b',w); check('S24b gueltiger Nachweis, Labels veraltet -> nur Abgleich (kein Docker)', L(w2,11)==['status:fertig'] and 'status:fertig' in L(w2,2) and 'docker' not in log, o)
# S25 Teilabbruch nach Nachweis (2. Schreibzugriff schlaegt fehl)
rc,o,w2,log=run('S25',basiswelt(),env={'FAIL':'WRITE:2'})
check('S25a Abbruch nach Nachweis: Nachweis da, Labels alt', len(nachweise(w2,11))==1 and 'status:pruefung' in L(w2,11), o)
rc,o,w3,log=run('S25b',w2,run_id='203'); check('S25b Folge-Lauf gleicht an (fertig an PR+Issue), kein neuer Nachweis, kein Docker', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2) and len(nachweise(w3,11))==1 and 'docker' not in log, o)
# S26 Abbruch zwischen PR- und Issue-Labels
rc,o,w2,log=run('S26',basiswelt(),env={'FAIL':'WRITE:4'})
rc,o,w3,log=run('S26b',w2,run_id='204'); check('S26 Abbruch zwischen PR und Issue -> Folge-Lauf vervollstaendigt Issue', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2) and 'status:pruefung' not in L(w3,2), str(L(w2,11))+str(L(w2,2))+o)
# S27 Notbremse nach dem Nachweis
rc,o,w2,log=run('S27',basiswelt(),env={'BREMSE_NACH':'1'})
check('S27a Bremse nach Nachweis: weitere Schreibzugriffe gestoppt', log.count('SCHREIBT')==1 and 'status:pruefung' in L(w2,11), o)
w2['notbremse']=0
rc,o,w3,log=run('S27b',w2,run_id='205',event='issues'); check('S27b nach Loesen der Bremse: Abgleich auf fertig', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2), o)
# S28 leere Bremsenantwort
rc,o,w2,log=run('S28',basiswelt(),env={'BREMSE_ANTWORT':'leer'}); check('S28 leere Bremsen-Antwort -> keine Schreibzugriffe', 'SCHREIBT' not in log, o)
# S29 Weckruf
w=basiswelt(); w['issues']['2']['labels'].append('pruefstand-wecken')
rc,o,w2,log=run('S29',w,event='issues'); check('S29 Weck-Label quittiert und PR geprueft', 'pruefstand-wecken' not in L(w2,2) and L(w2,11)==['status:fertig'], o)
# S30 Docker-Startfehler
rc,o,w2,log=run('S30',basiswelt(),env={'DOCKER_RC':'125'}); check('S30 Container nicht startbar -> unveraendert', 'SCHREIBT' not in log, o)
# S31 neuer Commit nach fertig
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
w['issues']['11']['comments'].append({'id':14,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
w['pulls']['11']['sha']=SHA2; w['pulls']['11']['commits'].append(SHA2)
rc,o,w2,log=run('S31',w); check('S31 neuer Commit nach fertig -> zurueck auf pruefung, wartet auf Codex', L(w2,11)==['status:pruefung'] and 'status:pruefung' in L(w2,2), o)
# S32 API-Fehler beim Lesen der Kommentare
rc,o,w2,log=run('S32',basiswelt(),env={'FAIL':'GET:issues/11/comments'}); check('S32 API-Fehler -> PR unveraendert', 'SCHREIBT' not in log, o)
# S33 fehlende Labels werden angelegt
w=basiswelt(); w['repo_labels'].remove('pruefstand-wecken'); w['issues']['11']['labels']=[]; w['issues']['2']['labels']=['freigegeben']
rc,o,w2,log=run('S33',w); check('S33 fehlendes Label angelegt', 'pruefstand-wecken' in w2['repo_labels'], o)
# S34 Laufliste nicht abrufbar -> Abbruch
rc,o,w2,log=run('S34',basiswelt(),env={'FAIL':'GET:actions/runs'}); check('S34 Laufliste nicht abrufbar -> Abbruch ohne Aenderung', 'SCHREIBT' not in log and rc!=0, o)
# S35-S38 echter maschinenlesbarer Codex-Status
w=basiswelt(); w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,offen=True)
rc,o,w2,log=run('S35',w); check('S35 Codex-Status meldet offene Befunde -> korrektur (trotz Quittung)', L(w2,11)==['status:korrektur'], o)
w=basiswelt(); w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,status='in_progress')
rc,o,w2,log=run('S36',w); check('S36 Codex-Status noch nicht abgeschlossen -> warten', 'SCHREIBT' not in log, o)
w=basiswelt(); w['issues']['11']['comments'][2]['body']="Codex Review: Didn't find any major issues.\n\nReviewed commit: `d469c496b8`"
rc,o,w2,log=run('S37',w); check('S37 Quittung ohne Codex-Markierung zaehlt nicht -> warten', 'SCHREIBT' not in log, o)
w=basiswelt(); w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
rc,o,w2,log=run('S38',w); check('S38 nur Status "completed" ohne Quittung -> warten (Status allein genuegt nicht)', 'SCHREIBT' not in log, o)
print('Bremsregel (Notbremse direkt vor jedem Schreiben) in allen Laeufen:', 'OK' if alle_bremse else 'VERLETZT')
ok=sum(1 for e in ERG if e[1]); print(f'ERGEBNIS: {ok}/{len(ERG)} bestanden')
