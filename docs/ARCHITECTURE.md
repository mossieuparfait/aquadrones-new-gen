# Architecture — Aquadrones nouvelle génération

Document de référence. Fige les décisions prises. Toute déviation doit être justifiée et reportée ici.

---

## 1. Contexte & objectifs

- **Mission** : faire évoluer 20–50 drones de surface en formation chorégraphiée, précision
  centimétrique, sur plan d'eau (emprise **variable selon les sites**, généralement calme).
- **Existant réutilisé** : plateformes, moteurs/ESC, réseau wifi + 4G/5G.
- **À reconstruire** : navigation autonome, positionnement (RTK/UWB/IMU/LiDAR), synchronisation,
  gestion des programmes de déplacement, contrôle moteur et corrections de coordonnées.
- **Exigence n°1** : **fiabilité**. La solution actuelle est jugée non fiable.

## 2. Principe fondateur : autonomie embarquée + synchro temps GPS

Cause racine classique des shows non fiables : **streamer les positions/commandes en temps réel
via le réseau**. Latence et jitter du wifi/4G ruinent la précision dès qu'un paquet traîne.

Notre modèle inverse :

1. La chorégraphie de chaque drone est **préchargée** avant le show.
2. Chaque drone l'exécute **en local, en boucle fermée**, indexée sur le **temps GPS absolu**
   (horloge commune au µs près via la PPS du GNSS — voir [`time-sync.md`](time-sync.md)).
3. Le lancement = un simple broadcast `GO à T0`. Chacun joue sa partition sans dépendre du réseau.
4. Le réseau ne porte que la **télémétrie de santé** (montant) et **arme/désarme/e-stop** (descendant).
5. **Perte réseau pendant le show → le drone continue** (autonome) et lève un flag.

## 3. Vue en couches

```
┌──────────────────────────────────────────────────────────────┐
│ AUTHORING (studio, hors-ligne)                                │
│   Chorégraphie 3D/timeline → 1 trajectoire (t, x, y, cap)/drone │
│   Valide les distances mini (anti-collision by design)        │
└──────────────────────────────────────────────────────────────┘
                              │  distribution (wifi, + checksum)
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ COMPANION (embarqué Linux, RPi/Jetson) — par drone            │
│   show_player : indexe la trajectoire sur le temps GPS        │
│   positioning : couche d'abstraction multi-sources + fusion   │
│   safety      : dégradation, geofence, e-stop                 │
│   mavlink_bridge : setpoints → FC (mode GUIDED)               │
└──────────────────────────────────────────────────────────────┘
                              │  MAVLink (local, jamais réseau)
                              ▼
┌──────────────────────────────────────────────────────────────┐
│ FLIGHT CONTROLLER (Pixhawk/CubeOrange) — ArduPilot Rover boat │
│   EKF3 (fusion GPS+IMU+UWB), motor mixing, failsafes natifs   │
└──────────────────────────────────────────────────────────────┘
        ▲ RTCM3                          ▲ télémétrie / e-stop (MQTT)
        │                                │
┌───────┴────────┐              ┌────────┴─────────────────────────┐
│ BASE RTK (sol) │              │ GCS — station sol                │
│ ZED-F9P → RTCM │              │ supervision flotte, arme, e-stop │
│ NTRIP + radio  │              │ backend (FastAPI+MQTT) + UI web   │
└────────────────┘              └──────────────────────────────────┘
```

## 4. Matériel par drone (cible)

| Élément | Choix | Rôle |
|---|---|---|
| Calculateur | RPi CM4 / Jetson (Linux) | Couche show (companion) |
| Flight controller | Pixhawk / CubeOrange (ArduPilot Rover) | EKF, mixing moteur, failsafes |
| GNSS RTK | u-blox ZED-F9P + antenne | Position cm (rover) |
| Cap | RTK **double-antenne** (moving baseline) | Cap indépendant du magnétomètre |
| UWB (optionnel/site) | Marvelmind ou DW3000 | Position locale, secours/arbitre anti-spoof |
| IMU | intégrée au FC | Prédiction inertielle, vérité court terme |
| Réseau | wifi + 4G/5G **+ sub-GHz secours** | Multi-porteur, télémétrie + e-stop (pas de contrôle temps réel) — voir `comms.md` |
| Moteurs/ESC | existant | — |

