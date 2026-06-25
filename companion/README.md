# Companion — logiciel embarqué

Tourne sur le calculateur Linux (RPi CM4 / Jetson) de **chaque drone**. C'est la **couche show**
au-dessus d'ArduPilot.

## Responsabilités

- **`show_player`** — indexe la trajectoire sur le temps GPS, calcule le setpoint courant.
- **`positioning/`** — couche d'abstraction multi-sources + fusion/cross-validation.
- **`safety/`** — politique de dégradation, geofence, e-stop.
- **`time_sync`** — temps GPS absolu ↔ temps de show.
- **`mavlink_bridge`** — envoie les setpoints au FC (mode GUIDED), lit la télémétrie.
- **`telemetry`** — publie la santé du drone vers la GCS (MQTT).

Ce qui **n'est pas** ici : EKF, RTK, mixing moteur, failsafes bas niveau → délégués à ArduPilot.

## Principe non négociable

La boucle de contrôle (positionnement → setpoint → FC) est **100 % locale**. Le réseau ne porte
que télémétrie + e-stop. Voir [`../docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md).

## Installation (cible)

```bash
cd companion
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Lancement (cible)

```bash
aquadrones-companion --site ../sites/example-lac.yaml \
                     --trajectory ../trajectories/example/drone_01.json \
                     --drone-id drone_01
```

## Statut

🟡 Squelette. Interfaces définies, implémentations à écrire (voir `# TODO` / `NotImplementedError`).
Voir [`../docs/roadmap.md`](../docs/roadmap.md).
