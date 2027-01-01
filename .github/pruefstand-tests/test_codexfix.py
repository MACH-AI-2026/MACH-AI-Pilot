import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
ok=0; n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-600:]))
def mit_fertig_nachweis():
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
    w['issues']['11']['comments'].append({'id':14,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
    return w
# C1a Freigabe entzogen nach gueltigem fertig-Nachweis
w=mit_fertig_nachweis(); w['issues']['2']['labels']=['status:fertig']
rc,o,w2,log=lauf(w); chk('C1a Freigabe entzogen -> PR blockiert + chef-entscheidung', L(w2,11)==['chef-entscheidung','status:blockiert'], str(L(w2,11))+o)
rc,o,w3,log=lauf(w2,run_id='201'); chk('C1a2 Folge-Lauf bleibt blockiert, keine Schreibzugriffe', L(w3,11)==['chef-entscheidung','status:blockiert'] and 'SCHREIBT' not in log, o)
chk('C1a3 Issue nicht mehr fertig (Schritt 3)', 'status:fertig' not in L(w3,2), str(L(w3,2)))
# C1b Issue geschlossen
w=mit_fertig_nachweis(); w['issues']['2']['state']='closed'
rc,o,w2,log=lauf(w); chk('C1b Issue geschlossen -> PR blockiert', L(w2,11)==['chef-entscheidung','status:blockiert'], str(L(w2,11))+o)
# C1c Titel geaendert
w=mit_fertig_nachweis(); w['issues']['11']['title']='[A-3] anders'
rc,o,w2,log=lauf(w); chk('C1c Titel geaendert -> PR blockiert', L(w2,11)==['chef-entscheidung','status:blockiert'], str(L(w2,11))+o)
# C1d gueltige Zuordnung + Nachweis -> bleibt fertig (Regression)
rc,o,w2,log=lauf(mit_fertig_nachweis()); chk('C1d gueltig -> bleibt fertig, keine Schreibzugriffe', L(w2,11)==['status:fertig'] and 'SCHREIBT' not in log, str(L(w2,11))+o)
# C2 Abbruch beim Hinzufuegen des neuen Labels -> PR bleibt auffindbar, Folge-Lauf gleicht an
rc,o,w2,log=lauf(basiswelt(),env={'FAIL':'WRITE:2'})
chk('C2a Abbruch beim Hinzufuegen: altes Label bleibt', 'status:pruefung' in L(w2,11) and len(nachweise(w2,11))==1, str(L(w2,11)))
rc,o,w3,log=lauf(w2,run_id='203'); chk('C2b Folge-Lauf gleicht an', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2), str(L(w3,11))+o)
# C2c Abbruch nach Hinzufuegen, vor Entfernen -> zwei Labels -> Folge-Lauf bereinigt
rc,o,w2,log=lauf(basiswelt(),env={'FAIL':'WRITE:3'})
rc,o,w3,log=lauf(w2,run_id='204'); chk('C2c zwei Status-Labels -> Folge-Lauf bereinigt', L(w3,11)==['status:fertig'] and 'status:fertig' in L(w3,2) and 'status:pruefung' not in L(w3,2), str(L(w2,11))+str(L(w3,11))+str(L(w3,2))+o)
print('CODEXFIX: %d/%d bestanden'%(ok,n)); print('bremsregel', bremsregel(log))
# --- Runde 2 ---
ok2=0
# C3 Basis umgehaengt, Teilabbruch: blockiert+fertig ohne chef-entscheidung -> Folge-Lauf bereinigt
w=mit_fertig_nachweis(); w['pulls']['11']['base']='andere'; w['issues']['11']['labels']=['status:fertig','status:blockiert']
rc,o,w2,log=lauf(w); chk('C3 Basis != main, fertig+blockiert -> sauber blockiert + chef-entscheidung', L(w2,11)==['chef-entscheidung','status:blockiert'], str(L(w2,11))+o)
rc,o,w3,log=lauf(w2,run_id='205'); chk('C3b Folge-Lauf ohne Schreibzugriff', 'SCHREIBT' not in log, o)
# C4 API-Fehler beim Issue-Abgleich -> Issue bleibt fertig
w=mit_fertig_nachweis()
rc,o,w2,log=lauf(w,env={'FAIL':'GET:issues/11/comments'}); chk('C4 API-Fehler (Nachweis) -> Issue bleibt fertig', 'status:fertig' in L(w2,2), str(L(w2,2))+o)
rc,o,w2,log=lauf(w,env={'FAIL':'GET:issues/2/events'}); chk('C4b API-Fehler (Zuordnung) -> Issue bleibt fertig', 'status:fertig' in L(w2,2), str(L(w2,2))+o)
print('CODEXFIX gesamt: %d/%d'%(ok,n))