## 5. Socle de navigation — ArduPilot

**Décision : ne pas réécrire le bas niveau.** ArduPilot Rover (frame *boat*) fournit déjà :
RTK cm, fusion EKF3 (GPS+IMU+compas+**beacon UWB**), missions, geofence, failsafes éprouvés.

- Mode de pilotage : **GUIDED**. Le companion envoie des setpoints de position
  (`SET_POSITION_TARGET_GLOBAL_INT`) à ~10–20 Hz. **Boucle 100 % embarquée**, zéro réseau.
- Le sous-système **Beacon** d'ArduPilot est le point d'entrée natif pour l'UWB.
- Pas de ROS2 au démarrage : MAVLink direct (pymavlink/MAVSDK) suffit et reste simple.

## 6. Positionnement — couche d'abstraction multi-sources

Cœur du système. Détails : [`positioning-sources.md`](positioning-sources.md).

- Chaque source = un **provider** exposant une interface commune et un **score de confiance**.
- Un module de **fusion/cross-validation** arbitre : il ne fait **pas confiance au statut
  auto-déclaré** d'une source ; la confiance se mérite par **cohérence** avec les autres sources
  et avec la physique (bornes de vitesse/accélération, prédiction IMU).
- Sortie : une estimation de position **+ un niveau de confiance global** qui pilote la sécurité.
- Activation des providers par **profil de site** (`sites/*.yaml`).

Sources : **RTK GNSS** (nominal, cm absolu), **UWB** (secours/arbitre local, par site),
**IMU** (toujours active, court terme, inspoofable), **LiDAR** (optionnel, bassins fermés uniquement).

## 7. Sécurité & menaces

Détails : [`threat-model.md`](threat-model.md) et [`degradation-policy.md`](degradation-policy.md).

Deux menaces de positionnement à ne pas confondre :

- **Jamming (déni)** : le GNSS tombe → on le *sait* → dégradation gracieuse.
- **Spoofing / fix délirant (tromperie)** : position plausible mais **fausse**, statut « OK » →
  scénario catastrophe. Parade : **cross-validation** (IMU inertielle inspoofable, UWB local,
  cohérence inter-drones), gating d'innovation, bornes physiques, et exécution en **repère local**
  immunisé contre le spoofing absolu.

**Atout aquatique** : sur l'eau, *s'arrêter et dériver lentement est un état sûr*. L'ultime
filet — « plus aucune position de confiance → arrêt contrôlé » — est réellement sans danger,
contrairement à un drone aérien. On peut toujours choisir de se figer plutôt que de foncer
sur une position douteuse.

## 8. Synchronisation

[`time-sync.md`](time-sync.md). Toutes les trajectoires sont indexées sur le **temps GPS absolu**.
Le show démarre à un `T0` broadcasté. Aucune dépendance à la synchro réseau.

## 9. Stack technologique actée

| Couche | Techno | Note |
|---|---|---|
| Embarqué (companion) | Python (pymavlink/MAVSDK) | C++ plus tard si besoin de perf |
| FC | ArduPilot Rover (boat) | C++ firmware, non modifié au début |
| GCS backend | Python FastAPI + MQTT (Mosquitto) | Télémétrie + commandes |
| GCS UI | Web React + Leaflet/Mapbox | Carte temps réel, e-stop |
| Authoring | Blender (export) ou Skybrush | Choré → trajectoires |
| Distribution | HTTP/rsync over wifi + checksum | Push missions avant show |
| Schémas partagés | JSON Schema | Trajectoire, profil site, télémétrie |

## 10. Modèle de repère

- **Repère monde** : WGS84 (lat/lon) + cap vrai.
- **Repère local** : plan tangent local (ENU) ancré sur un point de référence du site, géoréférencé
  au RTK lors de la prépa. Les ancres UWB y sont exprimées. La chorégraphie tourne en repère local
  → cohérente entre sources et **résiliente au spoofing GNSS absolu**.

## 11. Hors périmètre (pour l'instant)

- ROS2 (à reconsidérer si capteurs riches).
- Réécriture de l'EKF / du firmware FC.
- LiDAR comme source de positionnement principale (cf. [`positioning-sources.md`](positioning-sources.md)).

## 12. Roadmap

[`roadmap.md`](roadmap.md) — implémentation par incréments, chacun produisant un livrable qui marche.
