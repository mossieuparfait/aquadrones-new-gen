# GCS — station sol

Supervision de la flotte. **Ne pilote jamais la navigation fine** : elle observe,
arme/désarme, distribue `T0`, et déclenche l'**e-stop**. Les drones restent autonomes.

## Composants

```
gcs/
├── backend/   FastAPI + MQTT (Mosquitto) : ingestion télémétrie, commandes, état flotte
└── ui/        Web React + Leaflet/Mapbox : carte temps réel, pré-flight, bouton STOP
```

## Responsabilités du backend

- **Télémétrie** : s'abonner à `aquadrones/telemetry/+`, agréger l'état de la flotte.
- **Commandes** : publier arme/désarme, `T0` de démarrage, **e-stop** (`aquadrones/cmd/estop`).
- **Cohérence inter-drones** : détecter un décalage en mode commun (signature de spoofing de zone)
  — voir `../docs/threat-model.md`.
- **Base RTK / NTRIP** : héberger ou relayer les corrections RTCM (NTRIP + radio).
- **Pré-flight** : vérifier que chaque drone a fix RTK, position de départ, batterie, horloge GPS.

## Ce qui ne transite jamais par la GCS

Les setpoints de position. La boucle de contrôle est embarquée (voir `../docs/ARCHITECTURE.md`).

## Statut

🟡 À implémenter — roadmap étape 4. Topics MQTT et schéma télémétrie déjà figés
(`../shared/schemas/telemetry.schema.json`).
