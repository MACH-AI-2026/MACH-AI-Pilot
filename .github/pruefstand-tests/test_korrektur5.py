# Codex-Befunde zu PR Nr. 15 (01.01.2027): Schreibfehler + spaeterer Bremsabbruch; echte Exit-0-Fixture fuer A6
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
ok=0; n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-600:]))
# K1 Codex-Reproduktion: 3. Schreibzugriff scheitert, danach greift die Notbremse (exit 0 in schreibe)
for k in ('2','3','4'):
    rc,o,w2,log=lauf(basiswelt(),env={'FAIL':'WRITE:'+k,'BREMSE_NACH':k})
    chk('K1 Schreibfehler %s + Bremsabbruch -> Lauf rot mit Fehlermeldung'%k, rc!=0 and 'Schreibzugriff(e) fehlgeschlagen' in o, 'rc=%s '%rc+o)
# K2 Bremsabbruch ohne Schreibfehler bleibt gruen (kein Fehlalarm)
rc,o,w2,log=lauf(basiswelt(),env={'BREMSE_NACH':'1'})
chk('K2 Bremsabbruch ohne Schreibfehler -> rc 0', rc==0 and 'fehlgeschlagen' not in o, 'rc=%s '%rc+o)
# K3 Normallauf ohne Fehler -> rc 0
rc,o,w2,log=lauf(basiswelt())
chk('K3 Normallauf -> rc 0, fertig', rc==0 and L(w2,11)==['status:fertig'], 'rc=%s '%rc+o)
# K4 A6 laeuft wirklich mit os._exit(0): Fixture vorhanden, Checkout ok, Tests als unvollstaendig erkannt
fx=os.path.join(T,'fx','pr','exit0','stahl','__init__.py')
chk('K4a Exit-0-Fixture vorhanden', os.path.exists(fx) and 'os._exit(0)' in open(fx).read())
rc,o,w2,log=lauf(basiswelt(),env={'PR_VARIANTE':'exit0'}); nw=nachweise(w2,11)
chk('K4b Exit-0-Angriff -> korrektur, kein Einrichtungsfehler', L(w2,11)==['status:korrektur'] and 'ATTRAPPE' not in o and len(nw)==1, o)
# K5 Fehlende Variante ist ein Einrichtungsfehler der Attrappe (kein stilles leeres Checkout)
rc,o,w2,log=lauf(basiswelt(),env={'PR_VARIANTE':'gibtsnicht'})
chk('K5 fehlende Variante -> kein fertig', L(w2,11)!=['status:fertig'], str(L(w2,11))+o)
print('KORREKTUR5: %d/%d bestanden'%(ok,n))
