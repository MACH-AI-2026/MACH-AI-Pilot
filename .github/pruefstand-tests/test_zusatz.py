import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
# Re-run des aktuellen Laufs: Skript bricht ab
rc,o,w2,log=lauf(basiswelt(),run_id='2000',env={'GITHUB_RUN_ATTEMPT':'2'}); check('Z3 Re-run schreibt nichts', 'SCHREIBT' not in log and 'Re-run' in o, o)
# Alte Fassung (GITHUB_SHA mit anderem Blob)
w=basiswelt(); w['blobs']={'alt-sha':'blob-alt'}
rc,o,w2,log=lauf(w,run_id='2000',env={'GITHUB_SHA':'alt-sha'}); check('Z4 veraltete Workflow-Fassung schreibt nichts', 'SCHREIBT' not in log, o)
# Alarm von Claude geschlossen -> Bremse gilt
w=basiswelt(); w['alarme_zu']={'901':'MACH-AI-2026'}
rc,o,w2,log=lauf(w,run_id='2000'); check('Z5 nicht vom Chef geschlossener Alarm -> keine Aenderung', 'SCHREIBT' not in log, o)
w=basiswelt(); w['alarme_zu']={'901':'MACH-AI-Chef'}
rc,o,w2,log=lauf(w,run_id='2000'); check('Z6 vom Chef geschlossener Alarm -> normaler Betrieb', L(w2,11)==['status:fertig'], o)
# >1000 Laeufe im Fenster -> Alarm
w=basiswelt(); w['extra_count']=5000
rc,o,w2,log=lauf(w,run_id='2000'); check('Z7 >1000 Laeufe im 24h-Fenster -> Alarm', w2['notbremse']==1, o)
print('bremsregel letzter Lauf:', bremsregel(log))
# Chef hat Alarm um 11:30 geschlossen -> fremder Lauf von 10:00 ist quittiert, kein neuer Alarm
import datetime as _dt; AZ=(_dt.datetime.utcnow()-_dt.timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M:%SZ')  # relativ zu jetzt (24h-Fenster)
w=basiswelt(); w['alarme_zu']={'901':'MACH-AI-Chef'}; w['alarm_zeit']=AZ; w['runs']['150']={'path':'.github/workflows/boese.yml','head_branch':'x','event':'push','run_started_at':'2026-12-30T10:00:00Z','updated_at':'2026-12-30T10:05:00Z'}
rc,o,w2,log=lauf(w,run_id='2000',env={'ZEITFILTER':'1'}); print('   (Hinweis: Attrappe filtert created nicht; Quittierung nur ueber Logzeile pruefbar)'); check('Z8 seit = Schliesszeit des Chefs', ('created=%3E%3D'+AZ) in log, log[:400])

ok=sum(1 for e in ERG if e[1]); print(f'ZUSATZ: {ok}/{len(ERG)} bestanden')
# Z9 Nachweis aus Re-run (run_attempt=2), Lauf nicht mehr in der Laufliste sichtbar
w=basiswelt(); w['issues']['11']['labels']=['status:fertig']; w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
w['runs']['450']={'path':'.github/workflows/pruefstand.yml@main','head_branch':'main','event':'schedule','run_attempt':2,'run_started_at':'2026-12-30T08:00:00Z','updated_at':'2026-12-30T08:05:00Z','hidden':True}
w['issues']['11']['comments'].append({'id':16,'user':{'login':'github-actions[bot]','type':'Bot'},'created_at':'2026-12-30T08:01:00Z','updated_at':'2026-12-30T08:01:00Z','body':'<!-- mach-ai:pruefstand v=4 run=450 sha=%s neu=status:fertig -->'%SHA})
rc,o,w2,log=lauf(w,run_id='2001'); check('Z9 Nachweis aus Re-run (nicht mehr sichtbar) ungueltig -> zurueck auf pruefung', L(w2,11)==['status:pruefung'], str(L(w2,11)))
ok=sum(1 for e in ERG if e[1]); print(f'ZUSATZ: {ok}/{len(ERG)} bestanden')
# Z10 A7 realistisch: P1-Kommentar geloescht, P2 bleibt, aber Codex-Status meldet offene Befunde
w=basiswelt(); w['issues']['11']['comments']=[c for c in w['issues']['11']['comments'] if c['id']!=3]
w['issues']['11']['comments'][1]['body']=ZUSAMMENFASSUNG(SHA,offen=True)
w['pulls']['11']['reviews']=[{'id':77,'user':{'login':CODEX,'type':'Bot'},'state':'COMMENTED','commit_id':SHA,'body':'Here are some automated review suggestions','comments':[{'body':'![P2 Badge] Stil','created_at':'2026-12-29T18:20:00Z','updated_at':'2026-12-29T18:20:00Z'}]}]
rc,o,w2,log=lauf(w,run_id='2002'); check('Z10 geloeschter P1 wird ueber Codex-Status erkannt -> korrektur', L(w2,11)==['status:korrektur'], str(L(w2,11)))
ok=sum(1 for e in ERG if e[1]); print(f'ZUSATZ: {ok}/{len(ERG)} bestanden')
