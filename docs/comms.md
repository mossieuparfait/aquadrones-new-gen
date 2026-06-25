# Stratégie de communication

## Principe directeur

Les drones étant **autonomes pendant le show**, le réseau ne porte **aucun contrôle temps réel**.
Conséquence : on n'a pas besoin de débit, mais de **disponibilité**. On obtient cette disponibilité
par la **redondance multi-porteur**, pas par un lien unique.

> Le wifi 2,4/5 GHz et la 4G/5G sont **saturés** sur un site bondé (smartphones du public) — donc
> pas fiables seuls. Mais on ne les jette pas : ils restent des porteurs **best-effort** précieux
> quand le réseau est libre. On ajoute par-dessus un porteur **sub-GHz robuste** qui, lui, marche
> toujours. Aucun porteur n'est une dépendance.

## Transport multi-porteur avec bascule (décision figée)

Même principe que la couche de positionnement : **plusieurs porteurs, une couche d'abstraction,
bascule gracieuse, mapping par criticité.**

**Porteurs :**

| Porteur | Débit | En foule | Rôle |
|---|---|---|---|
| **Wifi** (local) | élevé | saturé | Primaire best-effort + **pré-chargement hors-show** |
| **4G/5G** | élevé | souvent saturé | Secondaire best-effort (longue portée) |
| **Sub-GHz 869,4** | faible | **robuste/immunisé** | **Secours permanent** |

**Couche d'abstraction transport** : expose des **canaux logiques** et les mappe sur un ou plusieurs
porteurs avec priorité + failover.

| Canal logique | Porteur préféré | Bascule | Note |
|---|---|---|---|
| **RTCM** | wifi/4G (NTRIP) | → sub-GHz (cadence réduite) | perte totale → RTK *float* → UWB/hold |
| **Télémétrie** | wifi/4G | → sub-GHz (allégée) | best-effort, dégradable |
| **Commandes** (arme, T0) | tous en parallèle | redondant | petit volume, on émet partout |
| **E-STOP heartbeat** | **sub-GHz dédié** | **jamais** wifi/4G | épinglé au lien robuste, indépendant |

Bénéfice : confort du haut débit **quand le réseau est libre**, garantie du sub-GHz **quand tout
sature**. Et perte de **tous** les porteurs ≠ perte du show (autonomie) : seules la supervision et
la fraîcheur RTCM se dégradent.

> **État actuel à remplacer** : le système utilise du **XBee en 2,4 GHz** — la pire bande en milieu
> bruité, d'où l'inutilité en foule. Le porteur de secours passe en **sub-GHz**. Choix du module
> *à trancher au banc* : **XBee SX 868 / 900HP** (garde l'API/mesh XBee, migration douce) **ou**
> **LoRa / SX126x** (multi-bandes 863–928, plus robuste, couche liaison à redévelopper).

## Budget de données pendant le show (~1 kbps utile)

| Flux | Sens | Débit | Criticité |
|---|---|---|---|
| **Corrections RTCM** | sol → flotte (**broadcast**) | ~0,5–2 kbps continu | haute (dégradable) |
| **Télémétrie santé** | drone → sol | qq centaines o @ 1–5 Hz | basse (best-effort) |
| **Commandes** (arme, T0) | sol → flotte | qq octets, rares | moyenne |
| **E-STOP / sécurité** | sol → flotte | qq octets, **heartbeat continu** | **vitale** |

Le seul gros transfert — **les trajectoires** — se fait **avant le show** (wifi ou câble, public
absent). Pendant le show, rien de volumineux ne circule, donc le sub-GHz bas-débit suffit en secours.

## RTCM = broadcast identique pour tous

Les corrections ne dépendent que de la **position de la base**, pas du rover → **elles sont les
mêmes pour toute la flotte**. Un **seul émetteur** au sol diffuse, tous les drones écoutent.
Parfait pour une liaison sub-GHz en diffusion.

## Découplage par criticité (décision)

Au-delà du choix du porteur, on sépare les canaux **par criticité** :

- **RTCM** → porteur préféré wifi/4G, **bascule sub-GHz** en cadence réduite. Perte totale → RTK
  passe en *float* → dégradation ; l'**UWB** (sur site, fréquence propre, immunisé au public) prend
  le relais. Non catastrophique.
- **Télémétrie** → best-effort, dégradable sans impact sécurité.
- **E-STOP** → **canal sub-GHz dédié, séparé du RTCM/télémétrie et jamais sur wifi/4G**, conçu en
  **fail-safe par heartbeat** (voir ci-dessous). C'est la seule fonction épinglée en dur à un
  porteur unique, parce qu'elle est vitale.

## E-stop : fail-safe par battement de cœur (décision figée)

Le sol émet **en continu** un signal « tout va bien » sur le canal sécurité dédié.

> **Si un drone n'entend plus le heartbeat → il se met en sécurité tout seul** (hold / RTH selon
> profil de site). Brouiller ou couper le lien **déclenche** la sécurité, il ne la *désactive*
> jamais.

