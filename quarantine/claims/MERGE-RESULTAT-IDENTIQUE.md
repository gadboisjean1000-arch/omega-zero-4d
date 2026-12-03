# Merge* : résultat identique pour toute permutation

**Statut :** `FAUX`  
**Emplacement d'origine :** fiche `MAT-05-MERGE-STAR`, champ « implique », et `FORMALISATION_MATHEMATIQUE_UNIFIEE.md` section 7.  
**Pointeur :** l'énumération des 24 permutations sur la projection (autorité, provenance, contradictions par delta) reste un fait de test pour ces quatre deltas. Elle ne prouve pas l'identité de l'état complet.

## Texte d'origine (intact)

« Résultat de fusion identique quelles que soient les permutations d'arrivée réseau. » (`PROUVÉ`)

« lorsque la fusion de deltas compatibles opère comme un demi-treillis commutatif associatif idempotent augmenté d'un état absorbant conservé ⊥_conflit (cas C-001), le résultat est invariant sous l'ensemble du groupe symétrique S_n (n! permutations), généralisant la vérification exhaustive des 4! = 24 permutations »

## Raison

Pour les deltas L1..L4 du test E3, l'historique `MERGE_DELTA` suit l'ordre d'arrivée. Les permutations `(L1,L2,L3,L4)` et `(L4,L3,L2,L1)` produisent des listes d'historique distinctes. L'état complet n'est donc pas invariant. Le lemme « une opération commutative et associative est invariante par permutation » est vrai et ne s'applique pas tel quel à cet historique.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `MERGE-HISTORIQUE`).
