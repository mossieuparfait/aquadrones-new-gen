"""Sécurité embarquée : dégradation gracieuse, geofence, e-stop.

Voir ../../docs/degradation-policy.md et ../../docs/threat-model.md.
"""

from .degradation import DegradationPolicy, FlightAction
from .geofence import Geofence
from .estop import EStop

__all__ = ["DegradationPolicy", "FlightAction", "Geofence", "EStop"]
