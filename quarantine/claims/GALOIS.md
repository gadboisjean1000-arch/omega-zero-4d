# « Borne de Galois »

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md`, théorème 2.2, et le nom de LAW-04.  
**Pointeur vivant :** le treillis et la borne `Authority ≤ Proof` restent en place, statut `DEMONTRE`. Seule l'appellation est ici.

## Texte d'origine (intact)

« Théorème 2.2 (Borne d'autorité monotone — Loi `Authority(G) ≤ Proof(G)`) » était accompagné de « bornage et monotonie de Galois » et du titre de loi « Treillis Probatoire Complet G₀..G₄ et Borne de Galois ».

## Raison

Une connexion de Galois est une paire d'applications monotones adjointes. Le dépôt ne définit qu'une troncature `α(π, r) = min(max(0, r), π)`. Les inégalités `α ≤ π` et la monotonie en `π` sont vraies ; les appeler une borne de Galois est faux.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `GALOIS`).
