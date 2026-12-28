"""Materialpreis aus Gewicht und Kilopreis (erfundene Preise, nur zum Üben)."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


def materialpreis_eur(gewicht_kg: float, preis_pro_kg_eur: str) -> Decimal:
    """Preis in Euro, kaufmännisch auf Cent gerundet. Kilopreis als Text, z. B. "1.85"."""
    if gewicht_kg < 0:
        raise ValueError("Gewicht darf nicht negativ sein")
    betrag = Decimal(str(gewicht_kg)) * Decimal(preis_pro_kg_eur)
    return betrag.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
