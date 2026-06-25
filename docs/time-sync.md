# Synchronisation temporelle

La fiabilité du show repose sur une **horloge commune indépendante du réseau**. On utilise le
**temps GPS absolu**, disponible sur chaque drone via le GNSS.

## Pourquoi le temps GPS

- Le récepteur GNSS fournit un signal **PPS (Pulse Per Second)** discipliné sur le temps GPS,
  précis au **µs** sur tous les drones simultanément — sans aucun échange réseau.
- Toutes les trajectoires sont **indexées sur ce temps absolu**, pas sur un compteur local ni
  sur un « top départ » réseau (qui aurait latence + jitter).

## Modèle d'exécution

1. **Avant le show** : chaque drone reçoit sa trajectoire (t relatif au début du show) + un `T0`
   (instant GPS absolu de démarrage), broadcasté par la GCS.
2. **Pré-flight** : chaque drone vérifie qu'il a une horloge GPS valide et synchronisée.
3. **Exécution** : à chaque tick local, le drone lit `t_show = t_gps_courant - T0`, calcule le
   point cible de sa trajectoire à `t_show` (interpolation), et l'envoie au FC.
4. **Robustesse** : si le réseau tombe après réception de `T0`, le show se déroule quand même —
   chacun connaît `T0` et son horloge GPS.

## Que faire en cas de perte du temps GPS ?

- Le PPS disparaît rarement seul (corrélé à une perte GNSS). Le companion **maintient une horloge
  locale disciplinée** (dernier PPS + oscillateur) avec une **dérive bornée** sur quelques secondes.
- Au-delà de la borne sans re-synchro → on traite l'indexation temporelle comme non fiable
  (cohérent avec la [politique de dégradation](degradation-policy.md)).

## Démarrage & pré-positionnement

- Les drones doivent être à leur **position de départ** (à la marge près) avant `T0`. Vérifié au
  pré-flight via le positionnement (RTK/UWB).
- `T0` est choisi avec une marge confortable après l'arme de toute la flotte.

## À implémenter (`companion/.../time_sync.py`)

- Lecture du temps GPS via MAVLink (`SYSTEM_TIME` / `TIMESYNC`) ou PPS direct sur le companion.
- Conversion temps GPS ↔ temps de show (`t_show = t_gps - T0`).
- Surveillance de la fraîcheur du PPS et de la dérive de l'horloge locale.
