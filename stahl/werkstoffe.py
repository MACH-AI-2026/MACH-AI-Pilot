"""Dichten der Werkstoffe in kg/dm³ (erfundene Übungsdaten)."""
from __future__ import annotations

from decimal import Decimal

_DICHTEN = {
    "S235": Decimal("7.85"),
    "S355": Decimal("7.85"),
    "1.4301": Decimal("7.90"),
    "1.4571": Decimal("8.00"),
    "AlMg3": Decimal("2.66"),
}
_NACH_KLEINSCHREIBUNG = {name.casefold(): dichte for name, dichte in _DICHTEN.items()}


def dichte_kg_pro_dm3(werkstoff: str) -> Decimal:
    """Dichte eines Werkstoffs in kg/dm³; Groß-/Kleinschreibung ist egal."""
    if not isinstance(werkstoff, str) or werkstoff.casefold() not in _NACH_KLEINSCHREIBUNG:
        raise ValueError(f"Unbekannter Werkstoff: {werkstoff!r}")
    return _NACH_KLEINSCHREIBUNG[werkstoff.casefold()]


def bekannte_werkstoffe() -> list[str]:
    """Sortierte Liste der bekannten Werkstoffbezeichnungen."""
    return sorted(_DICHTEN)
