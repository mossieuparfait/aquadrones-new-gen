# Protocole GCS ↔ drone

Spécifie les messages échangés entre le serveur Ground Control (②) et les drones (①).
S'appuie sur le **transport multi-porteur** ([`comms.md`](comms.md)) et le **temps GPS commun**
([`time-sync.md`](time-sync.md)).

## Principes

1. **Pas de setpoints sur le réseau.** Le protocole porte supervision, RTCM, commandes
   d'orchestration et sécurité — **jamais** la navigation fine (locale au drone).
2. **Canaux logiques, pas porteurs.** Le protocole définit des *canaux logiques* ; la couche
   transport les mappe sur wifi/4G/sub-GHz avec bascule.
3. **Deux encodages, mêmes messages.** Verbeux **JSON/MQTT** sur porteur IP (richesse) ; **binaire
   compact** sur sub-GHz (étroit, duty cycle). Les messages critiques ont *toujours* une forme binaire.
4. **Le temps GPS est le nonce.** Chaque trame critique embarque `t_gps` ; le drone la rejette si
   le MAC est invalide **ou** si `t_gps` s'écarte trop de son horloge GPS locale → authenticité
   **et** anti-rejeu en un seul mécanisme, sans état partagé.

## Canaux logiques

| Canal | Sens | Porteur préféré | Bascule | Cadence | Fiabilité |
|---|---|---|---|---|---|
| **mission** (bulk) | ↓ | wifi/câble | — | pré-show | fiable + checksum |
| **rtcm** | ↓ broadcast | wifi/4G (NTRIP) | sub-GHz (réduit) | ~1 Hz | best-effort |
| **command** | ↓ uni/broadcast | tous en parallèle | redondant + ACK | événementiel | **fiable (ACK via télémétrie)** |
| **telemetry** | ↑ | wifi/4G | sub-GHz (allégée) | 1–5 Hz | best-effort |
| **event/alert** | ↑ | wifi/4G | sub-GHz | événementiel | best-effort, répété |
| **safety heartbeat** | ↓ broadcast | **sub-GHz dédié** | **aucune** (épinglé) | 5–10 Hz | non acquitté, **fail-safe par absence** |

## Adressage & enveloppe

- **drone_id** : 1 octet (≤ 255 drones ; `0xFF` = broadcast).
- **Enveloppe binaire (sub-GHz)** :

