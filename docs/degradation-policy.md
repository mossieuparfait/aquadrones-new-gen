# Politique de dégradation gracieuse

Le comportement du drone est piloté par le **niveau de confiance de position** (sortie de la
fusion), **pas** par une source en dur. Principe : un drone qui ralentit et se fige proprement
vaut mille fois mieux qu'un drone qui fonce sur une position fausse.

## Niveaux de confiance → comportement

| Niveau | Condition de position | Comportement | Vitesse | Marge séparation |
|---|---|---|---|---|
| **NOMINAL** | RTK fix cm (cohérent) **ou** repère local UWB solide | Choré pleine vitesse, tolérances serrées | 100 % | nominale |
| **DEGRADED** | RTK *float*, ou UWB seul, ou sources légèrement incohérentes | Choré ralentie, marges élargies | réduite | élargie |
| **DEAD_RECKONING** | Trou bref : IMU seule, recalage récent | Maintien cap/vitesse, **compte à rebours** | gel/lente | gel |
| **NO_TRUST** | Aucune position de confiance, ou spoof détecté, ou compte à rebours IMU expiré | **Arrêt contrôlé** (hold/dérive), flag au sol | 0 | — |
| **ESTOP** | Commande e-stop reçue | Arrêt immédiat / RTH selon config site | 0 | — |

## Transitions

- Toute **incohérence détectée** (cf. [threat-model](threat-model.md)) déclasse la source fautive
  avant de déclasser le niveau global.
- **DEAD_RECKONING** est borné dans le temps (`max_dead_reckoning_s`, profil de site) : sans
  recalage absolu avant expiration → **NO_TRUST**.
- Les transitions sont **hystérétiques** : on ne remonte en NOMINAL qu'après stabilité confirmée,
  pour éviter le papillonnement.
- **NO_TRUST** est sûr par conception (état stationnaire sur l'eau). Ce n'est pas une urgence
  paniquée — c'est le filet de sécurité assumé.

## Failsafes hérités d'ArduPilot (toujours actifs en parallèle)

- **Geofence** dur autour de la zone (appliqué par la source la plus fiable disponible).
- **Batterie basse** → return-to-home / hold selon config.
- **Perte de la liaison FC↔companion** → hold.

## Paramètres (définis par profil de site)

```yaml
politique_degradation:
  max_dead_reckoning_s: 3.0      # durée max sur IMU seule avant NO_TRUST
  vitesse_degraded_ratio: 0.4    # fraction de la vitesse nominale en DEGRADED
  marge_separation_nominale_m: 2.0
  marge_separation_degraded_m: 4.0
  hysteresis_remontee_s: 2.0     # stabilité requise avant retour NOMINAL
  action_no_trust: hold          # hold | drift | rth
  action_estop: hold             # hold | rth
```
