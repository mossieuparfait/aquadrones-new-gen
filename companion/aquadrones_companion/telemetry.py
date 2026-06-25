"""Télémétrie companion -> GCS (montant, MQTT).

Publie l'état de santé du drone pour supervision. Volume faible, périodique.
N'intervient PAS dans la boucle de contrôle (qui reste locale).

Voir le schéma ../shared/schemas/telemetry.schema.json.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .positioning.fusion import ConfidenceLevel
from .safety.degradation import FlightAction


@dataclass
class TelemetryFrame:
    drone_id: str
    t_gps: float
    x: float
    y: float
    heading_deg: float
    confidence: str          # ConfidenceLevel.value
    action: str              # FlightAction.value
    rtk_status: str
    battery_pct: float
    armed: bool
    rejected_sources: list[str]   # sources déclassées (diagnostic spoof/jamming)


class TelemetryPublisher:
    def __init__(self, broker_host: str, drone_id: str, topic_prefix: str = "aquadrones") -> None:
        self._broker = broker_host
        self._drone_id = drone_id
        self._topic = f"{topic_prefix}/telemetry/{drone_id}"
        self._client = None

    def connect(self) -> None:
        # TODO : paho-mqtt connect, last-will (offline) pour détecter les pertes
        raise NotImplementedError

    def publish(self, frame: TelemetryFrame) -> None:
        # TODO : publier asdict(frame) en JSON sur self._topic (QoS 0, périodique)
        raise NotImplementedError
