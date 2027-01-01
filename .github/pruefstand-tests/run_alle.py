"""Fuehrt alle Pruefstand-Reihen aus und vergleicht mit den erwarteten Ergebnissen.

Aufruf (im Repo-Stamm): python3 .github/pruefstand-tests/run_alle.py
Erwartet wird Python 3.10+ und bash; kein Netz, kein GitHub-Zugang, keine Fremdpakete.
Bekannte, dokumentierte Luecken: Angriffe A7 (teilweise geloeschte Codex-Kommentare) und A12 (strenge Rundenzaehlung).
"""
import os, re, subprocess, sys

HIER = os.path.dirname(os.path.abspath(__file__))
# Reihe -> (Muster der Ergebniszeile, erwartetes Ergebnis "bestanden/gesamt")
REIHEN = [
    ('test_szenarien.py', r'ERGEBNIS: (\d+)/(\d+)', None),
    ('test_angriffe.py', r'ANGRIFFE: (\d+)/(\d+)', 2),          # A7 und A12 bekannt
    ('test_zusatz.py', r'ZUSATZ: (\d+)/(\d+)', None),
    ('test_codexfix.py', r'CODEXFIX gesamt: (\d+)/(\d+)', None),
    ('test_korrektur3.py', r'KORREKTUR3: (\d+)/(\d+)', None),
    ('test_korrektur4.py', r'KORREKTUR4: (\d+)/(\d+)', None),
    ('test_korrektur5.py', r'KORREKTUR5: (\d+)/(\d+)', None),
    ('test_live403.py', r'LIVE403: (\d+)/(\d+)', None),
    ('test_v41.py', r'V41: (\d+)/(\d+)', None),
    ('test_fehlerinjektion.py', r'FEHLERINJEKTION: (\d+)/(\d+)', None),
    ('schreibfehler_sweep.py', r'SCHREIBFEHLER: (\d+)/(\d+)', None),
]


def main():
    gesamt_ok = True
    for datei, muster, erlaubte_fehler in REIHEN:
        r = subprocess.run([sys.executable, os.path.join(HIER, datei)], capture_output=True, text=True)
        treffer = re.findall(muster, r.stdout)
        if not treffer:
            print('FEHLER  %-26s keine Ergebniszeile (rc=%d)\n%s' % (datei, r.returncode, (r.stdout + r.stderr)[-800:]))
            gesamt_ok = False; continue
        ok, n = map(int, treffer[-1])
        erwartet_ok = n - (erlaubte_fehler or 0)
        bremse = 'VERLETZT' not in r.stdout and '!! Bremsregel verletzt' not in r.stdout
        gut = ok >= erwartet_ok and bremse
        gesamt_ok &= gut
        print('%s  %-26s %d/%d%s%s' % ('OK    ' if gut else 'FEHLER', datei, ok, n,
              ' (bekannt: %d)' % erlaubte_fehler if erlaubte_fehler else '', '' if bremse else ' BREMSREGEL VERLETZT'))
    print('GESAMT:', 'bestanden' if gesamt_ok else 'NICHT bestanden')
    return 0 if gesamt_ok else 1


if __name__ == '__main__':
    sys.exit(main())
