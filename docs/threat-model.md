# Matrice des menaces de positionnement

Distinguer **déni** (on perd la source, on le sait) de **tromperie** (la source ment en se
disant saine). La tromperie est le vrai danger : une fausse position *crue vraie* est pire
qu'une absence de position.

| Menace | Nature | Symptôme | Détection | Comportement |
|---|---|---|---|---|
| **Jamming GNSS** | Déni | Perte de fix, statut dégradé visible | Statut récepteur, perte de sats | Bascule UWB/IMU, dégradation (cf. politique) |
| **Spoofing GNSS** | Tromperie | Position plausible mais fausse, statut « OK » | **Incohérence vs IMU/UWB**, gating innovation, flags récepteur, mode commun flotte | Débrancher le GNSS, repère local, ou stop contrôlé |
| **Fix « délirant »** (multipath, dérive RTK) | Tromperie partielle | Saut/bruit anormal | Bornes physiques (vitesse/accél.), innovation EKF | Rejet de la mesure, recalage prudent |
| **RTCM corrompu/malveillant** | Tromperie | Corrections aberrantes | Sanity-check corrections, divergence vs autres sources, lien authentifié | Rejet, base de secours |
| **Perte lien correction** | Déni | RTK passe en *float* | Statut RTK | Pas de pilotage cm aveugle → vitesse réduite |
| **Perte réseau (wifi/4G)** | Déni (supervision) | Plus de télémétrie/commande sol | Heartbeat MQTT | **Le show continue** (autonome), flag levé |
| **Perte UWB** | Déni | Ancres hors portée/occultées | Timeout provider | Retour RTK+IMU, dégradation si GNSS aussi absent |
| **Dérive IMU** | Erreur intrinsèque | Estime qui part sans recalage | Durée depuis dernier recalage absolu | Borne de temps → stop si pas de recalage |

## Défenses transverses (par ordre de puissance)

1. **Cross-validation inter-sources** — la confiance se mérite par cohérence. Une source isolée
   qui contredit IMU + UWB est rejetée, même avec un beau statut « fix ».
2. **IMU = vérité-terrain court terme** — inspoofable de l'extérieur ; tout saut absolu non
   ressenti par l'inertiel est suspect.
3. **Gating physique** — bornes de vitesse/accélération réalistes pour un bateau ; rejet immédiat
   du non-physique.
4. **Repère local (UWB)** — exécuter le show relativement à des ancres locales = immunité au
   spoofing GNSS absolu. Le GNSS n'ancre le repère qu'au départ, une fois vérifié sain.
5. **Cohérence inter-drones (GCS)** — un décalage en mode commun de toute la flotte trahit un spoof
   de zone.
6. **Liens redondants & authentifiés** — RTCM via NTRIP + radio ; corrections jamais appliquées
   aveuglément.
7. **Filet ultime : arrêt contrôlé** — sur l'eau, se figer/dériver lentement est sûr. On ne choisit
   jamais entre « foncer sur une position douteuse » et « tomber ».

## Règle d'or

> Le geofence et toute commande de navigation sont appliqués par **la source la plus fiable
> disponible à l'instant T** — jamais par une source suspecte.
