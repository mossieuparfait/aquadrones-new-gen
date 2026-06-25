"""Point d'entrée du companion — assemble la boucle de show embarquée.

Boucle de contrôle (100 % locale, ~10–20 Hz) :

    t_gps = time_source.now_gps()
    estimate = fusion.update(t_gps)                 # positionnement cross-validé
    decision = degradation.decide(estimate, t_gps, estop.triggered)
    if decision.action == FOLLOW_*:
        sp = player.setpoint_at(clock.t_show(t_gps))
        bridge.send_setpoint(sp)                     # vitesse selon decision.speed_ratio
    elif decision.action in (HOLD, CONTROLLED_STOP):
        bridge.hold()
    telemetry.publish(...)

Le réseau (MQTT) n'apporte que T0, l'arme/désarme et l'e-stop — jamais le setpoint.
Voir ../docs/ARCHITECTURE.md.
"""

from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aquadrones-companion")
    p.add_argument("--site", required=True, help="Profil de site YAML (sources actives, ancres, geofence)")
    p.add_argument("--trajectory", required=True, help="Trajectoire du drone (CSV/JSON)")
    p.add_argument("--fc", default="/dev/ttyACM0", help="Connexion MAVLink vers le FC")
    p.add_argument("--broker", default="", help="Host MQTT de la GCS (vide = autonome/test)")
    p.add_argument("--drone-id", required=True)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # TODO(étapes 1→5) : charger le profil de site, instancier le bridge, les
    # providers actifs (selon le site), la fusion, la politique de dégradation,
    # le player, la télémétrie ; attendre T0 ; lancer la boucle de contrôle.
    raise NotImplementedError(
        "Boucle de show à assembler — suivre docs/roadmap.md (étapes 1 à 5)."
    )


if __name__ == "__main__":
    raise SystemExit(main())
