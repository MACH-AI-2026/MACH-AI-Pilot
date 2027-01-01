# Korrekturrunde 01.01.2027 (2): juengste Codex-Zusammenfassung massgeblich, auch ueber mehrere API-Seiten
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
ok=0;n=0;alle=[True]
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-500:]))
def L2(*a,**k):
    r=lauf(*a,**k)
    if not bremsregel(r[3]): alle[0]=False
    return r
def fertig_welt():
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
    w['issues']['11']['comments'].append({'id':14,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
    return w
def zus(w, cid, created, updated, status, offen=False, vorne=False):
    c={'id':cid,'user':{'login':CODEX,'type':'Bot'},'created_at':created,'updated_at':updated,'body':ZUSAMMENFASSUNG(SHA,status=status,offen=offen)}
    if vorne: w['issues']['11']['comments'].insert(0,c)
    else: w['issues']['11']['comments'].append(c)
    return w
for seiten in ('0','1','2'):
    env={'SEITEN':seiten}; t=' [Seiten=%s]'%seiten
    # H1 alt completed (Basis-Zusammenfassung) + neuer laufend
    w=zus(fertig_welt(),20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','in_progress')
    rc,o,w2,log=L2(w,env=env); chk('H1 alt completed + neu laufend -> Nachweis nicht uebernommen'+t, L(w2,11)==['status:pruefung'] and len(nachweise(w2,11))==1, str(L(w2,11))+o)
    # H2 Erstbewertung ohne Nachweis
    w=zus(basiswelt(),20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','in_progress')
    rc,o,w2,log=L2(w,env=env); chk('H2 Erstbewertung: alt completed + neu laufend -> warten, kein Nachweis'+t, L(w2,11)==['status:pruefung'] and len(nachweise(w2,11))==0, str(L(w2,11))+o)
    # H3 beide completed -> bleibt fertig
    w=zus(fertig_welt(),20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','completed')
    rc,o,w2,log=L2(w,env=env); chk('H3 beide completed -> bleibt fertig, kein Schreiben'+t, L(w2,11)==['status:fertig'] and 'SCHREIBT' not in log, str(L(w2,11))+o)
    # H4 Reihenfolge in der Liste != zeitliche Reihenfolge: frueher angelegte Zusammenfassung wurde SPAETER (laufend) aktualisiert
    w=fertig_welt(); w['issues']['11']['comments'][1]['updated_at']='2026-12-30T11:00:00Z'; w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,status='in_progress')
    w=zus(w,20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','completed')   # spaeter angelegt, aber aelter aktualisiert
    rc,o,w2,log=L2(w,env=env); chk('H4 juengste nach updated_at (nicht Listenposition) ist laufend -> nicht fertig'+t, L(w2,11)==['status:pruefung'], str(L(w2,11))+o)
    # H5 umgekehrt: laufende ist die aeltere Aktualisierung, juengste ist completed -> fertig bleibt
    w=fertig_welt(); w['issues']['11']['comments'][1]['updated_at']='2026-12-30T10:00:00Z'; w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,status='in_progress')
    w=zus(w,20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','completed')
    rc,o,w2,log=L2(w,env=env); chk('H5 juengste ist completed, aeltere laufend -> bleibt fertig'+t, L(w2,11)==['status:fertig'] and 'SCHREIBT' not in log, str(L(w2,11))+o)
    # H6 offene Befunde in einer aelteren Zusammenfassung zaehlen weiter (fail-closed)
    w=fertig_welt(); w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,offen=True)
    w=zus(w,20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','completed')
    rc,o,w2,log=L2(w,env=env); chk('H6 aeltere mit offenen Befunden -> korrektur (fail-closed)'+t, L(w2,11)==['status:korrektur'], str(L(w2,11))+o)
    # H7 Zusammenfassung fuer anderen Commit (juenger, laufend) beeinflusst diesen Head nicht
    w=fertig_welt(); c={'id':21,'user':{'login':CODEX,'type':'Bot'},'created_at':'2026-12-30T10:30:00Z','updated_at':'2026-12-30T11:31:00Z','body':ZUSAMMENFASSUNG('f'*40,status='in_progress')}
    w['issues']['11']['comments'].append(c)
    rc,o,w2,log=L2(w,env=env); chk('H7 laufende Zusammenfassung zu anderem Commit ignoriert -> bleibt fertig'+t, L(w2,11)==['status:fertig'] and 'SCHREIBT' not in log, str(L(w2,11))+o)
# H8 Lesefehler -> unveraendert
w=zus(fertig_welt(),20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','in_progress')
rc,o,w2,log=L2(w,env={'FAIL':'GET:issues/11/comments'}); chk('H8 Lesefehler -> unveraendert', 'SCHREIBT' not in log and L(w2,11)==['status:fertig'], o)
# H9 Folgelauf nach Abschluss der neuen Pruefung (completed, sauber) -> neuer fertig-Nachweis, Issue fertig
w=zus(fertig_welt(),20,'2026-12-30T10:30:00Z','2026-12-30T10:31:00Z','in_progress')
rc,o,w2,log=L2(w); w2['issues']['11']['comments'][-1]['body']=ZUSAMMENFASSUNG(SHA,status='completed'); w2['issues']['11']['comments'][-1]['updated_at']='2026-12-30T12:30:00Z'
rc,o,w3,log=L2(w2,run_id='201'); chk('H9 nach Abschluss der Neupruefung -> wieder fertig (PR+Issue)', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2), str(L(w3,11))+str(L(w3,2))+o)
print('Bremsregel in allen Laeufen:', 'OK' if alle[0] else 'VERLETZT')
print('KORREKTUR4: %d/%d bestanden'%(ok,n))
