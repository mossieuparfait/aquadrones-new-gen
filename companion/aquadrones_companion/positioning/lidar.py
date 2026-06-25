"""Provider LiDAR — OPTIONNEL, bassins fermés uniquement.

⚠️ Inadapté à l'eau libre (surface sans features, géométrie unilatérale, vagues).
N'a de sens qu'en BASSIN FERMÉ, où des berges/parois entourent la zone dans la
portée du capteur (config « pièce d'aspirateur ») : SLAM exploitable comme
secours GNSS-indépendant, à faible poids de confiance.

Activé seulement par les profils de site de type bassin fermé. Voir la décision
dans ../../docs/positioning-sources.md.

NB : la détection d'obstacle courte portée (sécurité) est un AUTRE métier, à
traiter séparément (radar/ToF en concurrence) — pas dans ce provider de position.
"""

from __future__ import annotations

from typing import Optional

from .provider import PositionFix, PositionProvider, PositionSource, ReferenceFrame


class LidarProvider(PositionProvider):
    source = PositionSource.LIDAR

    def __init__(self, site_map=None) -> None:
        self._map = site_map  # carte du bassin (préconstruite à la prépa)

    @property
    def is_available(self) -> bool:
        # TODO : True seulement si assez de features (berges) dans la portée
        raise NotImplementedError

    def start(self) -> None:
        raise NotImplementedError

    def read(self) -> Optional[PositionFix]:
        # TODO : scan matching vs self._map -> pose LOCAL_ENU, std_m d'après le résidu.
        # Confidence intrinsèquement basse ; la fusion la pondère en conséquence.
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError
