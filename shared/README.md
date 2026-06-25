# Shared — schémas & contrats communs

Contrats partagés entre companion, GCS et authoring. Source de vérité unique pour
les formats échangés. Toute évolution est versionnée ici.

| Schéma | Décrit | Produit par | Consommé par |
|---|---|---|---|
| `schemas/trajectory.schema.json` | Trajectoire d'un drone (t, x, y, cap) | authoring | companion (`show_player`) |
| `schemas/site_profile.schema.json` | Profil de site (sources, ancres, radio régionale, geofence, politique) | prépa terrain | companion, GCS |
| `schemas/telemetry.schema.json` | Trame de télémétrie de santé | companion | GCS |
| `schemas/messages.schema.json` | Messages protocole (command, heartbeat, preflight, ack, event) | GCS ↔ companion | les deux |

Le protocole complet (canaux, séquence, sécurité) : [`../docs/protocol.md`](../docs/protocol.md).

Repère par défaut des positions : **LOCAL_ENU** (East-North-Up), ancré sur le point
de référence géoréférencé du site. Voir `../docs/ARCHITECTURE.md` §10.
