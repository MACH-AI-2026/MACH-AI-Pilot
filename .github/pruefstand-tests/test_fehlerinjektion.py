# Systematische Fehlerinjektion: JEDER lesende API-Aufruf wird einzeln zum Scheitern gebracht.
# Anforderung: Ein fehlgeschlagener Aufruf darf NIE zu einer positiven Pruefung fuehren
# (kein neuer fertig-Nachweis, kein status:fertig an PR/Issue), wenn der Aufruf vor dem Nachweis lag.
import sys, re; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
def lese_pfade(log):
    pf=[]
    for z in log.splitlines():
        if z.startswith('gh api ') and not z.startswith('gh api -X'):
            p=z.split()[2]
            if p not in pf: pf.append(p)
    return pf
def vor_nachweis(log, muster):
    """True, wenn der fehlgeschlagene Aufruf vor dem ersten Nachweis-Schreiben im Baseline-Log liegt."""
    zl=log.splitlines()
    i_f=next((i for i,z in enumerate(zl) if z.startswith('gh api ') and not z.startswith('gh api -X') and muster in z.split()[2]), None)
    i_n=next((i for i,z in enumerate(zl) if z.startswith('SCHREIBT: POST repos/o/r/issues/11/comments')), len(zl))
    return i_f is not None and i_f < i_n
ok=0; n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c)
    if not c: print('FEHLER '+name+' | '+info[-400:])
def welt_fertig_moeglich():
    return basiswelt()   # Normalfall: Tests gruen, Codex sauber -> waere fertig
def welt_nachweis_vorhanden():
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
    w['issues']['11']['comments'].append({'id':14,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
    return w
for art,welt in (('Erstpruefung',welt_fertig_moeglich),('Wiederherstellung',welt_nachweis_vorhanden)):
    rc,o,wb,logb=lauf(welt())
    basis_fertig = L(wb,11)==['status:fertig']
    print('%s: Baseline fertig=%s, %d lesende Aufrufe' % (art, basis_fertig, len(lese_pfade(logb))))
    for p in lese_pfade(logb):
        muster=re.sub(r'created=%3E%3D[^&]*','created=',p).split('created=')[0] if 'created=' in p else p  # Zeitstempel ist pro Lauf verschieden
        rc,o,w2,log=lauf(welt(),env={'FAIL':'GET:'+muster})
        neue_fertig=[c for c in nachweise(w2,11) if 'neu=status:fertig' in c['body'] and c.get('id')!=14]
        if art=='Erstpruefung':
            if vor_nachweis(logb, muster):
                chk(art+' Lesefehler '+p+' -> kein fertig', not neue_fertig and 'status:fertig' not in L(w2,11) and 'status:fertig' not in L(w2,2), str(L(w2,11))+str(L(w2,2))+o)
        else:
            # vorhandener fertig-Nachweis: bei Lesefehler darf der Zustand nicht "neu bestaetigt" werden -> keine neuen Nachweise,
            # und kein Statuswechsel zu fertig (er ist schon fertig; erlaubt ist unveraendert oder zurueck auf pruefung)
            chk(art+' Lesefehler '+p+' -> kein neuer fertig-Nachweis', not neue_fertig, o)
        chk(art+' Lesefehler '+p+' -> Bremsregel', bremsregel(log))
print('FEHLERINJEKTION: %d/%d'%(ok,n))
