import sys,os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Schreibfehler-Sweep: jeder einzelne Schreibzugriff scheitert -> Lauf rot, nie fertig ohne Nachweis, Folgelauf gleicht an
from attrappe import *
fehler=[]; n_ok=0
def welten():
    yield 'sauber', basiswelt()
    w=basiswelt(); w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
    w['pulls']['11']['reviews']=[{'id':77,'user':{'login':CODEX,'type':'Bot'},'state':'COMMENTED','commit_id':SHA,'body':'x','comments':[{'body':'![P1 Badge] F','created_at':'2026-12-29T18:20:00Z','updated_at':'2026-12-29T18:20:00Z'}]}]
    yield 'p1', w
    w=basiswelt(); w['issues']['2']['labels'].append('pruefstand-wecken'); yield 'wecken', w
    w=basiswelt(); w['runs']['150']={'path':'.github/workflows/boese.yml','head_branch':'x','event':'push','run_started_at':'2026-12-30T10:00:00Z','updated_at':'2026-12-30T10:05:00Z'}; yield 'alarm', w
import copy
for name,w0 in welten():
    rc,o,wref,log=lauf(copy.deepcopy(w0)); anz=log.count('SCHREIBT')+log.count('HTTP403')
    for k in range(1,anz+1):
        rc,o,w1,log=lauf(copy.deepcopy(w0),env={'FAIL':'WRITE:%d'%k})
        # 1) Lauf muss rot sein (ausser Alarm-Pfad, dort exit 0 nach Alarm moeglich)
        rot = rc!=0
        # 2) kein fertig ohne gueltigen Nachweis
        fertig_ohne = ('status:fertig' in L(w1,11) and not any('neu=status:fertig' in c['body'] for c in nachweise(w1,11)))
        # 3) Folgelauf gleicht an wie Referenz
        w1.pop('writes_seen',None)
        rc2,o2,w2,log2=lauf(w1,run_id='201')
        gleich = L(w2,11)==L(wref,11) and sorted(L(w2,2))==sorted(L(wref,2))
        ok = rot and not fertig_ohne and gleich and bremsregel(log) and bremsregel(log2)
        n_ok+=ok
        if not ok: fehler.append((name,k,rc,rot,fertig_ohne,L(w1,11),L(w2,11),L(wref,11)))
print('SCHREIBFEHLER-SWEEP: %d ok, %d Abweichungen'%(n_ok,len(fehler)))
for f in fehler: print('  ',f)
print('SCHREIBFEHLER: %d/%d bestanden'%(n_ok,n_ok+len(fehler)))
