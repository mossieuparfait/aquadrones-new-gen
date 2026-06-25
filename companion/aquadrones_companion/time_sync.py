"""Synchronisation sur le temps GPS absolu.

Horloge commune à toute la flotte, indépendante du réseau (voir
../docs/time-sync.md). Convertit temps GPS <-> temps de show et surveille la
fraîcheur du PPS / la dérive de l'horloge locale.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class ShowClock:
    """Horloge de show : t_show = t_gps - t0_gps."""

    t0_gps: float            # instant GPS absolu du démarrage du show (broadcasté par la GCS)
    max_drift_s: float = 0.5  # dérive locale tolérée sans re-synchro PPS

    def t_show(self, t_gps: float) -> float:
        """Temps écoulé depuis le début du show (négatif avant T0)."""
        return t_gps - self.t0_gps


class GpsTimeSource:
    """Fournit le temps GPS courant et surveille sa validité."""

    def __init__(self, mavlink_bridge) -> None:
        self._mav = mavlink_bridge
        self._last_pps_gps: Optional[float] = None

    def now_gps(self) -> Optional[float]:
        """Temps GPS courant (s), ou None si l'horloge n'est pas sûre."""
        # TODO : lire SYSTEM_TIME/TIMESYNC du FC ou le PPS direct ;
        #   disciplinage de l'horloge locale ; renvoyer None si dérive > max_drift_s.
        raise NotImplementedError

    @property
    def is_synced(self) -> bool:
        """True si l'horloge GPS est valide et fraîche."""
        raise NotImplementedError
