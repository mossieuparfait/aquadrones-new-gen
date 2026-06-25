"""Provider IMU — vérité court terme (relatif inertiel, inspoofable).

L'IMU mesure le mouvement du bateau de l'intérieur : inspoofable à distance.
Elle ne donne pas une position absolue durable (elle DÉRIVE), mais :
  - comble les trous brefs entre deux recalages absolus (dead reckoning) ;
  - sert de référence pour détecter une position absolue aberrante
    (un saut GNSS non ressenti par l'inertiel est suspect — voir fusion.py).

Données lues depuis le FC (l'IMU est sur le flight controller, fusionnée par EKF3).
Ce provider expose une PRÉDICTION de déplacement, pas une position absolue.
"""

from __future__ import annotations

from typing import Optional

from .provider import PositionFix, PositionProvider, PositionSource, ReferenceFrame


class ImuProvider(PositionProvider):
    source = PositionSource.IMU

    def __init__(self, mavlink_bridge) -> None:
        self._mav = mavlink_bridge
        self._last_abs_fix: Optional[PositionFix] = None  # dernier recalage absolu

    @property
    def is_available(self) -> bool:
        # L'IMU est quasi toujours disponible tant que le FC répond.
        raise NotImplementedError

    def start(self) -> None:
        # TODO : s'abonner à RAW_IMU / ATTITUDE / LOCAL_POSITION_NED
        raise NotImplementedError

    def seed(self, abs_fix: PositionFix) -> None:
        """Recale la prédiction inertielle sur une position absolue de confiance."""
        self._last_abs_fix = abs_fix

    def read(self) -> Optional[PositionFix]:
        # TODO : propager last_abs_fix par intégration inertielle depuis le recalage,
        #   - std_m croît avec le temps depuis seed() (dérive)
        #   - frame = celui de last_abs_fix
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError
