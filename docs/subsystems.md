# Découpage en sous-systèmes

Trois sous-systèmes, avec leurs frontières (souvent plus importantes que le contenu).

```
┌─────────────────────────────────────────────────────────────────┐
│  ③ INTERFACE CONTRÔLE / MONITORING  (client humain, web)         │
│     carte temps réel · santé flotte · arme · T0 · E-STOP · replay │
└───────────────────────────┬─────────────────────────────────────┘
                 API REST / WebSocket  (état ↑, commandes ↓)
┌───────────────────────────┴─────────────────────────────────────┐
│  ② COMMUNICATION RÉSEAU + SERVEUR GROUND CONTROL                  │
│     multi-porteur (wifi/4G + sub-GHz secours) · broker · superv. ·│
│     distribution trajectoires · base RTK/NTRIP · journalisation   │
└───────────────────────────┬─────────────────────────────────────┘
   RTCM (broadcast) · télémétrie · commandes · E-STOP (heartbeat)
┌───────────────────────────┴─────────────────────────────────────┐
│  ① SYSTÈME EMBARQUÉ DES DRONES  (× 20–50, autonome pendant le show)│
│     companion Linux (show)  ──MAVLink local──  FC ArduPilot (nav) │
└──────────────────────────────────────────────────────────────────┘
```

## ① Système embarqué des drones  → `companion/` + FC

**Rôle** : tout ce qui tourne sur le drone. **La décision de navigation est ici**, en autonomie.
Survit à une coupure réseau.

- **FC (ArduPilot Rover)** — bas niveau : EKF/fusion, RTK, IMU, GNSS, mixing moteur/ESC, failsafes.
- **Companion Linux** — couche show : `show_player`, positionnement (abstraction + fusion),
  `safety` (dégradation, geofence, e-stop local), `time_sync`, `mavlink_bridge`, télémétrie.

**Interfaces** : ↔ FC en MAVLink **local** (UART/USB) ; ↔ réseau en sub-GHz (RTCM ↓, télémétrie ↑,
commandes ↓, heartbeat e-stop ↓) ; ↔ capteurs (RTK, UWB, IMU, LiDAR optionnel).

**Frontière critique** : ne reçoit **jamais** de setpoint depuis le réseau. Boucle 100 % locale.

## ② Communication réseau + serveur Ground Control  → `gcs/backend/` + infra sol

**a) Transport** : **multi-porteur avec bascule** (voir [`comms.md`](comms.md)) — wifi/4G/5G
best-effort quand le réseau est libre, **+ sub-GHz robuste en secours permanent**. Le XBee 2,4 GHz
actuel (inutile en foule) est remplacé par le porteur sub-GHz. Aucun porteur n'est une dépendance ;
l'e-stop heartbeat est épinglé au sub-GHz.

**b) Serveur** :
- Bus de messages (broker) + ingestion télémétrie → **état flotte**.
- Émission commandes : arme/désarme, broadcast `T0`, **e-stop (heartbeat)**.
- Distribution des trajectoires (+ checksums) avant le show.
- **Base RTK / caster NTRIP** : diffusion RTCM (broadcast).
- Détection d'anomalies flotte (cohérence inter-drones → signature de spoofing en mode commun).
- Pré-flight agrégé + journalisation (debrief).

**Interfaces** : ↓ vers drones (multi-porteur, voir [`protocol.md`](protocol.md)) ; ↑ vers
l'interface (API REST/WebSocket).

**Frontière** : orchestre et supervise, ne calcule **aucun** setpoint.

## ③ Interface de contrôle / monitoring  → `gcs/ui/`

**Rôle** : couche humaine. Ce que l'opérateur voit et actionne.

- Carte temps réel (positions, formation, geofence, confiance par drone en couleur).
- Tableau de bord santé (batterie, RTK, confiance, action, **sources rejetées**).
- Contrôles : arme/désarme global, lancer le show (`T0`), **E-STOP**, RTH.
- Pré-flight visuel, alertes (hors geofence, spoof, batterie, perte télémétrie), replay/debrief.

**Interface** : API/WebSocket vers le serveur **uniquement**. Ne parle jamais directement aux drones.

**Frontière** : pur client du backend, **aucune logique critique** côté interface.

## Tableau des responsabilités

| Capacité | ① Embarqué | ② Réseau+Serveur | ③ Interface |
|---|:---:|:---:|:---:|
| Décision de navigation / setpoints | ✅ | ❌ | ❌ |
| Positionnement & fusion | ✅ | ❌ | ❌ |
| Dégradation / sécurité locale | ✅ | ❌ | ❌ |
| Transport (sub-GHz) | — | ✅ | ❌ |
| Base RTK / RTCM | consomme | ✅ diffuse | ❌ |
| Supervision flotte / anomalies | ❌ | ✅ | affiche |
| Distribution trajectoires | reçoit | ✅ | déclenche |
| Commandes opérateur (arme, T0, e-stop) | exécute | relaie | ✅ émet |
| Visualisation / alertes / replay | ❌ | fournit | ✅ |

## Points tranchés

- **E-stop** : canal **sub-GHz ISM dédié + fail-safe heartbeat** (cf. [`comms.md`](comms.md)).
- **Base RTK** : une base unique pour toute la flotte (OK 20–50), rattachée à ②.
- **Frontière ②/③** : backend (serveur) vs frontend (UI) bien séparés ; l'e-stop part de ③ mais
  reste ultra-prioritaire côté ②, et le heartbeat sécurité est indépendant du réseau IP.
