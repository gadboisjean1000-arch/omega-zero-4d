# Entropie GENERIC strictement positive

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md`, section 4, et l'ancienne docstring de `canonical_3d_damped_oscillator`.  
**Pointeur :** l'implication `dE/dt = 0` et `dS/dt ≥ 0` en dimension finie reste en place, statut `DEMONTRE`.

## Texte d'origine (intact)

« Ce système vérifie l'identité de Jacobi (L constante), L ≠ 0, M ≠ 0, M ⪰ 0, L∇S = 0, M∇E = 0, Ė = 0 identiquement et Ṡ = γ p² / T₀ > 0 strictement. »

Docstring d'origine : « dS/dt = gamma*p^2/T_0 > 0 ».

## Raison

Pour `p = 0`, `γ > 0` et `T_0 > 0`, `dS/dt = 0`, qui n'est pas strictement positif. L'inégalité large reste vraie. L'exemple numérique `p = 0.8`, `T_0 = 2`, `γ = 0.5` donne bien `0.16 > 0` : c'est un point, pas un quantificateur universel.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `GENERIC-STRICT`).