| Champ | Taille | Rôle |
|---|---|---|
| `ver:4 / type:4` | 1 o | version protocole + type de message |
| `target` | 1 o | drone_id ou `0xFF` |
| `t_gps_ms` | 8 o | temps GPS (ms depuis l'époque GPS) — fraîcheur/anti-rejeu |
| `payload` | n o | selon le type |
| `mac` | 4 o | HMAC-SHA256 tronqué sur (header+payload), clé de flotte |

  (le CRC de lien est assuré par la couche radio.)
- **Enveloppe JSON (MQTT)** : `{ "type", "target", "t_gps_ms", ...payload, "mac" }`.

## Catalogue des messages

### Descendant — orchestration (canal `command`)
| Type | Payload | Effet |
|---|---|---|
| `MISSION_PUSH` | trajectoire (bulk, IP) | charge la choré ; drone valide vs schéma |
| `ARM` / `DISARM` | — | arme/désarme le FC |
| `SET_T0` | `t0_gps_ms` (8 o) | fixe l'instant absolu de démarrage → COUNTDOWN |
| `SET_MODE` | `mode` | GUIDED/HOLD/… (debug/prépa) |
| `RTH` | — | return-to-home |
| `ABORT` | — | arrêt immédiat (redondant avec heartbeat=STOP) |

Toutes authentifiées (MAC + fraîcheur). **Idempotentes**. ACK implicite : le drone reflète son
état dans la télémétrie ; la GCS retransmet tant que l'état attendu n'est pas atteint (broadcast
sub-GHz = pas d'ACK par nœud → on répète + on observe la télémétrie).

### Descendant — sécurité (canal `safety heartbeat`)
`SAFETY_HEARTBEAT`, broadcast à 5–10 Hz sur sub-GHz dédié :

| Champ | Taille | Valeurs |
|---|---|---|
| `permit` | 1 o | `RUN` / `HOLD` / `STOP` |
| `show_state` | 1 o | IDLE/ARMED/COUNTDOWN/RUNNING/ENDED |

Sémantique détaillée plus bas.

### Descendant — corrections (canal `rtcm`)
`RTCM_FRAME`, broadcast : `frag_idx / frag_total` + octets RTCM3 (fragmentation si la trame dépasse
la charge utile du porteur). RTCM3 a son propre CRC24Q ; MAC optionnel (la fusion de position
cross-valide de toute façon).

### Montant — télémétrie & événements
- `TELEMETRY` (canal `telemetry`) : forme JSON riche sur IP (voir
  [`telemetry.schema.json`](../shared/schemas/telemetry.schema.json)) ; forme **binaire compacte**
  sur sub-GHz (sous-ensemble : `id, t_gps, x, y, heading, confidence, action, battery, rtk_status`,
  enums sur 1 o).
- `PREFLIGHT_STATUS` : prêts/pas prêts par item (mission_ok, rtk_fix, clock_synced, at_start, battery).
- `MISSION_ACK` : checksum de la trajectoire reçue.
- `EVENT` / `ALERT` : hors-geofence, spoof détecté, sources rejetées, batterie, perte de porteur.

## Séquence d'un show

```
GCS                                   DRONES (×N)
 │  MISSION_PUSH (IP, bulk)  ───────▶  valide, charge
 │  ◀─────────────────────  MISSION_ACK (checksum)
 │                                     publie PREFLIGHT_STATUS (boucle)
 │  [gate pré-flight: tous verts ?]    mission_ok · rtk_fix · clock · at_start · batt
 │  ARM (broadcast, ×répété) ───────▶  arme FC → ARMED   (confirme via télémétrie)
 │  SET_T0(t0_gps) (broadcast)──────▶  → COUNTDOWN
 │  heartbeat permit = RUN  ════════▶  (flux continu 5–10 Hz)
 │                                     à t_gps ≥ T0 ET permit=RUN ET heartbeat frais → RUNNING
 │  ◀═══════ TELEMETRY (continu) ═══   exécute la choré (companion→FC, local)
 │                                     fin de trajectoire → ENDED → hold/RTH (profil)
 │  [STOP opérateur à tout moment]
 │  heartbeat permit = STOP + ABORT ▶  → CONTROLLED_STOP / RTH
```

## Machine à états du drone

```
BOOT → IDLE → MISSION_LOADED → PREFLIGHT_OK → ARMED → COUNTDOWN → RUNNING → ENDED
                                                                     │
        (transverse, prioritaire) ── SAFE_HOLD ◀── perte heartbeat / permit≠RUN / NO_TRUST
                                   └─ ESTOP    ◀── permit=STOP / ABORT
```

- `SAFE_HOLD` et `ESTOP` priment sur tout (voir [`degradation-policy.md`](degradation-policy.md)).
- Sortie de `SAFE_HOLD` possible (retour permit=RUN + position de confiance + hystérésis) ; sortie
  d'`ESTOP` seulement par réarmement explicite au sol.

## Sémantique du heartbeat de sécurité (décision figée)

Le sol diffuse en continu (5–10 Hz, sub-GHz) un `SAFETY_HEARTBEAT` portant `permit`. Le drone
n'exécute la choré **que si** :

1. **MAC valide** (clé de flotte) **et**
2. **`t_gps` frais** (|t_gps − horloge_locale| < `freshness_window`, ex. 300 ms) — bloque le rejeu **et**
3. **`permit == RUN`** **et**
4. **heartbeat reçu il y a < `grace` ms** (ex. 500 ms = quelques battements manqués tolérés).

Sinon → **SAFE_HOLD**. Conséquences voulues :

- **Brouiller / couper le sub-GHz** → plus de heartbeat → **mise en sécurité autonome** (l'attaque
  *déclenche* la sécurité, ne la désactive jamais).
- **Distinction clé avec l'autonomie** : le show ne dépend **pas** du réseau de **données**
  (wifi/4G/télémétrie peuvent tomber, la choré continue). Il dépend **volontairement** du **lien de
  sécurité** le plus robuste (sub-GHz 500 mW) : si on perd la capacité d'arrêt d'urgence près du
  public, **on ne doit pas continuer**. Grâce (grace period) + hystérésis évitent qu'un micro-trou
  fige toute la flotte.

## Sécurité

- **Clé symétrique de flotte** provisionnée avec la mission (pré-show). **MAC** (HMAC-SHA256 tronqué
  4 o) sur toute trame `command` et `safety heartbeat`.
- **Anti-rejeu = le temps GPS** : `t_gps` embarqué + fenêtre de fraîcheur. Pas besoin de compteur
  d'état partagé ; on réutilise l'horloge commune.
- **Asymétrie de risque** (à garder en tête) : un faux `STOP` est *sûr* (il arrête) → tolérable ;
  un faux `RUN`/`ARM` est *dangereux* → MAC **obligatoire** sur ces messages, et le rejeu d'un vieux
  `RUN` est bloqué par la fenêtre de fraîcheur.
- **RTCM** : MAC optionnel ; la cross-validation de position (IMU/UWB, gating physique) reste le
  filet contre des corrections forgées.

## Fiabilité / QoS par canal

| Canal | Mécanisme |
|---|---|
| `command` | retransmission redondante (multi-porteur) jusqu'à ACK observé en télémétrie ; idempotent |
| `safety heartbeat` | broadcast haute cadence, non acquitté, fail-safe par absence |
| `rtcm` | broadcast continu, non acquitté ; perte → RTK float → UWB/hold |
| `telemetry` / `event` | best-effort ; events répétés quelques fois |
| `mission` | transfert fiable (TCP/HTTP) + checksum + `MISSION_ACK` |

## Carte des topics MQTT (porteur IP)

```
aquadrones/mission/{drone_id}      ↓  push trajectoire (ou HTTP)
aquadrones/cmd/{drone_id}          ↓  commande unicast
aquadrones/cmd/all                 ↓  commande broadcast
aquadrones/rtcm                    ↓  corrections (broadcast)
aquadrones/safety/heartbeat        ↓  miroir IP du heartbeat (monitoring ; l'autorité reste sub-GHz)
aquadrones/telemetry/{drone_id}    ↑  télémétrie (retained = dernier état)
aquadrones/event/{drone_id}        ↑  alertes
aquadrones/preflight/{drone_id}    ↑  état pré-flight
```

## Schémas

Encodage JSON/IP des messages : [`../shared/schemas/messages.schema.json`](../shared/schemas/messages.schema.json)
(télémétrie : [`telemetry.schema.json`](../shared/schemas/telemetry.schema.json)). L'encodage binaire
compact sub-GHz dérive des mêmes champs (voir « Adressage & enveloppe »).

## Politique de sécurité (VALIDÉE)

✅ **Gate RUN par heartbeat** — décision figée : le show s'exécute **uniquement** tant que le
heartbeat de sécurité est reçu (frais, MAC valide) **et** `permit == RUN`. La choré ne dépend pas du
réseau de **données**, mais **volontairement** du **lien de sécurité** le plus robuste : perdre la
capacité d'arrêt d'urgence près du public ⇒ ne pas continuer. Grace period + hystérésis amortissent
les micro-trous. (L'alternative « autonomie totale après T0 » est écartée : pas de kill-switch en vol.)

## Points à confirmer

- Taille de `drone_id` (1 o = 255 max ; large pour 20–50).
- Valeurs exactes `freshness_window` / `grace` / cadence heartbeat → à régler au banc.
- Encodage binaire compact définitif (CBOR vs trames sur-mesure) pour le sub-GHz.
