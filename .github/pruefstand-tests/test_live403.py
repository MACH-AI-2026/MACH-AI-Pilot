# Nachstellung Live-Lauf 53160093202 (Chef schliesst SICHERHEITSALARM, PR 11 + Issue 2 fertig aus V2, kein V4-Nachweis)
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
ok=0;n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-600:]))
def v2_welt():
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig','pruefstand-wecken']
    w['issues']['11']['comments'].append({'id':15,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-29T22:06:39Z','updated_at':'2026-12-29T22:06:39Z','body':'<!-- mach-ai:pruefstand sha=%s neu=status:fertig -->\n**Pruefstand** (V2)'%SHA})
    return w
rc,o,w2,log=lauf(v2_welt(),event='issues')
h403=[z for z in log.splitlines() if z.startswith('HTTP403')]
print('  403-Aufrufe:', h403)
pr_w=(not RECHTE) or ('pull-requests:write' in RECHTE)
chk('L1 403 genau dann, wenn pull-requests nicht write (live: 403)', (len(h403)>0)==(not pr_w), str(h403))
chk('L2 Endzustand: PR 11 und Issue 2 konsistent fertig mit V4-Nachweis', L(w2,11)==['status:fertig'] and 'status:fertig' in L(w2,2) and len(nachweise(w2,11))==1, str(L(w2,11))+str(L(w2,2))+o)
chk('L3 Weck-Label entfernt', 'pruefstand-wecken' not in L(w2,2))
chk('L4 Bremsregel', bremsregel(log))
print('LIVE403: %d/%d'%(ok,n))
