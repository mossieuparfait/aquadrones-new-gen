# Matrice des sources de position

Chaque source est un **provider** enfichable dans la couche d'abstraction
(`companion/aquadrones_companion/positioning/`). Aucune n'est une dépendance critique.
Le module de **fusion** arbitre par cohérence, pas par statut auto-déclaré.

## Tableau de synthèse

| Source | Type | Précision | Portée / condition | Rôle | Inspoofable | Activation |
|---|---|---|---|---|---|---|
| **RTK GNSS** | Absolu monde | ~1–2 cm (fix) | Ciel dégagé, lien RTCM | **Nominal** | ❌ (jamming/spoof) | Toujours (si dispo) |
| **UWB** | Absolu local | ~10 cm | Ancres autour, ≤ ~100–150 m | Secours + **arbitre anti-spoof** | ✅ (local, RF large bande) | Par site (berges access.) |
| **IMU** | Relatif inertiel | dérive | — (toujours) | **Vérité court terme**, comble les trous | ✅ (inertiel) | Toujours active |
| **LiDAR** | Relatif/SLAM | ~cm | **Bassin fermé** seulement | Provider faible poids | ✅ (passif) | Par site (bassin fermé) |
| **Cap double-antenne** | Cap absolu | < 1° | 2 antennes espacées | Cap fiable (vs magnéto) | ❌ mais robuste | Toujours (si dispo) |

## Détail par source

### RTK GNSS — nominal
- Récepteur **multi-bandes / multi-constellations** (ZED-F9P).
- Corrections RTCM3 depuis une **base RTK locale** (ZED-F9P en base), diffusées par
  **NTRIP (4G) + radio locale en secours** — lien redondant obligatoire.
- **Ne jamais piloter en aveugle sur du *float*** : sans fix cm, on dégrade le comportement.
- Faiblesses : multipath sur l'eau (quasi-miroir RF), perte du lien de correction, jamming, spoofing.

### UWB — secours local & arbitre anti-spoofing
- Ancres en périphérie (berges, mâts, **surélevées** anti-reflet eau), **géoréférencées au RTK**
  lors de la prépa → repère local cohérent avec le monde GNSS.
- Donne une **référence absolue locale inspoofable par RF** → permet de *détecter* un spoof GNSS,
  pas seulement de survivre au jamming.
- Limites : géométrie (GDOP) à soigner ; portée ~100–150 m ; **partage TDMA du canal** → le taux
  par tag baisse avec 20–50 drones (à dimensionner par slotting).
- Systèmes : Marvelmind (intégré ArduPilot "beacon", le plus simple) ou DW3000/Qorvo (custom, coût).

### IMU — vérité court terme, toujours active
- Accéléro + gyro (+ magnéto). Mesure le mouvement **de l'intérieur**, sans rien d'externe.
- **Inspoofable** à distance → référence pour détecter une position GNSS aberrante
  (saut non ressenti par l'inertiel = source qui ment).
- **Dérive** : seule, ne suffit pas durablement. Comble les trous entre deux recalages absolus.
- Intégrée au FC / fusionnée par l'EKF3.

### LiDAR — optionnel, bassins fermés uniquement
- **Inadapté à l'eau libre** : surface sans features (IR spéculaire/absorbé), géométrie unilatérale
  près d'une berge, environnement dynamique (vagues/reflets), portée limitée.
- **Utile seulement en bassin fermé** (berges/parois tout autour, dans la portée) → config
  « pièce d'aspirateur », SLAM exploitable comme secours GNSS-indépendant.
- Rôle séparé possible : **détection d'obstacle courte portée** (sécurité), à mettre en concurrence
  avec radar/ToF — ce n'est *pas* de la localisation.
- Verdict : provider **faible poids**, activé par profil de site, jamais une baseline.

### Cap (heading)
- **RTK moving-baseline (double antenne)** privilégié : sur un bateau lent, le magnétomètre est
  perturbé et le cap GPS est bruité à basse vitesse. Le cap fiable est critique pour les formations.

## Principe de fusion (cf. `positioning/fusion.py`)

1. Chaque provider publie une `PositionFix` + une **confiance**.
2. **Cross-validation** : on compare les sources entre elles et à la **prédiction IMU**.
3. **Gating physique** : rejet des mesures impliquant une vitesse/accélération impossible
   (un bateau ne se téléporte pas).
4. **Cohérence inter-drones** (au sol/GCS) : un décalage en mode commun de toute la flotte = anomalie.
5. Sortie : estimation fusionnée + **niveau de confiance global** → pilote la
   [politique de dégradation](degradation-policy.md).
6. Quand un repère local (UWB) est disponible, la chorégraphie tourne **en repère local**
   → immunité au spoofing GNSS absolu.
