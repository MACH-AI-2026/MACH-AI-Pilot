"""Gewicht von Stahlprofilen (Dichte Baustahl 7,85 kg/dm³). Alle Maße in Millimetern."""
from __future__ import annotations

import math

DICHTE_KG_PRO_MM3 = 7.85e-6


def flachstahl_kg(breite_mm: float, dicke_mm: float, laenge_mm: float) -> float:
    """Gewicht eines Flachstahls in kg, auf 3 Nachkommastellen gerundet."""
    for wert in (breite_mm, dicke_mm, laenge_mm):
        if wert <= 0:
            raise ValueError("Maße müssen größer als 0 sein")
    return round(breite_mm * dicke_mm * laenge_mm * DICHTE_KG_PRO_MM3, 3)


def rundstahl_kg(durchmesser_mm: float, laenge_mm: float) -> float:
    """Gewicht eines Rundstahls in kg, auf 3 Nachkommastellen gerundet."""
    for wert in (durchmesser_mm, laenge_mm):
        if wert <= 0:
            raise ValueError("Maße müssen größer als 0 sein")
    return round(math.pi / 4 * durchmesser_mm**2 * laenge_mm * DICHTE_KG_PRO_MM3, 3)
