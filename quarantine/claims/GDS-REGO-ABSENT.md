# `policies/gds_invariants.rego` (13/13) dans ce dépôt

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md`, ligne Zero-Trust, et `SECURITY.md`.  
**Pointeur vivant :** `Déplacé en quarantaine : quarantine/claims/GDS-REGO-ABSENT.md (statut : FAUX)`

## Texte d'origine (intact)

« Règles Rego v1 anti-cross-tenant, révocations d'agents exclues, déduplication de votes, anti-rejeu temporel (15 min) | `policies/gds_invariants.rego` (13/13) & `omega_zero_invariants.rego` (31/31) | ✅ Prouvé (OPA) »

Et dans `SECURITY.md` : « bloquant tout accès hors cible ou inter-tenant (`policies/gds_invariants.rego`, `policies/omega_zero_invariants.rego`). »

## Raison

`policies/gds_invariants.rego` n'existe pas dans ce dépôt. Le fichier `policies/omega_zero_invariants.rego` existe, et `tests/rego/omega_zero_invariants_test.rego` contient 31 règles de test : ce compte-là est un fait de fichier, pas une preuve de cloisonnement zero-trust. Le « 13/13 » local est faux.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `GDS-REGO-ABSENT`).
