# LAW-12 — partition Classe A / Classe B

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/LOIS_PROUVEES_SUPELA.md` (ligne du tableau LAW-12) et `src/omega_zero/supela_laws.py` (`DiscreteClassBBounds.verify_all`, version d'origine dans le snapshot).  
**Pointeur vivant :** `Déplacé en quarantaine : quarantine/claims/LAW-12.md (statut : FAUX)`

## Texte d'origine (intact)

`4 Classe A isolées (Rice/Gödel/Turing) · 3 Classe B bornées (T_max, K-Lip, 0-effacement) + TZI Banach`

Statut publié : `PROUVE_LOCAL`. Preuve publiée : « 0 non-classifié résiduel ; convergence t≤100, K=2 Lipschitz, ops_irrev=0, TZI exact-power OK. »

Attributions d'origine :

- UNDEC-A1 « Conscience / intentionnalité interne d'un agent » fondée sur le « Théorème de Rice ».
- UNDEC-A2 « Complétude sémantique universelle du langage naturel » fondée sur « l'incomplétude de Gödel ».
- UNDEC-A3 « Optimalité globale absolue sur arbre infini » fondée sur « le problème de l'arrêt (Turing) ».
- B1 : `all((t_max - t) >= 0 for t in range(t_max + 1))`.
- B2 : `y = k_lip * x` puis comparaison à `k_lip * |x1-x2|`.
- B3 : `ops_irrev = 0` puis test `ops_irrev == 0`.
- `unclassified_residual_count: 0` écrit en constante.

## Raison

B1 est vrai pour tout entier `t_max >= 0` et ne lit aucun système : la suite `x_t = t` diverge et le contrôle reste vrai. B2 revérifie `|k x1 - k x2| = |k| |x1 - x2|`. B3 ne peut pas échouer. Le résidu « 0 » n'est pas mesuré.

Le théorème de Rice porte sur les propriétés sémantiques non triviales des fonctions partielles calculables, pas sur la conscience. L'incomplétude de Gödel ne dit pas que la complétude du langage naturel est indécidable. Le problème de l'arrêt n'est pas, sans réduction, l'optimalité globale sur un arbre infini.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `LAW-12`).
