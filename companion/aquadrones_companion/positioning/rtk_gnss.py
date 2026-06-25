"""Provider RTK GNSS — source nominale (absolu monde, cm).

Lit la position et le statut RTK depuis le FC (via MAVLink/EKF) ou directement
depuis le récepteur u-blox ZED-F9P. Fournit aussi le cap si double-antenne.

Faiblesses (gérées par la fusion, pas ici) : multipath sur l'eau, perte du lien
RTCM (passage float), jamming, spoofing. Ce provider rapporte fidèlement son
statut brut ; c'est la fusion qui décide d'y faire confiance.
"""

from __future__ import annotations

from typing import Optional

from .provider import PositionFix, PositionProvider, PositionSource, ReferenceFrame


class RtkGnssProvider(PositionProvider):
    source = PositionSource.RTK_GNSS

    def __init__(self, mavlink_bridge, dual_antenna: bool = True) -> None:
        self._mav = mavlink_bridge
        self._dual_antenna = dual_antenna

    @property
    def is_available(self) -> bool:
        # TODO : True si on a reçu un GPS_RAW/global position récent avec fix exploitable
        raise NotImplementedError

    def start(self) -> None:
        # TODO : s'abonner aux messages GPS du FC (GPS_RAW_INT, GPS2_RAW, GLOBAL_POSITION_INT)
        raise NotImplementedError

    def read(self) -> Optional[PositionFix]:
        # TODO : convertir le dernier message en PositionFix (frame WGS84),
        #   - std_m d'après l'h_acc du récepteur
        #   - raw_status : "rtk_fixed" / "rtk_float" / "3d" / "no_fix"
        #   - heading_deg si double-antenne (moving baseline)
        #   - confidence élevée seulement si fix cm
        raise NotImplementedError

    def stop(self) -> None:
        raise NotImplementedError
