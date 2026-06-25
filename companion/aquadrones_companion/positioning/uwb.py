"""Provider UWB — position locale (absolu local, ~10 cm).

Secours du RTK ET arbitre anti-spoofing : référence locale inspoofable par RF.
Les ancres sont géoréférencées au RTK lors de la prépa (voir le profil de site),
ce qui aligne le repère LOCAL_ENU avec le monde GNSS.

Activé par le profil de site (sites où des ancres peuvent être posées). Attention
au partage TDMA du canal : le taux par tag baisse avec le nombre de drones.

Intégration possible :
  - via ArduPilot beacon (Marvelmind) — lu alors comme une source FC ;
  - ou directement depuis un module DW3000/Qorvo sur le companion.
"""

from __future__ import annotations

from typing import Optional

from .provider import PositionFix, PositionProvider, PositionSource, ReferenceFrame


class UwbProvider(PositionProvider):
    source = PositionSource.UWB

    def __init__(self, anchors: list[dict]) -> None:
        # anchors : positions des ancres en LOCAL_ENU, géoréférencées (du profil de site)
        self._anchors = anchors

    @property
    def is_available(self) -> bool:
        # TODO : True si assez d'ancres en portée pour une solution (GDOP acceptable)
        raise NotImplementedError

    def start(self) -> None:
        # TODO : ouvrir la liaison UWB, vérifier les ancres attendues
        raise NotImplementedError

    def read(self) -> Optional[PositionFix]:
        # TODO : multilatération des ranges -> position LOCAL_ENU,
        #   - std_m d'après résidu/GDOP
        #   - frame = ReferenceFrame.LOCAL_ENU
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError
