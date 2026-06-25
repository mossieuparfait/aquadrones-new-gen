# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Langue

L'utilisateur est francophone — **répondre en français**. Docs et commentaires de code sont en français.

## État du projet

**Phase design + squelette.** L'architecture est figée (voir `docs/`), mais l'implémentation est
volontairement en stubs : la plupart des méthodes lèvent `NotImplementedError` avec un `# TODO(étape N)`
pointant une étape de `docs/roadmap.md`. **Ce n'est pas du code cassé** — c'est un squelette à remplir
incrément par incrément. Ne pas « réparer » les `NotImplementedError` sans suivre la roadmap.

Lire **`docs/ARCHITECTURE.md` en premier** : c'est la source de vérité des décisions. Les autres docs
(`comms`, `protocol`, `positioning-sources`, `threat-model`, `degradation-policy`, `time-sync`,
`subsystems`, `roadmap`) en détaillent les facettes et priment sur toute supposition.

## Invariants d'architecture (à ne jamais violer)

Le projet pilote une flotte de 20–50 drones de surface en show chorégraphié. Ces règles sont la raison
d'être de tout le design — les enfreindre casse la fiabilité ou la sécurité :

1. **Autonomie embarquée.** Le réseau ne porte **jamais** de setpoint de navigation. La boucle de
   contrôle (positionnement → setpoint → FC) est **100 % locale** au drone (`companion` → FC en MAVLink).
   Le réseau ne sert qu'à : supervision, RTCM, commandes d'orchestration, sécurité.
2. **Synchro par temps GPS absolu**, pas par le réseau. Les trajectoires sont indexées sur `t_gps`
   (`t_show = t_gps - T0`). `T0` est broadcasté ; chaque drone joue sa partition sans dépendre du réseau.
3. **Positionnement = couche d'abstraction cross-validée.** Chaque source (RTK, UWB, IMU, LiDAR) est un
   `PositionProvider` enfichable activé par le profil de site. La confiance se **mérite par cohérence**
   (gating physique, prédiction IMU, accord inter-sources) — on ne fait **jamais** confiance au statut
   auto-déclaré d'une source. Menace structurante : le **spoofing GNSS** (cf. `threat-model.md`).
4. **Le comportement est piloté par la confiance, pas par une source en dur** (`safety/degradation.py`,
   `degradation-policy.md`). Filet ultime = arrêt contrôlé (sûr sur l'eau).
5. **Comms multi-porteur avec bascule** (`comms.md`) : wifi/4G best-effort + **sub-GHz secours**. Le
   **heartbeat e-stop** est épinglé au sub-GHz, **fail-safe par absence** (plus de battement → sécurité).
   Politique figée : le show ne tourne que si `permit==RUN` et heartbeat frais (**gate RUN par heartbeat**).
6. **`t_gps` embarqué dans chaque message critique = nonce anti-rejeu** (+ MAC HMAC) — voir `protocol.md`.

## Structure

- `companion/` — logiciel embarqué Linux (RPi/Jetson), la « couche show » au-dessus d'ArduPilot Rover.
  Cœur = `aquadrones_companion/positioning/` (`provider.py` = interface, `fusion.py` = cross-validation).
  Boucle assemblée dans `main.py` (voir son docstring pour le pseudo-code de la boucle de contrôle).
- `gcs/` — station sol (backend supervision + UI). README de cadrage, à implémenter (roadmap étape 4).
- `authoring/` — chorégraphie → trajectoires (Blender/Skybrush). À implémenter (étape 6).
- `shared/schemas/` — contrats JSON Schema partagés (source de vérité des formats) : `trajectory`,
  `site_profile`, `telemetry`, `messages`.
- `sites/`, `trajectories/` — exemples concrets (profil de site EU, trajectoire de test).
- `docs/` — architecture et décisions figées.

Le **profil de site** (`sites/*.yaml`, schéma `site_profile.schema.json`) est central : même code
companion partout, seul le profil change (sources de position actives, ancres UWB, geofence, profil
radio régional, politique de dégradation).

## Commandes

Le poste de design n'a pas les dépendances runtime (pymavlink, etc.) — normal. Ce qui est testable :

```bash
# Vérif syntaxe de tout le code embarqué (sans dépendances)
python -m compileall companion/aquadrones_companion

# Installer le companion en dev (sur le banc / la cible)
cd companion && pip install -e ".[dev]"

# Lancer le companion (cible — non fonctionnel tant que les stubs ne sont pas remplis)
aquadrones-companion --site ../sites/example-lac.yaml \
                     --trajectory ../trajectories/example/drone_01.json --drone-id drone_01

# Valider un schéma JSON et des messages (jsonschema)
pip install jsonschema
python -c "import json; from jsonschema import Draft202012Validator as V; \
s=json.load(open('shared/schemas/messages.schema.json')); V.check_schema(s); print('OK')"

# Lint / tests (à venir — pas encore de tests)
cd companion && ruff check . && pytest
```

## Stack

Embarqué : Python (pymavlink/MAVSDK), **pas de ROS2** au début. FC : ArduPilot Rover frame *boat*
(non modifié) en mode GUIDED. GCS : FastAPI + MQTT + UI React (à venir). Schémas : JSON Schema
(draft 2020-12).
