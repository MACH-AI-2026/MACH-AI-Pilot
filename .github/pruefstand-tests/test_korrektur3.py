# Freigegebener Korrekturauftrag 01.01.2027: Nachweis vs. spaeterer Codex-Befund; gemergter PR
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
import attrappe as _h
_alle=[True]
_orig=lauf
def lauf(*a,**k):
    r=_orig(*a,**k)
    if not bremsregel(r[3]): _alle[0]=False
    return r
ok=0; n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-700:]))
def fertig_welt():
    w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['2']['labels']=['freigegeben','status:fertig']
    w['issues']['11']['comments'].append({'id':14,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T09:00:30Z','updated_at':'2026-12-30T09:00:30Z','body':'<!-- mach-ai:pruefstand v=4 run=100 sha=%s neu=status:fertig -->'%SHA})
    return w
def p1_review(w, rid=88):
    w['pulls']['11']['reviews'].append({'id':rid,'user':{'login':CODEX,'type':'Bot'},'state':'COMMENTED','commit_id':SHA,'body':'Here are some automated review suggestions',
        'comments':[{'body':'![P1 Badge](x) Fehler','created_at':'2026-12-30T10:00:00Z','updated_at':'2026-12-30T10:00:00Z'}]})
    w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA, offen=True)
def korr(w): return len([e for e in w['issues']['11']['events'] if e['event']=='labeled' and e['label']['name']=='status:korrektur' and e['actor']['login']=='github-actions[bot]'])

# --- F1: gueltiger fertig-Nachweis + spaeterer P1 zum selben Head ---
w=fertig_welt(); p1_review(w)
rc,o,w2,log=lauf(w)
chk('F1a fertig-Nachweis + spaeterer P1 -> korrektur (PR)', L(w2,11)==['status:korrektur'], str(L(w2,11))+o)
chk('F1b ... Issue ebenfalls korrektur', 'status:korrektur' in L(w2,2) and 'status:fertig' not in L(w2,2), str(L(w2,2)))
chk('F1c alter Nachweis unveraendert erhalten, neuer korrektur-Nachweis', len(nachweise(w2,11))==2 and nachweise(w2,11)[0]['body'].endswith('neu=status:fertig -->') and 'neu=status:korrektur' in nachweise(w2,11)[1]['body'], str([c['body'][:90] for c in nachweise(w2,11)]))
chk('F1d genau 1 Korrektur-Runde', korr(w2)==1, str(korr(w2)))
chk('F1e Bremsregel', bremsregel(log))
rc,o,w3,log=lauf(w2,run_id='201')
chk('F1f Wiederholung: keine Schreibzugriffe, keine zweite Runde', 'SCHREIBT' not in log and korr(w3)==1, o+str(korr(w3)))
# F1g Abbruch nach korrektur-Nachweis (vor Labels) -> Folgelauf gleicht an, 1 Runde
w=fertig_welt(); p1_review(w)
rc,o,w2,log=lauf(w,env={'FAIL':'WRITE:4'})   # 1,2 = PR/Issue auf pruefung; 3 = Nachweis; 4 = Label
rc,o,w3,log=lauf(w2,run_id='202')
chk('F1g Abbruch nach Nachweis -> Folgelauf korrektur, genau 1 Runde', L(w3,11)==['status:korrektur'] and korr(w3)==1 and len(nachweise(w3,11))==2, str(L(w2,11))+str(L(w3,11))+str(korr(w3))+o)
# F1h Rundengrenze: 2 Runden schon vorhanden -> blockiert
w=fertig_welt(); p1_review(w)
for _ in range(2): w['issues']['2']['events'].append({'event':'labeled','label':{'name':'status:korrektur'},'actor':{'login':'github-actions[bot]'}})
rc,o,w2,log=lauf(w)
chk('F1h Rundengrenze -> blockiert + chef-entscheidung', L(w2,11)==['chef-entscheidung','status:blockiert'], str(L(w2,11))+o)
# --- F2: spaetere laufende Pruefung zum selben Head ---
w=fertig_welt(); w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA, status='in_progress')
rc,o,w2,log=lauf(w)
chk('F2a laufende Codex-Pruefung -> nicht fertig, zurueck auf pruefung', L(w2,11)==['status:pruefung'] and 'status:fertig' not in L(w2,2), str(L(w2,11))+str(L(w2,2))+o)
chk('F2b kein neuer Nachweis (warten)', len(nachweise(w2,11))==1, str(len(nachweise(w2,11))))
# F2c widerspruechlich: Quittung sauber, Status meldet offene Befunde
w=fertig_welt(); w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA, offen=True)
rc,o,w2,log=lauf(w)
chk('F2c widerspruechliche Lage (Quittung sauber, Status offen) -> korrektur', L(w2,11)==['status:korrektur'], str(L(w2,11))+o)
# F2d CHANGES_REQUESTED spaeter
w=fertig_welt(); w['pulls']['11']['reviews'].append({'id':89,'user':{'login':CODEX,'type':'Bot'},'state':'CHANGES_REQUESTED','commit_id':SHA,'body':'x','comments':[{'body':'y','created_at':'a','updated_at':'a'}]})
rc,o,w2,log=lauf(w)
chk('F2d spaeter CHANGES_REQUESTED -> korrektur', L(w2,11)==['status:korrektur'], str(L(w2,11))+o)
# F2e API-Fehler bei Reviews -> unveraendert
w=fertig_welt(); p1_review(w)
rc,o,w2,log=lauf(w,env={'FAIL':'GET:pulls/11/reviews'})
chk('F2e API-Fehler Reviews -> PR und Issue unveraendert', 'SCHREIBT' not in log and L(w2,11)==['status:fertig'], str(L(w2,11))+o)
# F2f Regression: gueltiger Nachweis + Lage weiterhin sauber -> nur Abgleich, kein Docker, keine Schreibzugriffe
rc,o,w2,log=lauf(fertig_welt())
chk('F2f sauber bleibt fertig ohne Neupruefung', L(w2,11)==['status:fertig'] and 'SCHREIBT' not in log and 'docker' not in log, o)
# F2g Regression: gueltiger Nachweis, Labels veraltet -> Abgleich auf fertig
w=fertig_welt(); w['issues']['11']['labels']=['status:pruefung']; w['issues']['2']['labels']=['freigegeben','status:pruefung']
rc,o,w2,log=lauf(w)
chk('F2g Abgleich nach Teilabbruch weiterhin ohne Neupruefung', L(w2,11)==['status:fertig'] and 'status:fertig' in L(w2,2) and 'docker' not in log, str(L(w2,11))+o)

