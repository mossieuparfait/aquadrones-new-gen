"""Geofence — barrière dure autour de la zone de show.

Appliqué par la source de position la plus fiable disponible à l'instant T,
jamais par une source suspecte. Complète le geofence natif d'ArduPilot
(défense en profondeur).
"""

from __future__ import annotations

from ..positioning.provider import PositionFix


class Geofence:
    def __init__(self, polygon_local_enu: list[tuple[float, float]]) -> None:
        # Polygone en repère LOCAL_ENU (du profil de site).
        self._polygon = polygon_local_enu

    def contains(self, fix: PositionFix) -> bool:
        """True si la position est à l'intérieur de la zone autorisée."""
        # TODO : point-in-polygon (ray casting) sur le fix exprimé en LOCAL_ENU.
        raise NotImplementedError

    def breach_distance_m(self, fix: PositionFix) -> float:
        """Distance signée à la frontière (négatif = dehors). Pour marges/alertes."""
        raise NotImplementedError
