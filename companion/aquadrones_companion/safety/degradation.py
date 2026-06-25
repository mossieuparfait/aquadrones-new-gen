"""Politique de dégradation gracieuse.

Traduit le niveau de confiance de position (sortie de la fusion) en une action de
navigation : pleine vitesse, ralenti, gel, ou arrêt contrôlé. Pilotée par la
confiance, JAMAIS par une source en dur.

Table de référence : ../../docs/degradation-policy.md.
Principe : se figer proprement vaut mille fois mieux que foncer sur une position
fausse. Sur l'eau, l'arrêt est un état sûr.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass

from ..positioning.fusion import ConfidenceLevel, FusedEstimate


class FlightAction(enum.Enum):
    """Action de navigation décidée à chaque tick."""

    FOLLOW_FULL = "follow_full"        # suivre la choré, pleine vitesse
    FOLLOW_SLOW = "follow_slow"        # suivre, vitesse réduite, marges élargies
    HOLD = "hold"                      # geler la position
    CONTROLLED_STOP = "controlled_stop"  # arrêt/dérive sûr, flag au sol
    RTH = "rth"                        # return-to-home


@dataclass
class DegradationParams:
    """Paramètres chargés depuis le profil de site (degradation-policy.md)."""

    max_dead_reckoning_s: float = 3.0
    vitesse_degraded_ratio: float = 0.4
    marge_separation_nominale_m: float = 2.0
    marge_separation_degraded_m: float = 4.0
    hysteresis_remontee_s: float = 2.0
    action_no_trust: str = "hold"   # hold | drift | rth
    action_estop: str = "hold"      # hold | rth


@dataclass
class DegradationDecision:
    action: FlightAction
    speed_ratio: float
    separation_margin_m: float
    reason: str


class DegradationPolicy:
    """Mappe ConfidenceLevel -> FlightAction, avec hystérésis anti-papillonnement."""

    def __init__(self, params: DegradationParams) -> None:
        self._p = params
        self._level_since: float | None = None
        self._current = ConfidenceLevel.NO_TRUST

    def decide(self, estimate: FusedEstimate, t_gps: float, estop: bool) -> DegradationDecision:
        """Décide l'action courante.

        e-stop est prioritaire sur tout. Sinon, mappe le niveau de confiance,
        en appliquant l'hystérésis pour ne remonter en NOMINAL qu'après stabilité.
        """
        if estop:
            return self._estop_decision()
        # TODO(étape 5) :
        #   - appliquer hysteresis_remontee_s avant de remonter d'un niveau
        #   - mapper selon la table de degradation-policy.md :
        #       NOMINAL        -> FOLLOW_FULL
        #       DEGRADED       -> FOLLOW_SLOW (vitesse_degraded_ratio, marge élargie)
        #       DEAD_RECKONING -> HOLD (borné par max_dead_reckoning_s)
        #       NO_TRUST       -> action_no_trust
        raise NotImplementedError("Mapping dégradation à implémenter — roadmap étape 5")

    def _estop_decision(self) -> DegradationDecision:
        action = FlightAction.RTH if self._p.action_estop == "rth" else FlightAction.CONTROLLED_STOP
        return DegradationDecision(action, 0.0, 0.0, "e-stop")
