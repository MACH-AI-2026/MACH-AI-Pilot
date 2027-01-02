"""Gewicht von Hohlprofilen (Dichte Baustahl 7,85 kg/dm³). Alle Maße in Millimetern."""
from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

_DICHTE_KG_PRO_MM3 = Decimal("7.85e-6")


def rechteckrohr_kg(breite_mm: float, hoehe_mm: float, wand_mm: float, laenge_mm: float) -> float:
    """Gewicht eines Rechteck- oder Quadratrohrs in kg, kaufmännisch auf 3 Nachkommastellen.

    Vereinfachung: scharfe Ecken, Eckradien werden nicht berücksichtigt.
    Querschnitt = b·h − (b−2t)·(h−2t).
    """
    for wert in (breite_mm, hoehe_mm, wand_mm, laenge_mm):
        if not math.isfinite(wert) or wert <= 0:
            raise ValueError("Maße müssen endliche Zahlen größer als 0 sein")
    breite, hoehe, wand, laenge = (
        Decimal(str(wert)) for wert in (breite_mm, hoehe_mm, wand_mm, laenge_mm)
    )
    if 2 * wand >= min(breite, hoehe):
        raise ValueError("Wanddicke muss kleiner als die halbe kleinere Seite sein")
    flaeche_mm2 = breite * hoehe - (breite - 2 * wand) * (hoehe - 2 * wand)
    try:
        gewicht = (flaeche_mm2 * laenge * _DICHTE_KG_PRO_MM3).quantize(
            Decimal("0.001"), rounding=ROUND_HALF_UP
        )
    except InvalidOperation:
        raise ValueError("Maße sind zu groß") from None
    return float(gewicht)
