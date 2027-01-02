"""Gewicht von Winkelstahl (L-Profil) aus Baustahl (7,85 kg/dm³). Alle Maße in Millimetern."""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

_DICHTE_KG_PRO_MM3 = Decimal("7.85e-6")
_DREI_STELLEN = Decimal("0.001")


def _mass(wert: float) -> Decimal:
    """Prüft ein Maß und wandelt es ohne Binärfehler in `Decimal` um."""
    if isinstance(wert, bool) or not isinstance(wert, (int, float, Decimal)):
        raise ValueError("Maße müssen Zahlen sein")
    zahl = Decimal(str(wert))
    if not zahl.is_finite() or zahl <= 0:
        raise ValueError("Maße müssen endlich und größer als 0 sein")
    return zahl


def winkel_kg(schenkel_a_mm: float, schenkel_b_mm: float, dicke_mm: float, laenge_mm: float) -> float:
    """Gewicht eines Winkelstahls in kg, kaufmännisch auf 3 Nachkommastellen gerundet.

    Querschnitt = Dicke · (a + b − Dicke), Ausrundungsradien bleiben unberücksichtigt.
    """
    a, b, t, laenge = map(_mass, (schenkel_a_mm, schenkel_b_mm, dicke_mm, laenge_mm))
    if t >= min(a, b):
        raise ValueError("Die Dicke muss kleiner als der kleinere Schenkel sein")
    try:
        kg = t * (a + b - t) * laenge * _DICHTE_KG_PRO_MM3
        return float(kg.quantize(_DREI_STELLEN, rounding=ROUND_HALF_UP))
    except (InvalidOperation, ArithmeticError) as fehler:
        raise ValueError("Maße sind zu groß") from fehler
