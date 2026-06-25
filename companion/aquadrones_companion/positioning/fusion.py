"""Fusion et cross-validation des sources de position.

Rôle : prendre les `PositionFix` de tous les providers actifs et produire une
estimation unique + un **niveau de confiance global**. La confiance se MÉRITE
par cohérence — on ne fait pas confiance au statut auto-déclaré d'une source.

Défenses implémentées ici (voir ../../docs/threat-model.md) :
  1. Gating physique : rejet des mesures impliquant une vitesse/accélération
     impossible pour un bateau (anti-saut / anti-spoof / anti-multipath).
  2. Cohérence inter-sources : une source qui contredit IMU + UWB est déclassée,
     même avec un statut "fix".
  3. IMU = prédiction de référence court terme (inspoofable).
  4. Hiérarchie de repère : si un repère local (UWB) est dispo, on l'utilise
     pour exécuter le show → immunité au spoofing GNSS absolu.

NOTE : ArduPilot/EKF3 fait déjà une partie de ce travail au niveau FC. Ce module
gère la logique de CONFIANCE de show et la politique anti-spoof spécifiques, et
décide quelle source pilote — il ne remplace pas l'EKF.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Optional

from .provider import PositionFix, PositionProvider, PositionSource, ReferenceFrame


class ConfidenceLevel(enum.Enum):
    """Niveau de confiance global → pilote la politique de dégradation."""

    NOMINAL = "nominal"                 # RTK fix cohérent, ou repère local solide
    DEGRADED = "degraded"               # float, UWB seul, légère incohérence
    DEAD_RECKONING = "dead_reckoning"   # IMU seule, trou bref, recalage récent
    NO_TRUST = "no_trust"               # aucune position fiable / spoof détecté


@dataclass
class FusedEstimate:
    """Sortie de la fusion."""

    fix: Optional[PositionFix]            # estimation retenue (None si NO_TRUST)
    level: ConfidenceLevel
    frame: ReferenceFrame                 # repère dans lequel le show s'exécute
    rejected: list[PositionSource] = field(default_factory=list)  # sources déclassées
    reason: str = ""                      # explication (log/télémétrie)


@dataclass
class PhysicalBounds:
    """Bornes de plausibilité d'un bateau de surface (gating physique)."""

    max_speed_mps: float = 6.0       # vitesse max crédible
    max_accel_mps2: float = 4.0      # accélération max crédible


class PositionFusion:
    """Fusionne les providers actifs en une estimation + confiance.

    Le constructeur reçoit la liste des providers à utiliser (déjà filtrée par le
    profil de site) et les paramètres de plausibilité/dégradation.
    """

    def __init__(
        self,
        providers: list[PositionProvider],
        bounds: PhysicalBounds | None = None,
        max_dead_reckoning_s: float = 3.0,
    ) -> None:
        self._providers = providers
        self._bounds = bounds or PhysicalBounds()
        self._max_dead_reckoning_s = max_dead_reckoning_s
        self._last_trusted: Optional[PositionFix] = None
        self._last_trusted_t: Optional[float] = None

    # --- API principale ---------------------------------------------------

    def update(self, t_gps: float) -> FusedEstimate:
        """Lit toutes les sources, cross-valide, renvoie l'estimation courante.

        À appeler à chaque tick de la boucle de contrôle.
        """
        fixes = [f for p in self._providers if (f := p.read()) is not None]

        # TODO(étape 5) : pipeline complet
        #   1. classer par priorité de repère (LOCAL_ENU si UWB dispo, sinon WGS84)
        #   2. gating physique vs self._last_trusted (rejeter les sauts impossibles)
        #   3. cross-valider chaque source vs la prédiction IMU et vs les autres
        #      -> remplir FusedEstimate.rejected
        #   4. fusionner les survivantes (pondération par std/confiance cross-validée)
        #   5. déterminer ConfidenceLevel (voir _classify)
        raise NotImplementedError("Fusion à implémenter — voir roadmap étape 5")

    # --- Étapes internes (stubs) -----------------------------------------

    def _passes_physical_gate(self, fix: PositionFix) -> bool:
        """Rejette une mesure si elle implique un mouvement non physique.

        Compare au dernier point de confiance : un déplacement impliquant une
        vitesse > max_speed ou une accélération > max_accel est rejeté
        (saut de spoof, multipath, fix délirant).
        """
        # TODO(étape 5)
        raise NotImplementedError

    def _cross_validate(self, fixes: list[PositionFix]) -> list[PositionFix]:
        """Écarte les sources incohérentes avec la majorité / la prédiction IMU.

        Une source isolée qui contredit les autres est déclassée, même "fix".
        """
        # TODO(étape 5)
        raise NotImplementedError

    def _classify(self, surviving: list[PositionFix], t_gps: float) -> ConfidenceLevel:
        """Déduit le niveau de confiance global des sources survivantes."""
        # TODO(étape 5) : appliquer la borne max_dead_reckoning_s, l'hystérésis,
        # et la table de degradation-policy.md
        raise NotImplementedError
