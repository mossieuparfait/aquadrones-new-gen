# Authoring — conception des chorégraphies

Transforme une chorégraphie (timeline 3D) en **une trajectoire par drone**, validée,
prête à charger sur les companions.

## Sortie

Fichiers conformes à `../shared/schemas/trajectory.schema.json` : suite de
`(t, x, y, cap)` en repère LOCAL_ENU, indexés sur le temps de show (relatif à T0).

## Validation à la génération (non négociable)

- **Distance mini garantie** entre toute paire de drones à chaque instant
  (anti-collision *by design*) — marge ≥ `marge_separation_*` du profil de site.
- Trajectoires **dans le geofence** du site.
- **Vitesse/accélération** sous les bornes physiques (cf. `PhysicalBounds`).
- Positions de départ distinctes et atteignables avant `T0`.

## Outil

Deux pistes (à trancher) :

- **Blender** — keyframes 3D + plugin d'export vers le schéma trajectoire. Souple, gratuit.
- **Skybrush** — suite dédiée aux shows de drones (basée exactement sur ce modèle
  preload + exécution synchronisée). Plus direct, moins à coder.

Décision reportée à la roadmap étape 6 (passage à l'échelle). En attendant, les
trajectoires de test sont écrites à la main (voir `../trajectories/example/`).

## Statut

🟡 À implémenter — roadmap étape 6.
