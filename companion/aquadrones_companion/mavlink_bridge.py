"""Pont MAVLink companion <-> flight controller (ArduPilot Rover).

Seul point de contact avec le FC. Envoie les setpoints de position en mode
GUIDED et lit la télémétrie (position, statut RTK, IMU, batterie, mode).

Rappel : cette liaison est LOCALE (USB/UART/réseau interne au drone), jamais le
réseau wifi/4G. C'est ce qui garde la boucle de contrôle déterministe.
"""

from __future__ import annotations

from typing import Optional

from .show_player import Setpoint


class MavlinkBridge:
    def __init__(self, connection_str: str) -> None:
        # ex. "/dev/ttyACM0" (USB) ou "udp:127.0.0.1:14550"
        self._conn_str = connection_str
        self._conn = None

    def connect(self) -> None:
        # TODO : pymavlink mavutil.mavlink_connection(self._conn_str), attendre heartbeat
        raise NotImplementedError

    def set_mode_guided(self) -> None:
        # TODO : passer ArduPilot Rover en mode GUIDED
        raise NotImplementedError

    def arm(self) -> None:
        raise NotImplementedError

    def disarm(self) -> None:
        raise NotImplementedError

    def send_setpoint(self, sp: Setpoint) -> None:
        """Envoie une cible de position au FC.

        LOCAL_ENU -> SET_POSITION_TARGET_LOCAL_NED ;
        WGS84     -> SET_POSITION_TARGET_GLOBAL_INT.
        Appelé à ~10–20 Hz par la boucle de contrôle.
        """
        # TODO(étape 1)
        raise NotImplementedError

    def recv(self) -> Optional[dict]:
        """Lit le prochain message MAVLink (non bloquant) -> dict normalisé.

        Alimente les providers (RTK, IMU) et la télémétrie.
        """
        raise NotImplementedError

    def hold(self) -> None:
        """Commande de maintien de position (HOLD) — utilisé par la dégradation."""
        raise NotImplementedError
