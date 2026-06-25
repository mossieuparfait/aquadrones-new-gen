# Aquadrones — nouvelle génération

Système de navigation autonome pour shows de drones aquatiques (flotte de 20–50 plateformes
de surface, plan d'eau, chorégraphies synchronisées au centimètre).

> Réécriture complète de la pile logicielle de navigation. Le matériel (plateformes, moteurs,
> réseau wifi + 4G/5G) existe déjà. On reconstruit : navigation autonome, positionnement
> RTK/UWB/IMU, gestion des programmes de déplacement, contrôle moteur et corrections.

## Principe fondateur

> **Chaque drone est autonome pendant le show.** Il connaît sa chorégraphie à l'avance et
> l'exécute en boucle fermée, synchronisé sur le **temps GPS absolu**. Le réseau ne sert qu'à
> la supervision et à l'arrêt d'urgence — **jamais** au contrôle temps réel.

C'est ce qui distingue un show fiable d'un show qui dépend de la latence du réseau.

## Les trois décisions structurantes

1. **Socle de navigation = ArduPilot Rover (frame "boat").** On ne réécrit pas l'EKF, la fusion
   capteurs, le RTK ni les failsafes. On code la **couche show** au-dessus.
2. **Positionnement = couche d'abstraction multi-sources** avec score de confiance *cross-validé*.
   Chaque source (RTK, UWB, IMU, LiDAR) est un *provider* enfichable, activé par le profil de site.
   Aucune source n'est une dépendance critique.
3. **Sécurité par dégradation gracieuse.** Le comportement du drone est piloté par la *confiance*
   de position, pas par une source en dur. En dernier recours : arrêt contrôlé (sûr, sur l'eau).

## Carte du dépôt

| Dossier        | Rôle |
|----------------|------|
| `docs/`        | Architecture figée, matrices sources/menaces, politiques, roadmap |
| `companion/`   | Logiciel embarqué Linux (RPi/Jetson) : player de show, positionnement, sécurité |
| `gcs/`         | Station sol : supervision flotte, base RTK, e-stop (backend + UI) |
| `authoring/`   | Conception des chorégraphies → trajectoires par drone |
| `shared/`      | Schémas communs (trajectoire, profil de site, télémétrie) |
| `sites/`       | Profils de site (sources actives, ancres UWB géoréférencées, geofence) |
| `trajectories/`| Trajectoires générées, prêtes à charger |

Commence par [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Statut

🟡 Architecture figée — implémentation par incréments (voir [`docs/roadmap.md`](docs/roadmap.md)).