# --- G: gemergter PR mit offenem Issue ---
def gemergt(w, von='MACH-AI-Chef'):
    w['issues']['11']['state']='closed'; w['pulls']['11']['merged']=True; w['pulls']['11']['merged_by']=von; return w
rc,o,w2,log=lauf(gemergt(fertig_welt()))
chk('G1 gemergter, fertig gepruefter PR -> Issue bleibt fertig', 'status:fertig' in L(w2,2) and 'SCHREIBT' not in log, str(L(w2,2))+o)
w=fertig_welt(); w['issues']['11']['state']='closed'
rc,o,w2,log=lauf(w)
chk('G2 geschlossen ohne Merge -> Issue zurueck auf pruefung', 'status:pruefung' in L(w2,2) and 'status:fertig' not in L(w2,2), str(L(w2,2))+o)
rc,o,w2,log=lauf(gemergt(fertig_welt()),env={'FAIL':'GET:state=closed'})
chk('G3 Lesefehler geschlossene PRs -> Issue unveraendert', 'status:fertig' in L(w2,2) and 'SCHREIBT' not in log, str(L(w2,2))+o)
rc,o,w2,log=lauf(gemergt(fertig_welt()),env={'FAIL':'GET:pulls/11?'})
rc2,o2,w2b,log2=lauf(gemergt(fertig_welt()),env={'FAIL':'GET:issues/11/comments'})
chk('G4 Lesefehler Nachweis des gemergten PR -> Issue unveraendert', 'status:fertig' in L(w2b,2) and 'SCHREIBT' not in log2, str(L(w2b,2))+o2)
rc,o,w2,log=lauf(gemergt(fertig_welt(), von='MACH-AI-2026'))
chk('G5 nicht vom Chef gemergt -> kein gueltiger Abschluss (zurueck auf pruefung)', 'status:pruefung' in L(w2,2), str(L(w2,2))+o)
w=gemergt(fertig_welt()); w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=14]
rc,o,w2,log=lauf(w)
chk('G6 gemergt ohne gueltigen Nachweis -> zurueck auf pruefung', 'status:pruefung' in L(w2,2), str(L(w2,2))+o)
w=gemergt(fertig_welt()); w['issues']['2']['labels']=['status:fertig']
rc,o,w2,log=lauf(w)
chk('G7 gemergt, aber Freigabe entzogen -> zurueck auf pruefung', 'status:pruefung' in L(w2,2), str(L(w2,2))+o)
chk('G8 Issue wird nie geschlossen', all(w2['issues'][k]['state']=='open' for k in ('2','3')))
print('Bremsregel in allen Laeufen:', 'OK' if _alle[0] else 'VERLETZT')
print('KORREKTUR3: %d/%d bestanden'%(ok,n))
