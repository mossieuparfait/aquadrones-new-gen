"""Couche d'abstraction de position — cœur du système.

Chaque source (RTK, UWB, IMU, LiDAR) est un `PositionProvider` enfichable.
Le `PositionFusion` arbitre par cohérence (cross-validation), pas par statut
auto-déclaré, et produit une estimation + un niveau de confiance global qui
pilote la politique de dégradation (voir ../safety/degradation.py).

Voir ../../docs/positioning-sources.md et ../../docs/threat-model.md.
"""

from .provider import (
    PositionFix,
    PositionProvider,
    PositionSource,
    ReferenceFrame,
)
from .fusion import FusedEstimate, PositionFusion

__all__ = [
    "PositionFix",
    "PositionProvider",
    "PositionSource",
    "ReferenceFrame",
    "FusedEstimate",
    "PositionFusion",
]
