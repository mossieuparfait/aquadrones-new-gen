"""Arrêt d'urgence (e-stop).

Reçu de la GCS via MQTT (descendant). Prioritaire sur toute la logique de show.
Robustesse : l'e-stop est l'UNE des rares commandes réseau ; il doit être
idempotent et déclencher même en cas de message partiel/répété.

Rappel d'architecture : le réseau ne pilote PAS la navigation fine — mais
l'e-stop est l'exception assumée (sécurité). En cas de perte réseau, le drone
reste autonome ; l'e-stop ne peut alors plus arriver, d'où l'importance des
failsafes locaux (geofence, batterie, dégradation) en parallèle.
"""

from __future__ import annotations


class EStop:
    def __init__(self) -> None:
        self._triggered = False

    @property
    def triggered(self) -> bool:
        return self._triggered

    def on_message(self, payload: dict) -> None:
        """Callback MQTT e-stop. Idempotent."""
        # TODO : valider l'émetteur/clé, puis self._triggered = True
        raise NotImplementedError

    def reset(self) -> None:
        """Réarmement explicite (procédure sol uniquement)."""
        self._triggered = False
