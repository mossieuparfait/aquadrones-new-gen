"""Interface commune des sources de position.

Toute source — RTK GNSS, UWB, IMU, LiDAR — implémente `PositionProvider`.
Le module de fusion ne connaît que cette interface : ajouter une source = écrire
un provider et l'activer dans le profil de site. Aucune source n'est en dur.

Principe de sécurité : un provider publie une mesure ET une confiance, mais
**la confiance auto-déclarée ne suffit pas** — la fusion la cross-valide contre
les autres sources et la physique (voir fusion.py, threat-model.md).
"""

from __future__ import annotations

import enum
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


class PositionSource(enum.Enum):
    """Origine d'une mesure de position."""

    RTK_GNSS = "rtk_gnss"   # absolu monde, cm (nominal)
    UWB = "uwb"             # absolu local, ~10 cm (secours + arbitre anti-spoof)
    IMU = "imu"             # relatif inertiel, dérive (vérité court terme)
    LIDAR = "lidar"         # SLAM, bassin fermé seulement


class ReferenceFrame(enum.Enum):
    """Repère d'expression d'une position.

    WGS84  : lat/lon monde (RTK).
    LOCAL_ENU : plan tangent local (East-North-Up) ancré sur le point de référence
                géoréférencé du site. Les ancres UWB y vivent. La chorégraphie tourne
                en repère LOCAL_ENU → résiliente au spoofing GNSS absolu.
    """

    WGS84 = "wgs84"
    LOCAL_ENU = "local_enu"


@dataclass(frozen=True)
class PositionFix:
    """Une mesure de position datée, avec sa confiance.

    Attributs
    ---------
    source        : quelle source a produit la mesure.
    frame         : repère d'expression.
    t_gps         : temps GPS absolu de la mesure (s). Horloge commune à la flotte.
    x, y          : position dans le repère (m en LOCAL_ENU ; lon/lat décimaux en WGS84).
    z             : optionnel (altitude/hauteur), rarement utile sur l'eau.
    heading_deg   : cap vrai si fourni par la source (ex. RTK double-antenne).
    std_m         : écart-type estimé de la position (m). Plus petit = plus précis.
    confidence    : confiance AUTO-DÉCLARÉE dans [0, 1]. Indicative seulement —
                    la fusion la pondère après cross-validation.
    raw_status    : statut brut de la source (ex. "rtk_fixed", "rtk_float", "no_fix").
    """

    source: PositionSource
    frame: ReferenceFrame
    t_gps: float
    x: float
    y: float
    z: Optional[float] = None
    heading_deg: Optional[float] = None
    std_m: float = float("inf")
    confidence: float = 0.0
    raw_status: str = ""


class PositionProvider(ABC):
    """Source de position enfichable.

    Cycle de vie : `start()` → `read()` répété → `stop()`.
    Un provider inactif (hors portée, non équipé, désactivé par le site) renvoie
    `None` à `read()` et `is_available` à False — ce n'est pas une erreur.
    """

    source: PositionSource

    @property
    @abstractmethod
    def is_available(self) -> bool:
        """True si la source fournit actuellement des mesures exploitables."""
        raise NotImplementedError

    @abstractmethod
    def start(self) -> None:
        """Initialise la source (ouverture port, connexion, calibration)."""
        raise NotImplementedError

    @abstractmethod
    def read(self) -> Optional[PositionFix]:
        """Renvoie la dernière mesure disponible, ou None si indisponible.

        Ne bloque pas. Implémentation responsable de dater en temps GPS.
        """
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        """Libère les ressources de la source."""
        raise NotImplementedError
