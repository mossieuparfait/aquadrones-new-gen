# Roadmap — implémentation par incréments

Chaque étape produit un livrable **qui marche**. L'étape 1 dérisque ~80 % du projet.

## Étape 0 — Fondations
- [ ] Repo, schémas partagés (`shared/schemas/`), profil de site type.
- [ ] Bancs : 1 FC ArduPilot Rover (boat), 1 base RTK, 1 companion Linux.
- [ ] Bring-up ArduPilot Rover + RTK : obtenir un **fix cm stable** sur l'eau.

## Étape 1 — Un drone tient un point  *(dérisque la pile matérielle + RTK)*
- [ ] `mavlink_bridge` : companion ↔ FC en mode GUIDED.
- [ ] Envoyer un setpoint de position fixe, **le drone tient le point au cm** sur eau calme.
- [ ] Valide : RTK cm, contrôle moteur, boucle embarquée.

## Étape 2 — Un drone suit une trajectoire temporelle
- [ ] `time_sync` : indexation sur temps GPS, `t_show = t_gps - T0`.
- [ ] `show_player` : interpolation de trajectoire, stream de setpoints.
- [ ] Le drone exécute une trajectoire chargée (cercle, ligne) **synchronisée sur l'horloge GPS**.

## Étape 3 — Synchro multi-drones
- [ ] 3 drones, même `T0` broadcasté, formation simple.
- [ ] Valide la synchronisation temporelle inter-drones (pas de réseau dans la boucle).

## Étape 4 — Supervision (GCS minimale)
- [ ] Backend FastAPI + MQTT : télémétrie de santé, arme/désarme.
- [ ] **E-stop** de bout en bout (le bouton STOP fige toute la flotte).
- [ ] UI carte temps réel (positions + état de confiance).

## Étape 5 — Positionnement robuste
- [ ] Couche d'abstraction : providers RTK + IMU, fusion + cross-validation.
- [ ] Politique de dégradation (NOMINAL → … → NO_TRUST) câblée.
- [ ] Provider UWB (site avec ancres), exécution en repère local.
- [ ] Détection spoofing/jamming (gating physique, incohérence inter-sources).

## Étape 6 — Authoring & passage à l'échelle
- [ ] Outil de chorégraphie (Blender/Skybrush) → export trajectoires + validation distances mini.
- [ ] Distribution de masse (push + checksum) sur 20–50 drones.

## Étape 7 — Durcissement
- [ ] Tous les failsafes et modes dégradés testés en conditions réelles.
- [ ] Profils de site multiples (avec/sans UWB, bassin/eau libre).
- [ ] Répétitions, procédures pré-flight, runbook show.

## Hors périmètre initial
- ROS2, LiDAR comme positionnement principal, réécriture EKF/firmware FC.
