# Load(C) = max(Bytes, Objects, Edges, Latency)

**Statut :** `FAUX`  
**Emplacement d'origine :** fiche `MAT-03-REVIDAGE-LOAD`, formulation brute.  
**Pointeur :** la formule exécutée est le maximum de quatre rapports à des limites déclarées. Elle remplace l'énoncé faux dans la fiche ; cet énoncé faux est conservé ici.

## Texte d'origine (intact)

`Load(C) = max(Bytes, Objects, Edges, Latency) ≥ 0.80 ; PREPARE → VERIFY → COMMIT → CLEAN`

## Raison

Octets, cardinalités et millisecondes ne sont pas commensurables. `Container.compute_load` calcule `max(used/limit)` sur quatre rapports. Contre-exemple : 100 octets, 0 objet, 0 arête, latence nulle, limites 10_000, 100, 100, 1000. Le maximum brut vaut 100 ≥ 0,80 (saturé selon la formule publiée) alors que tous les rapports valent au plus 0,01 (non saturé dans le code).

**Preuve reproductible :** `scripts/verify_claims.py` (claim `LOAD-BRUT`).
