"""Lecteur de chorégraphie.

Charge la trajectoire du drone et, à chaque tick, calcule le point cible courant
par interpolation sur le temps de show (indexé sur le temps GPS absolu).
La trajectoire est une suite de points (t, x, y, cap) en repère LOCAL_ENU.

Voir ../docs/time-sync.md (indexation temporelle) et le schéma
../shared/schemas/trajectory.schema.json.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .positioning.provider import ReferenceFrame


@dataclass
class Waypoint:
    t: float            # temps de show (s, relatif à T0)
    x: float            # LOCAL_ENU east (m)
    y: float            # LOCAL_ENU north (m)
    heading_deg: Optional[float] = None


@dataclass
class Setpoint:
    """Cible instantanée envoyée au FC."""

    x: float
    y: float
    heading_deg: Optional[float]
    frame: ReferenceFrame = ReferenceFrame.LOCAL_ENU


class ShowPlayer:
    def __init__(self, waypoints: list[Waypoint]) -> None:
        # waypoints triés par t croissant
        self._wps = sorted(waypoints, key=lambda w: w.t)

    @classmethod
    def from_file(cls, path: str) -> "ShowPlayer":
        """Charge une trajectoire (CSV/JSON) — voir shared/schemas/trajectory.schema.json."""
        # TODO : parser + valider contre le schéma
        raise NotImplementedError

    def duration_s(self) -> float:
        return self._wps[-1].t if self._wps else 0.0

    def setpoint_at(self, t_show: float) -> Optional[Setpoint]:
        """Point cible interpolé à l'instant t_show.

        Avant le premier point -> point de départ (pré-positionnement).
        Après le dernier -> None (show terminé).
        """
        # TODO(étape 2) : interpolation linéaire (ou spline) position + cap entre
        # les deux waypoints encadrant t_show.
        raise NotImplementedError
