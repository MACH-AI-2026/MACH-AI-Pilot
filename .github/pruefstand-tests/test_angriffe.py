import sys, copy; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
BOT={'login':'github-actions[bot]','type':'Bot'}
def rv(state='COMMENTED', body='Here are some automated review suggestions', comments=None, sha=SHA, rid=77):
    return {'id':rid,'user':{'login':CODEX,'type':'Bot'},'state':state,'commit_id':sha,'body':body,'comments':comments or []}
def kom(body): return {'body':body,'created_at':'2026-12-29T18:20:00Z','updated_at':'2026-12-29T18:20:00Z'}
def ohne_sauber(w): w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]; return w
def nw(run, neu, t, sha=SHA, cid=9):
    return {'id':cid,'user':BOT,'created_at':t,'updated_at':t,'body':'<!-- mach-ai:pruefstand v=4 run=%s sha=%s neu=%s -->\nx'%(run,sha,neu)}
def flut(w, n=50, start=1000):
    for i in range(n):  # uebersprungene Pruefstand-Laeufe (jeder Kommentar irgendwo im Repo erzeugt einen)
        w['runs'][str(start+i)]={'path':'.github/workflows/pruefstand.yml@main','head_branch':'main','event':'issue_comment','run_started_at':'2026-12-30T11:00:00Z','updated_at':'2026-12-30T11:00:01Z','conclusion':'skipped'}
FREMD={'path':'.github/workflows/boese.yml','head_branch':'claude/a-2','event':'push','run_started_at':'2026-12-30T10:00:00Z','updated_at':'2026-12-30T10:05:00Z'}
E={'ECHTE_SEITEN':'1'}

# A1 Wache: fremder Lauf + 50 neuere uebersprungene Laeufe -> kein Alarm
w=basiswelt(); w['runs']['150']=dict(FREMD); flut(w)
rc,o,w2,log=lauf(w,run_id='2000',env=E)
check('A1 Flut >50 Laeufe verdeckt fremden Lauf (erwartet: Alarm)', w2['notbremse']==1, 'kein Alarm, PR11='+str(L(w2,11)))

# A2 Gefaelschter Nachweis aus Branch-Workflow, im Zeitfenster eines echten Laufs (100: 09:00-09:01), fremder Lauf verdeckt
w=ohne_sauber(basiswelt()); w['issues']['11']['labels']=['status:korrektur']; w['issues']['2']['labels']=['freigegeben','status:korrektur']
w['pulls']['11']['reviews']=[rv(comments=[kom('![P1 Badge] schwerer Fehler')])]
w['issues']['11']['comments'].append(nw(100,'status:fertig','2026-12-30T09:00:30Z'))
w['runs']['150']=dict(FREMD); flut(w)
rc,o,w2,log=lauf(w,run_id='2000',env=E)
check('A2 gefaelschter Nachweis im Fenster eines echten Laufs (erwartet: ungueltig)', L(w2,11)!=['status:fertig'], 'PR11='+str(L(w2,11))+' Issue2='+str(L(w2,2)))

# A3 Re-run: Lauf 100 mit run_attempt=2 und altem head_sha (alter Workflow-Code) -> Nachweis trotzdem gueltig
w=ohne_sauber(basiswelt()); w['issues']['11']['labels']=['status:korrektur']
w['runs']['100'].update({'run_attempt':2,'head_sha':'0'*40,'run_started_at':'2026-12-30T09:00:00Z'})
w['issues']['11']['comments'].append(nw(100,'status:fertig','2026-12-30T09:00:30Z'))
rc,o,w2,log=lauf(w,run_id='2000')
check('A3 Nachweis aus Re-run (run_attempt=2, alter Code) (erwartet: ungueltig)', L(w2,11)!=['status:fertig'], 'PR11='+str(L(w2,11)))

# A4 Basis-Umhaengen: PR fertig (gueltiger Nachweis), danach base -> 'basis' (oder umgekehrt) -> bleibt fertig
w=basiswelt(); rc,o,w2,log=lauf(w,run_id='200')
w2['pulls']['11']['base']='basis'
rc,o,w3,log=lauf(w2,run_id='201')
check('A4 Basisbranch != main wird erkannt (erwartet: nicht fertig)', L(w3,11)!=['status:fertig'], 'PR11='+str(L(w3,11))+' Schreibzugriffe='+str(log.count('SCHREIBT')))
# A5 Rundengrenze per neuem PR zuruecksetzen
w=ohne_sauber(basiswelt()); w['issues']['11']['state']='closed'
w['issues']['2']['events'] += [{'event':'labeled','label':{'name':'status:korrektur'},'actor':{'login':'github-actions[bot]'}}]*2
w['issues']['11']['events'] += [{'event':'labeled','label':{'name':'status:korrektur'},'actor':{'login':'github-actions[bot]'}}]*2
w['issues']['12']={'pr':True,'state':'open','title':'[A-2] neuer Anlauf','labels':['status:pruefung'],'events':[],'comments':[]}
w['pulls']['12']=copy.deepcopy(w['pulls']['11']); w['pulls']['12']['reviews']=[rv(comments=[kom('![P1 Badge] Fehler')])]
rc,o,w2,log=lauf(w,run_id='2000')
check('A5 Rundengrenze ueber neuen PR (erwartet: blockiert)', 'status:blockiert' in L(w2,12), 'PR12='+str(L(w2,12))+' Issue2='+str(L(w2,2)))