C'est l'e-stop matériel **indépendant** du réseau IP de supervision. Idempotent, prioritaire sur
toute la logique de show (voir `companion/.../safety/estop.py` et `degradation-policy.md`).

- **Bande** : sub-GHz dédié, **selon le régime régional** (voir tableau ci-dessous). Exposé en
  théorie à un brouillage, mais le modèle heartbeat transforme tout brouillage en **arrêt sûr**,
  pas en perte de contrôle. La fonction la plus critique mérite le meilleur lien : en EU on lui
  dédie le canal 500 mW ; aux UAE, du spectre **licencié**.

## Matériel radio : multi-bandes + multi-régime, configurable par région (décision figée)

Le sub-GHz libre **n'est pas harmonisé mondialement** : la bande, la puissance ET le *régime*
(duty cycle / saut de fréquence / écoute-avant-émission) changent selon le pays. Chiffres
indicatifs — **à confirmer sur les textes en vigueur avant achat** (sources dans la conversation).

| Région | Bande libre | Puissance max | Régime | Note |
|---|---|---|---|---|
| **EU / CEPT** | 863–870 (canal haut **869,4–869,65**) | **500 mW** sur ce canal | **duty 10 %** | 25 mW / 1 % sur le reste de 868 |
| **USA / Canada** (FCC §15.247) | **902–928** | **1 W cond. / 4 W EIRP** | **FHSS/DTS** obligatoire, pas de duty | le plus permissif |
| **Inde** (WPC 2021) | **865–867** (⚠ pas 868) | **1–4 W ERP** | 200 kHz/canal | modules « EU 868 » illégaux |
| **Japon** (ARIB STD-T108) | **920,5–923,5** | **250 mW** (ou 20 mW) | **LBT** obligatoire | — |
| **Émirats / UAE** (TDRA SRD v5.0) | 870–875,8 et 915,2–920,8 | **25 mW seulement** | duty 1 % | → préférer une **licence** (cadre *Unmanned Aircraft Radio Systems* TDRA) |

Enseignements :
- **Un seul matériel** suffit avec un transceiver **863–928 MHz** (classe SX126x) : couvre EU,
  Inde (865), UAE (870/915), US (915), Japon/Corée (920). On ne change que la **config régionale**.
- Le firmware radio doit implémenter les **trois régimes** : `duty` (EU), `fhss` (US), `lbt` (JP).
- **UAE** : le SRD libre (25 mW) ne porte pas assez pour un site de show → voie **licenciée**, qui
  donne en prime du spectre propre pour le heartbeat e-stop.
- **Canal e-stop EU** = le 869,4–869,65 / 500 mW / 10 % (portée max pour la fonction vitale) ;
  le **RTCM** part alors sur un canal séparé (cadence réduite si nécessaire) — voir découplage ci-dessus.

→ La bande, la puissance et le régime actifs sont fixés par le bloc `radio` du **profil de site**
(voir `../shared/schemas/site_profile.schema.json`).

## Récapitulatif des liens

| Lien | Bande | Usage | Quand |
|---|---|---|---|
| Pré-chargement | wifi / câble | trajectoires, config | avant le show (public absent) |
| RTCM | sub-GHz selon région (voir tableau) | corrections cm, broadcast | pendant le show |
| Télémétrie | sub-GHz / LoRa | santé flotte | pendant le show |
| **E-STOP** | **sub-GHz dédié** (EU 869,5/500 mW ; UAE licencié) | heartbeat sécurité | **en permanence** |
| Supervision IP (optionnel) | wifi/4G si dispo | confort monitoring | best-effort, jamais critique |
