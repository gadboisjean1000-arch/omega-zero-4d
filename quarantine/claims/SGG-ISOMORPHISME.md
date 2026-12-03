# Isomorphisme d'ordre de SGG_v2 sur [0,1]^5

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md`, section 5.  
**Pointeur :** les identités de poids `6/5` et `(5/6)·SGG_raw` restent en place, statut `DEMONTRE`.

## Texte d'origine (intact)

« Propriété : comme 5/6 > 0, l'application SGG_raw ↦ SGG_norm est un isomorphisme d'ordre strict sur [0,1]^5 et garantit SGG_norm ∈ [0, 1]. »

## Raison

La multiplication par `5/6` est une bijection strictement croissante entre les scores scalaires. Elle n'est pas un isomorphisme d'ordre du produit `[0,1]^5`. Contre-exemple : `(1,0,0,0,0)` et `(0,1,0,0,0)` sont incomparables pour l'ordre produit, et l'application n'envoie pas un 5-uplet sur un 5-uplet.

L'encadrement `SGG_norm ∈ [0,1]` pour des composantes dans `[0,1]`, lui, est démontré.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `SGG-ISOMORPHISME`).