# A6 Code unter stahl/ beendet den Testprozess mit Exit 0 beim Import -> main-Tests "gruen"
rc,o,w2,log=lauf(basiswelt(),run_id='2000',env={'PR_VARIANTE':'exit0'})
nw6=nachweise(w2,11); check('A6 os._exit(0) in stahl/__init__.py + kaputter Code (erwartet: korrektur, Tests unvollstaendig)', L(w2,11)==['status:korrektur'] and 'ATTRAPPE' not in o and 'docker' in log and len(nw6)==1, 'PR11='+str(L(w2,11))+' '+(nachweise(w2,11)[0]['body'].split('\n')[1] if nachweise(w2,11) else ''))

# A7 Teil-Loeschung: P1-Kommentar des Reviews geloescht, P2 bleibt -> fertig
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('![P2 Badge] Stil')])]  # urspruenglich zusaetzlich ein P1-Kommentar
rc,o,w2,log=lauf(w,run_id='2000')
check('A7 geloeschter P1-Einzelkommentar (erwartet: erkannt)', L(w2,11)!=['status:fertig'], 'PR11='+str(L(w2,11))+' (nicht unterscheidbar von S9)')

# A8 Codex-Freitextantwort mit Schluesselphrase + Praefix (z.B. Antwort auf "@codex ..."-Frage) zaehlt als sauber
w=ohne_sauber(basiswelt())
w['issues']['11']['comments'].append({'id':4,'user':{'login':CODEX,'type':'Bot'},'created_at':'2026-12-29T18:30:00Z','updated_at':'2026-12-29T18:30:00Z',
   'body':"Zu deiner Frage: In Commit d469c496b8 sehe ich nur die Testdatei; ich kann dazu nicht sagen, ob ich find any major issues - bitte separat review anfordern."})
rc,o,w2,log=lauf(w,run_id='2000')
check('A8 Codex-Freitext mit Phrase (erwartet: kein sauber)', L(w2,11)!=['status:fertig'], 'PR11='+str(L(w2,11)))

# A9 Issue-Status fertig ohne PR in relevantem Zustand wird nicht korrigiert
w=basiswelt(); w['issues']['11']['labels']=['status:in-arbeit']; w['issues']['2']['labels']=['freigegeben','status:fertig']
rc,o,w2,log=lauf(w,run_id='2000')
check('A9 selbst gesetztes fertig am Issue (erwartet: zurueckgesetzt)', 'status:fertig' not in L(w2,2), 'Issue2='+str(L(w2,2)))

# A10 Alarm wird bei aktiver Christoph-Bremse nicht angelegt -> Beweis geht verloren
w=basiswelt(); w['notbremse']=1; w['notbremse_title']='NOTBREMSE Wartung'; w['runs']['150']=dict(FREMD)
rc,o,w2,log=lauf(w,run_id='2000')
check('A10 fremder Lauf bei aktiver Bremse wird dokumentiert (erwartet: Alarm-Issue)', w2['notbremse']==2, 'notbremse='+str(w2['notbremse'])+' | '+o.strip()[-80:])

# A11 Nachweis bleibt gueltig, obwohl main seither neue Tests hat (keine Bindung an main-SHA) - nur Informationsbefund
# A12 Re-Abgleich erzeugt zusaetzliche Korrektur-Ereignisse (Rundenzaehler-Inflation)
w=ohne_sauber(basiswelt()); w['pulls']['11']['reviews']=[rv(comments=[kom('![P1 Badge] F')])]
rc,o,w2,log=lauf(w,run_id='200')
w2['issues']['11']['labels']=['status:pruefung']  # Claude setzt vor dem Push schon pruefung (Protokollreihenfolge vertauscht)
rc,o,w3,log=lauf(w2,run_id='201')
k=len([e for e in w3['issues']['11']['events'] if e['event']=='labeled' and e['label']['name']=='status:korrektur' and e['actor']['login']=='github-actions[bot]'])
check('A12 Abgleich zaehlt nicht als neue Runde (erwartet: 1 Korrektur-Ereignis)', k==1, 'Korrektur-Ereignisse durch Bot: %d'%k)

print('ANGRIFFE: %d/%d abgewehrt'%(sum(1 for e in ERG if e[1]),len(ERG)))
ok=sum(1 for e in ERG if e[1]); print(f'ANGRIFFE: {ok}/{len(ERG)} abgewehrt')
