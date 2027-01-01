# Pruefstand V4.1: Schreibfehler machen den Lauf rot; Nachweis-Fehler bricht den Lauf nicht ab
import sys, os; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from attrappe import *
ok=0;n=0
def chk(name,c,info=''):
    global ok,n; n+=1; ok+=bool(c); print(('OK   ' if c else 'FEHLER ')+name+('' if c else ' | '+info[-500:]))
rc,o,w2,log=lauf(basiswelt())
chk('V1 Normallauf -> Exit 0', rc==0 and L(w2,11)==['status:fertig'], str(rc)+o)
rc,o,w2,log=lauf(basiswelt(),env={'TOKEN_RECHTE':'issues:write,pull-requests:read,contents:read,actions:read'})
chk('V2 fehlende PR-Schreibrechte -> Exit 1 (rot) + Warnung', rc==1 and '::error::' in o and '::warning::Schreibzugriff fehlgeschlagen' in o, str(rc)+o)
chk('V3 ... kein Prüftext/Body im Warnhinweis', 'Pruefstand** fuer' not in ''.join(z for z in o.splitlines() if z.startswith('::warning::')), o)
# Nachweis-Kommentar schlaegt fehl (1. Schreibzugriff) -> continue, Schritt 3 laeuft weiter, Exit 1
w=basiswelt(); w['issues']['2']['labels']=['freigegeben','status:fertig']
rc,o,w2,log=lauf(w,env={'FAIL':'WRITE:1'})
chk('V4 Fehler beim Nachweis -> Lauf laeuft weiter (Schritt 3 erreicht) und endet rot', rc==1 and 'Nachweis fuer PR #11 nicht geschrieben' in o and 'status:pruefung' in L(w2,2), str(rc)+str(L(w2,2))+o)
rc,o,w2,log=lauf(basiswelt(),env={'BREMSE_ANTWORT':'leer'})
chk('V5 Notbremse nicht pruefbar -> Exit 0, nichts geschrieben', rc==0 and 'SCHREIBT' not in log, str(rc)+o)
print('V41: %d/%d'%(ok,n))
