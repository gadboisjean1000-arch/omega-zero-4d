# « SGG_v2 n'est pas exécuté en Python »

**Statut :** `FAUX`  
**Emplacement d'origine :** fiche `MAT-08-PATTERNS-LAS`, champ `n_implique_pas`.

## Texte d'origine (intact)

« Un score SGG_v2 non normalisé (somme 1.20) ne constitue pas une métrique calibrée exécutée en Python. »

## Raison

`SGGv2Metric` dans `src/omega_zero/supela_math_core.py` évalue la forme brute (somme `6/5`) et la forme normalisée en `Fraction`. L'exécution locale existe. L'étalonnage statistique de terrain, lui, n'est pas fourni : ce second point reste `NON_VERIFIABLE`, il ne rend pas la phrase entière vraie.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `SGG-EXECUTE`).
