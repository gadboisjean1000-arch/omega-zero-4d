# Rapport de vérification des affirmations Supela

Vérification locale du 2026-12-03. Aucune affirmation fausse ou non démontrée n'a été effacée : son texte d'origine est dans `quarantine/`, et l'emplacement vivant porte un pointeur. Le contenu `DEMONTRE` est resté en place. Il n'y a pas de certification externe, ni de signature nouvelle.

La reproduction est `python scripts/verify_claims.py --check` (SymPy, `Fraction`, contre-exemples exécutés).

Inventaire de ce rapport : 43 affirmations. DEMONTRE = 18, FONCTIONNEL_NON_PROUVE = 5, CONJECTURE = 3, FAUX = 12, NON_VERIFIABLE = 5.

## Tableau

| Affirmation | Emplacement | Statut | Preuve |
|---|---|---|---|
| MAT-00-K — K_t ⊆ K_{t+1} et reset de C conserve K pour SupelaStateTuple | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : union et copie |
| MAT-00-PI0 — Π₀(Π₀(S)) = Π₀(S) sur le dataclass, y compris dropped_provisional | `src/omega_zero/projection.py` | `DEMONTRE` | scripts/verify_claims.py : égalité après correction |
| MAT-01-TREILLIS — G0≺…≺G4 avec min/max est un treillis borné fini (125 triplets) | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : verify_proof_lattice_axioms |
| MAT-01-AUTORITE — α(π,r)=min(max(0,r),π) ≤ π et monotone en π | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : boucle entière |
| GALOIS — Cette borne est une connexion de Galois | `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md` | `FAUX` | quarantine/claims/GALOIS.md |
| VR-FRACTAL — Δ_eff est la moyenne harmonique pondérée et Δ_min ≤ Δ_eff ≤ Δ_max | `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md` | `DEMONTRE` | scripts/verify_claims.py : sympy + échantillon |
| GENERIC-FINI — L antisymétrique, M symétrique PSD, dégénérescences ⇒ dE/dt=0 et dS/dt≥0 | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : sympy, oscillateur 3D |
| GENERIC-STRICT — dS/dt = γ p²/T0 > 0 pour tout p | `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md` | `FAUX` | quarantine/claims/GENERIC-ENTROPIE-STRICTE.md ; contre-exemple p=0 |
| SGG-POIDS — Somme brute 6/5 et SGG_norm=(5/6)·SGG_raw, somme 1 | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : Fraction |
| SGG-ISOMORPHISME — Isomorphisme d'ordre du cube [0,1]^5 | `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md` | `FAUX` | quarantine/claims/SGG-ISOMORPHISME.md |
| SGG-EXECUTE — SGG_v2 n'est pas exécuté en Python | `docs/constitution/fiches/MAT-08-PATTERNS-LAS.yaml` | `FAUX` | quarantine/claims/SGG-NON-EXECUTE.md |
| GRPO-GRADIENT — Sur la politique softmax jouet, L(θ_old)=0 et ∇L≠0 | `src/omega_zero/grpo_bridge.py` | `DEMONTRE` | scripts/verify_claims.py : symbole + différences finies |
| REWARD-HORS-CODE — Reward(x) ⇏ Vérité(x) comme théorème hors du pont | `docs/constitution/fiches/MAT-07-REWARD-NOT-TRUTH.yaml` | `CONJECTURE` | Le pont refuse la promotion ; cela ne démontre pas une thèse épistémique générale |
| LAW-03 — Capteur muet ⇒ sortie 3, divergence ⇒ 1, concordance ⇒ 0 | `src/omega_zero/supela_laws.py` | `DEMONTRE` | scripts/verify_claims.py : trois branches |
| LAW-05 — (capacité ∧ permission ∧ preuve ∧ signature) sans humain ne promeut pas | `src/omega_zero/supela_laws.py` | `DEMONTRE` | scripts/verify_claims.py : contre-exemple booléen |
| LAW-06 — Dégel équivaut aux quatre prédicats du ThawConditionGate | `src/omega_zero/supela_laws.py` | `DEMONTRE` | scripts/verify_claims.py |
| LAW-07 — R* restaure l'état cible et allonge le journal ; UPDATE/DELETE SQLite bloqués | `src/omega_zero/supela_laws.py` | `DEMONTRE` | scripts/verify_claims.py |
| LAW-12 — Trois bornes de classe B prouvées et quatre indécidables via Rice, Gödel, Turing | `src/omega_zero/supela_laws.py` | `FAUX` | quarantine/claims/LAW-12.md |
| TZI-SCALAIRE — Borne k* du retour strict pour d_{k}≤κ^k d0 | `src/omega_zero/supela_math_core.py` | `DEMONTRE` | scripts/verify_claims.py : κ=0.9, θ=0.81 ⇒ k*=3 |
| TZI-SUPELA — Cette borne est le théorème du zéro de Supela | `docs/constitution/fiches/MAT-00-ZERO-INT.yaml` | `CONJECTURE` | Extension candidate ; CONTR-Z0-TENSION reste ouverte |
| AABB — Recouvrement, couverture et trou d'aire pour des rectangles en degrés | `src/omega_zero/supela_laws.py` | `DEMONTRE` | scripts/verify_claims.py |
| GEO-ISO — Topologie géodésique et conformité ISO 19115-1 / ISO 19139 | `src/omega_zero/supela_laws.py` | `FAUX` | quarantine/claims/GEO-ISO-19115.md |
| PYRAMIDE-CONFORME — Conformité juridique vérifiée de la pyramide | `src/omega_zero/supela_laws.py` | `FAUX` | quarantine/claims/PYRAMIDE-CONFORME.md |
| MERGE-HISTORIQUE — L'état de fusion complet est identique pour toute permutation | `docs/constitution/fiches/MAT-05-MERGE-STAR.yaml` | `FAUX` | quarantine/claims/MERGE-RESULTAT-IDENTIQUE.md |
| MERGE-24 — Pour les quatre deltas fixes L1..L4, la projection (autorité, provenance, contradictions) est la même sur les 24 permutations | `tests/test_properties_hypothesis.py` | `DEMONTRE` | Énumération exhaustive de S4 dans test_e3_exhaustive_all_24_permutations_preserve_authority_and_provenance |
| LOAD-BRUT — Load = max(Bytes, Objects, Edges, Latency) | `docs/constitution/fiches/MAT-03-REVIDAGE-LOAD.yaml` | `FAUX` | quarantine/claims/LOAD-MAX-BRUT.md |
| LOAD-RAPPORTS — Load = max des quatre rapports used/limit | `src/omega_zero/models.py` | `DEMONTRE` | scripts/verify_claims.py : contre-exemple du max brut |
| ISO-GDS-2026 — ISO-GDS-2026 est une norme ISO | `scripts/build_encyclopedie.py` | `FAUX` | quarantine/claims/ISO-GDS-2026.md |
| PAGES-MANUEL — Le workflow Pages est strictement manuel | `scripts/build_encyclopedie.py` | `FAUX` | quarantine/claims/PAGES-WORKFLOW-MANUEL.md |
| GDS-REGO-ABSENT — policies/gds_invariants.rego prouve 13/13 dans ce dépôt | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `FAUX` | quarantine/claims/GDS-REGO-ABSENT.md |
| NORME-SSDF — Conformité prouvée à NIST SP 800-218 (SSDF) | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `FONCTIONNEL_NON_PROUVE` | quarantine/claims/NORMES-PROUVE.md ; édition courante : SP 800-218 Version 1.1 (février 2022), profil compagnon SP 800-218A (juillet 2024), non substitutif |
| NORME-SLSA — Alignement SLSA prouvé par l'empreinte de opa et cosign | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `FONCTIONNEL_NON_PROUVE` | quarantine/claims/NORMES-PROUVE.md |
| NORME-27001 — Conformité ISO/IEC 27001:2022 | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `NON_VERIFIABLE` | Édition 2022 toujours la base ; amendement 1:2024 (action climatique) non cité ; aucune clause ni certificat |
| NORME-42001 — Conformité ISO/IEC 42001:2023 et NIST AI RMF 1.0 | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `NON_VERIFIABLE` | 42001:2023 est l'édition internationale courante (les adoptions EN 2026 reproduisent ce texte). AI RMF 1.0 (2023-01-26) n'est pas retiré ; profil génératif NIST AI 600-1 (2024-07-26) compagnon. Révision annoncée, pas publiée comme remplacement au 2026-04-07. Aucune clause. |
| NORME-19011 — ISO 19011 cité et à jour | `dépôt entier` | `NON_VERIFIABLE` | Aucune occurrence. Édition courante : ISO 19011:2026 (publiée 2026-05-27), qui retire ISO 19011:2018 |
| NORME-AI-ACT — Conformité au règlement européen sur l'IA et à la Loi 25 | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `NON_VERIFIABLE` | Règlement (UE) 2024/1689 et Loi 25 existent ; aucun article n'est cité ni certifié |
| NORME-NIS2-DORA — Conformité NIS2 et DORA | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `NON_VERIFIABLE` | Directive (UE) 2022/2555 et règlement (UE) 2022/2554 : éditions citées exactes, sans article démontré |
| A12-MOT — La règle A12 est un théorème parce que le script retourne zéro orphelin | `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md` | `FONCTIONNEL_NON_PROUVE` | quarantine/claims/NORMES-PROUVE.md |
| MAT-02-CYCLE — Le cycle ACTIF→LATENT→RÉOUVERT est prouvé | `docs/constitution/fiches/MAT-02-ETATS-4D.yaml` | `FONCTIONNEL_NON_PROUVE` | Machine testée, sans preuve de toutes les transitions hors des tests |
| MAT-08-PARITE — La parité HTML est un théorème | `docs/constitution/fiches/MAT-08-TESTS-PARITE.yaml` | `FONCTIONNEL_NON_PROUVE` | Contrôle exécutable de la chaîne générée |
| REFLPROB — Réflexivité probatoire | `docs/constitution/fiches/MAT-01-REFLPROB.yaml` | `CONJECTURE` | Déjà étiquetée hypothétique ; ce n'est pas un théorème |
| MUL-LIPSCHITZ — Pour k entier et x1, x2 entiers, \|k x1 - k x2\| = \|k\| \|x1 - x2\| | `scripts/verify_claims.py` | `DEMONTRE` | Identité d'anneau ; ce n'est pas une stabilité du système Supela (voir LAW-12) |
| ARITH-TMAX — Pour t_max >= 0 et t dans 0..t_max, t_max - t >= 0 | `scripts/verify_claims.py` | `DEMONTRE` | Ordre de N ; ne prouve aucune convergence dynamique (voir LAW-12) |

## Éditions normatives constatées

Les numéros ci-dessous décrivent le catalogue public consulté pour cette vérification. Ils ne sont pas une conformité.

- ISO/IEC 42001:2023, édition 1, publiée en décembre 2023, stade norme internationale. Les adoptions européennes datées 2026 reproduisent ce texte ; ce n'est pas une nouvelle édition technique.
- ISO/IEC 27001:2022 reste la base. L'amendement ISO/IEC 27001:2022/Amd 1:2024 (action climatique, 23 février 2024) s'y applique et n'était pas cité.
- ISO 19011:2018 est retirée depuis le 27 mai 2026. L'édition courante est ISO 19011:2026. Le dépôt ne cite pas ISO 19011.
- ISO 19115-1:2014 décrit le contenu. ISO 19139:2007 encodait l'ancienne ISO 19115:2003. L'encodage XML courant du modèle 19115-1 est ISO 19115-3:2023.
- NIST SP 800-218, Secure Software Development Framework, version 1.1, février 2022. SP 800-218A (juillet 2024) est un profil compagnon pour les modèles d'IA, pas un remplacement.
- NIST AI RMF 1.0, 26 janvier 2023, toujours le cadre cité par le NIST ; un profil d'IA générative (NIST AI 600-1, 26 juillet 2024) l'accompagne. Une révision a été annoncée ; elle n'a pas remplacé la 1.0 dans la page du cadre consultée.
- Règlement (UE) 2024/1689 (AI Act), directive (UE) 2022/2555 (NIS2), règlement (UE) 2022/2554 (DORA). Les deux derniers numéros étaient déjà exacts. Aucun article n'est démontré ici.

## Ce qui s'est révélé faux ou non prouvé, en priorité

1. Les trois « bornes de classe B » et le résidu « 0 non classifié » sont des tautologies (`FAUX`). Rice, Gödel et Turing ne fondent pas les quatre indécidables énoncés.
2. Le verdict `CONFORME_AU_PERIMETRE_FORMALISE` et la pyramide « vérifiée » recopient des booléens. Ce n'est pas une conformité juridique.
3. « Topologie géodésique » et « ISO 19115-1 / ISO 19139 » décrivent des rectangles en degrés et un dictionnaire de huit champs. L'encodage XML courant est ISO 19115-3:2023.
4. `policies/gds_invariants.rego` (13/13) n'est pas dans ce dépôt.
5. L'entropie GENERIC n'est pas strictement positive pour tout `p` (`p = 0` donne 0). La borne de Galois n'est pas une connexion de Galois. SGG_v2 n'est pas un isomorphisme d'ordre du cube. Le max brut de Load mélange des unités. L'historique Merge* dépend de l'ordre. ISO-GDS-2026 n'est pas une norme ISO. Le workflow Pages n'est plus strictement manuel.
6. Les cellules « prouvé (CI) » de la matrice (SSDF, SLSA, OPA, WORM, A12) décrivent des contrôles qui tournent, sans preuve de conformité. ISO 27001, ISO 42001, l'AI Act et la Loi 25 restent `NON_VERIFIABLE`.

Le lemme scalaire de contraction, le treillis, la borne d'autorité, l'agrégation harmonique, l'identité GENERIC en dimension finie, les poids SGG et le contre-exemple de gradient GRPO restent démontrés.

## Compléments ajoutés

Chaque fiche ajoute l'énoncé, les hypothèses, les définitions, la preuve ou son esquisse, les références et le test. Le texte d'origine retiré du vivant est archivé dans `quarantine/verbatim/LIGNES_RETIREES.md` et dans `quarantine/snapshots/`.

### MAT-00-K

- **Énoncé.** K_t ⊆ K_{t+1} et reset de C conserve K pour SupelaStateTuple
- **Hypothèses.** Les seules transitions considérées sont advance (union) et reset_contradictions_only_in_c.
- **Définitions.** K est un frozenset. L'inclusion est celle des ensembles.
- **Preuve ou esquisse.** next = K ∪ X implique K ⊆ next. Le reset recopie le même frozenset et vide seulement C.
- **Références.** Halmos, Naive Set Theory, union. Test : scripts/verify_claims.py.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : union et copie`

### MAT-00-PI0

- **Énoncé.** Π₀(Π₀(S)) = Π₀(S) sur le dataclass, y compris dropped_provisional
- **Hypothèses.** Π₀ est la fonction project de Pi0Projector. Le second appel reçoit un ZeroState.
- **Définitions.** Le 5-uplet est (invariants, preuves, réfutations, manques, autorités, histoire). dropped_provisional est copié.
- **Preuve ou esquisse.** Le second appel recopie chaque champ. L'égalité de dataclass est donc l'idempotence. Correction : l'ancienne version vidait dropped_provisional.
- **Références.** Mac Lane, Categories for the Working Mathematician, projecteur. Test : tests/test_pi0_and_manque.py.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : égalité après correction`

### MAT-01-TREILLIS

- **Énoncé.** G0≺…≺G4 avec min/max est un treillis borné fini (125 triplets)
- **Hypothèses.** G = {G0,…,G4} ordonné par l'entier sous-jacent. ∨ = max, ∧ = min.
- **Définitions.** Treillis borné : ordre partiel avec bornes et les deux opérations partout définies.
- **Preuve ou esquisse.** Un ordre total fini est un treillis distributif borné. Les 125 triplets sont une vérification exhaustive des axiomes.
- **Références.** Davey et Priestley, Introduction to Lattices and Order, chaînes finies.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : verify_proof_lattice_axioms`

### MAT-01-AUTORITE

- **Énoncé.** α(π,r)=min(max(0,r),π) ≤ π et monotone en π
- **Hypothèses.** π ∈ {0,1,2,3,4}, r ∈ ℤ. α(π, r) = min(max(0, r), π).
- **Définitions.** L'ordre sur les niveaux est l'ordre des entiers.
- **Preuve ou esquisse.** max(0, r) ≥ 0 et min(c, π) ≤ π. Si π ≤ π' alors min(c, π) ≤ min(c, π'). Boucle r ∈ [-3, 7].
- **Références.** Même référence que le treillis. Aucune adjonction n'est définie.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : boucle entière`

### GALOIS

- **Énoncé.** Cette borne est une connexion de Galois
- **Hypothèses.** Une connexion de Galois exige deux applications monotones adjointes.
- **Définitions.** Ici une seule troncature α est définie.
- **Preuve ou esquisse.** Contre-exemple de dénomination : l'absence de second morphisme empêche l'adjonction. Les inégalités de α restent vraies.
- **Références.** Birkhoff ; Davey et Priestley, chap. connexions de Galois.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/GALOIS.md`

### VR-FRACTAL

- **Énoncé.** Δ_eff est la moyenne harmonique pondérée et Δ_min ≤ Δ_eff ≤ Δ_max
- **Hypothèses.** W_i > 0, Δ_i ≥ 0, n fini. P_t := Σ W_i/(1+Δ_i). Δ_eff := W/P_t − 1.
- **Définitions.** Moyenne harmonique pondérée des (1+Δ_i).
- **Preuve ou esquisse.** 1+Δ_max ≥ 1+Δ_i ≥ 1+Δ_min > 0 implique W/(1+Δ_max) ≤ P_t ≤ W/(1+Δ_min), puis Δ_min ≤ Δ_eff ≤ Δ_max. Échantillon SymPy.
- **Références.** Hardy, Littlewood, Pólya, Inequalities, moyenne harmonique.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : sympy + échantillon`

### GENERIC-FINI

- **Énoncé.** L antisymétrique, M symétrique PSD, dégénérescences ⇒ dE/dt=0 et dS/dt≥0
- **Hypothèses.** Dimension finie n ≥ 2. Lᵀ = −L, Mᵀ = M, M ⪰ 0, L∇S = 0, M∇E = 0.
- **Définitions.** Produit scalaire euclidien. Ė = ⟨∇E, ż⟩, Ṡ = ⟨∇S, ż⟩ avec ż = L∇E + M∇S.
- **Preuve ou esquisse.** ⟨v, Lv⟩ = 0 si L est antisymétrique. ⟨∇E, M∇S⟩ = ⟨M∇E, ∇S⟩ = 0. Ṡ = ⟨∇S, M∇S⟩ ≥ 0.
- **Références.** Grmela et Öttinger, Phys. Rev. E 56, 1997. Higham, Accuracy and Stability, ch. 10, pour le test de Cholesky.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : sympy, oscillateur 3D`

### GENERIC-STRICT

- **Énoncé.** dS/dt = γ p²/T0 > 0 pour tout p
- **Hypothèses.** Même oscillateur, quantificateur « pour tout p ».
- **Définitions.** Ṡ = γ p² / T0 avec γ > 0 et T0 > 0.
- **Preuve ou esquisse.** p = 0 donne Ṡ = 0. L'inégalité stricte universelle est fausse. L'inégalité large reste vraie.
- **Références.** Même référence GENERIC. Contre-exemple exécuté.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/GENERIC-ENTROPIE-STRICTE.md ; contre-exemple p=0`

### SGG-POIDS

- **Énoncé.** Somme brute 6/5 et SGG_norm=(5/6)·SGG_raw, somme 1
- **Hypothèses.** Composantes dans [0, 1], arithmétique de Fraction.
- **Définitions.** Poids bruts (1/4, 3/10, 3/10, 3/20, 1/5). Poids normés = (5/6) fois les poids bruts.
- **Preuve ou esquisse.** Somme brute = 24/20 = 6/5. Somme normée = 1. La forme linéaire commute avec le scalaire 5/6.
- **Références.** Aucune norme externe. Calcul exact dans scripts/verify_claims.py.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : Fraction`

### SGG-ISOMORPHISME

- **Énoncé.** Isomorphisme d'ordre du cube [0,1]^5
- **Hypothèses.** L'ordre produit sur [0,1]^5 compare les 5-uplets composante par composante.
- **Définitions.** Un isomorphisme d'ordre est une bijection qui préserve et reflète l'ordre.
- **Preuve ou esquisse.** (1,0,0,0,0) et (0,1,0,0,0) sont incomparables. L'application publiée envoie un score scalaire vers un score scalaire, pas un 5-uplet vers un 5-uplet.
- **Références.** Davey et Priestley, ordres produits.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/SGG-ISOMORPHISME.md`

### SGG-EXECUTE

- **Énoncé.** SGG_v2 n'est pas exécuté en Python
- **Hypothèses.** La phrase d'origine nie toute exécution Python.
- **Définitions.** SGGv2Metric.evaluate calcule les deux formes.
- **Preuve ou esquisse.** L'exécution existe. L'étalonnage de terrain reste non vérifiable. La phrase entière est donc fausse.
- **Références.** src/omega_zero/supela_math_core.py, classe SGGv2Metric.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/SGG-NON-EXECUTE.md`

### GRPO-GRADIENT

- **Énoncé.** Sur la politique softmax jouet, L(θ_old)=0 et ∇L≠0
- **Hypothèses.** Politique softmax, μ = 1, β = 0, θ = θ_old, avantages de moyenne nulle, ratio intérieur à la zone de clip.
- **Définitions.** L = −(1/n) Σ A_i ρ_i au point ρ_i = 1. ∂ log p_i / ∂θ_j = δ_ij − p_j.
- **Preuve ou esquisse.** L(θ_old) = − moyenne des avantages = 0. ∇_j L = −A_j / n, non nul si les récompenses ne sont pas constantes. Écart différences finies < 1e-7.
- **Références.** Shao et al., DeepSeekMath, 2024, objectif GRPO. Test dans scripts/verify_claims.py.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : symbole + différences finies`

### REWARD-HORS-CODE

- **Énoncé.** Reward(x) ⇏ Vérité(x) comme théorème hors du pont
- **Hypothèses.** Hors du code du pont, « vérité » n'a pas de définition opératoire unique.
- **Définitions.** Le pont fixe le statut à CANDIDAT quelle que soit la récompense.
- **Preuve ou esquisse.** Esquisse : le code n'infère pas un statut établi depuis un score. Cela ne démontre pas un théorème épistémique général. Statut CONJECTURE hors du pont, DEMONTRE pour le refus de promotion dans explore_and_emit_candidates.
- **Références.** Aucune référence externe ne transforme un score en vérité.
- **Statut.** `CONJECTURE`
- **Test.** `Le pont refuse la promotion ; cela ne démontre pas une thèse épistémique générale`

### LAW-03

- **Énoncé.** Capteur muet ⇒ sortie 3, divergence ⇒ 1, concordance ⇒ 0
- **Hypothèses.** Trois cas exclusifs : sonde injoignable ou digest vide ; digests distincts ; digests égaux.
- **Définitions.** Les codes de sortie sont 3, 1 et 0.
- **Preuve ou esquisse.** Analyse de cas sur evaluate_sensor_integrity. Aucun autre branchement.
- **Références.** Test : tests/test_supela_laws.py::test_law03_two_zeros_separation_and_tri_state_integrity.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : trois branches`

### LAW-05

- **Énoncé.** (capacité ∧ permission ∧ preuve ∧ signature) sans humain ne promeut pas
- **Hypothèses.** Les cinq booléens sont indépendants. La promotion exige leur conjonction et un nom de ratifiant non vide.
- **Définitions.** La non-implication est (C ∧ P ∧ V) sans ratification humaine.
- **Preuve ou esquisse.** Contre-exemple : les quatre premiers vrais, human_ratification faux, promotion fausse.
- **Références.** RFC 8032 (Ed25519) authentifie des octets, pas une proposition. Le module ne vérifie pas une signature : le booléen est une hypothèse.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : contre-exemple booléen`

### LAW-06

- **Énoncé.** Dégel équivaut aux quatre prédicats du ThawConditionGate
- **Hypothèses.** P_runtime, P_clôture, P_intégrité et H_souverain sont des booléens calculés comme dans ThawConditionGate.evaluate.
- **Définitions.** Dégel := conjonction des quatre.
- **Preuve ou esquisse.** L'équivalence est la définition du retour thaw_allowed. Les tests couvrent le refus et l'acceptation.
- **Références.** tests/test_supela_laws.py.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py`

### LAW-07

- **Énoncé.** R* restaure l'état cible et allonge le journal ; UPDATE/DELETE SQLite bloqués
- **Hypothèses.** Journal de événements INIT, SET, RETRACT, hachage SHA-256 canonique, previous_event_hash chaîné.
- **Définitions.** R* ajoute un événement dont la charge est l'état rejoué à la séquence cible.
- **Preuve ou esquisse.** Le rejeu applique RETRACT en dernier et retrouve cet état. La longueur croît de 1. Les triggers SQLite BEFORE UPDATE et DELETE lèvent ABORT.
- **Références.** FIPS 180-4 pour SHA-256. Test SQLite en mémoire.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py`

### LAW-12

- **Énoncé.** Trois bornes de classe B prouvées et quatre indécidables via Rice, Gödel, Turing
- **Hypothèses.** L'énoncé publié affirme trois bornes dynamiques et quatre indécidables cités.
- **Définitions.** B1 ne lit aucun état. B2 pose y = k x. B3 pose ops_irrev = 0. Le résidu 0 est une constante.
- **Preuve ou esquisse.** Contre-exemples : la suite x_t = t diverge et B1 reste vrai ; B2 est l'identité de multiplication ; B3 ne peut pas échouer. Rice 1953 ne porte pas sur la conscience. Gödel 1931 ne tranche pas la langue naturelle. Turing 1936 n'est pas, sans réduction, l'optimalité sur un arbre infini.
- **Références.** Rice, Trans. AMS 74, 1953. Gödel, Monatsh. Math. Phys. 38, 1931. Turing, Proc. LMS 42, 1936.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/LAW-12.md`

### TZI-SCALAIRE

- **Énoncé.** Borne k* du retour strict pour d_{k}≤κ^k d0
- **Hypothèses.** 0 < κ < 1, θ > 0, d0 ≥ 0, d_k ≤ κ^k d0, retour strict d_k < θ.
- **Définitions.** k* = 0 si d0 < θ, sinon le plus petit entier k > ln(θ/d0)/ln(κ), soit floor(ratio)+1, avec boucle de correction.
- **Preuve ou esquisse.** Pour κ = 9/10, θ = 81/100, d0 = 1, κ² d0 = θ donc k* = 3. Preuve SymPy.
- **Références.** Banach, Fund. Math. 3, 1922, pour le théorème général. Ici seule la suite géométrique scalaire est prouvée.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : κ=0.9, θ=0.81 ⇒ k*=3`

### TZI-SUPELA

- **Énoncé.** Cette borne est le théorème du zéro de Supela
- **Hypothèses.** Le corpus historique laisse CONTR-Z0-TENSION ouverte.
- **Définitions.** Le modèle métrique pointé est une extension candidate, pas une définition du zéro du corpus.
- **Preuve ou esquisse.** Esquisse seulement : aucune bijection n'est donnée entre les états Supela et l'espace métrique. Statut CONJECTURE.
- **Références.** Fiche MAT-00-ZERO-INT. Pas de référence qui ferme la tension.
- **Statut.** `CONJECTURE`
- **Test.** `Extension candidate ; CONTR-Z0-TENSION reste ouverte`

### AABB

- **Énoncé.** Recouvrement, couverture et trou d'aire pour des rectangles en degrés
- **Hypothèses.** Zones = produits d'intervalles fermés en longitude et latitude, sans antimeridien.
- **Définitions.** Aire = Δlon·Δlat. Intersection = produit des chevauchements positifs. Couverture = inclusion des bornes.
- **Preuve ou esquisse.** Deux rectangles intérieurs, disjoints, dont les aires somment à celle du parent, n'ont pas de trou d'aire positive. Un troisième rectangle qui coupe les deux rend le chevauchement positif. Tests exécutés.
- **Références.** Géométrie élémentaire du plan. Pas de géodésique (Vincenty, Karney).
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py`

### GEO-ISO

- **Énoncé.** Topologie géodésique et conformité ISO 19115-1 / ISO 19139
- **Hypothèses.** ISO 19115-1 est un modèle de contenu. ISO 19115-3:2023 est l'encodage XML courant. ISO 19139:2007 encodait ISO 19115:2003.
- **Définitions.** Le dépôt produit un dictionnaire de champs, pas un XML validé.
- **Preuve ou esquisse.** Le calcul est en degrés carrés, pas sur l'ellipsoïde. La conformité annoncée est fausse.
- **Références.** ISO 19115-1:2014. ISO 19115-3:2023. ISO 19139:2007.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/GEO-ISO-19115.md`

### PYRAMIDE-CONFORME

- **Énoncé.** Conformité juridique vérifiée de la pyramide
- **Hypothèses.** Les drapeaux economic_substance_verified et autres sont des entrées de l'appelant.
- **Définitions.** Aucune pièce juridique n'est lue.
- **Preuve ou esquisse.** Contre-exemple : domicile « Nulle part » et drapeaux vrais donnent compliant_model vrai. Ce n'est pas une conformité.
- **Références.** Loi sur les compagnies du Québec, partie III ; Code des obligations suisse ; Convention de Vienne 1980 ; Convention de New York 1958. Aucun article n'est vérifié.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/PYRAMIDE-CONFORME.md`

### MERGE-HISTORIQUE

- **Énoncé.** L'état de fusion complet est identique pour toute permutation
- **Hypothèses.** merge_delta ajoute à history dans l'ordre d'appel.
- **Définitions.** L'identité d'état inclut cet historique ordonné.
- **Preuve ou esquisse.** Les permutations (L1,L2,L3,L4) et (L4,L3,L2,L1) produisent des listes d'historique distinctes.
- **Références.** tests/test_properties_hypothesis.py pour la projection plus fine. scripts/verify_claims.py pour l'historique.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/MERGE-RESULTAT-IDENTIQUE.md`

### MERGE-24

- **Énoncé.** Pour les quatre deltas fixes L1..L4, la projection (autorité, provenance, contradictions) est la même sur les 24 permutations
- **Hypothèses.** Quatre deltas fixes du scénario E3, déjà construits avant la permutation.
- **Définitions.** La projection comparée est (node_id, jurisdiction, authority_scope, contradictions) indexée par delta_id, plus le dictionnaire authorities.
- **Preuve ou esquisse.** S4 a 24 éléments. Le test les énumère et compare à la première permutation. C'est une preuve pour cet ensemble fini, pas pour tout n ni pour l'historique ordonné.
- **Références.** tests/test_properties_hypothesis.py::test_e3_exhaustive_all_24_permutations_preserve_authority_and_provenance.
- **Statut.** `DEMONTRE`
- **Test.** `Énumération exhaustive de S4 dans test_e3_exhaustive_all_24_permutations_preserve_authority_and_provenance`

### LOAD-BRUT

- **Énoncé.** Load = max(Bytes, Objects, Edges, Latency)
- **Hypothèses.** La formule publiée prend le maximum de grandeurs d'unités différentes.
- **Définitions.** Le code prend le maximum de quatre rapports used/limit.
- **Preuve ou esquisse.** 100 octets utiles environ, limites 10000, 100, 100, 1000 : le maximum brut dépasse 0,80 et le maximum des rapports non.
- **Références.** src/omega_zero/models.py, Container.compute_load.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/LOAD-MAX-BRUT.md`

### LOAD-RAPPORTS

- **Énoncé.** Load = max des quatre rapports used/limit
- **Hypothèses.** Les quatre limites sont strictement positives.
- **Définitions.** load = max(bytes, objects, edges, latency) chacun divisé par sa limite.
- **Preuve ou esquisse.** C'est la définition de compute_load. Le contre-exemple du maximum brut montre que les deux formules diffèrent.
- **Références.** Même fichier source.
- **Statut.** `DEMONTRE`
- **Test.** `scripts/verify_claims.py : contre-exemple du max brut`

### ISO-GDS-2026

- **Énoncé.** ISO-GDS-2026 est une norme ISO
- **Hypothèses.** Une norme ISO a un numéro au catalogue ISO.
- **Définitions.** ISO-GDS-2026 est un intitulé interne du corpus.
- **Preuve ou esquisse.** Le catalogue public ne contient pas ce numéro. L'appeler norme ISO est faux.
- **Références.** iso.org, catalogue. Fiche dictionnaire DICT-051.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/ISO-GDS-2026.md`

### PAGES-MANUEL

- **Énoncé.** Le workflow Pages est strictement manuel
- **Hypothèses.** « Strictement manuel » signifie un seul déclencheur workflow_dispatch.
- **Définitions.** Le workflow pages-encyclopedie.yml déclare push sur main et workflow_dispatch.
- **Preuve ou esquisse.** La phrase est fausse depuis la fusion de la PR 14. Ce dépôt ne modifie pas ce workflow.
- **Références.** .github/workflows/pages-encyclopedie.yml.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/PAGES-WORKFLOW-MANUEL.md`

### GDS-REGO-ABSENT

- **Énoncé.** policies/gds_invariants.rego prouve 13/13 dans ce dépôt
- **Hypothèses.** La preuve citée est un fichier de ce dépôt.
- **Définitions.** policies/gds_invariants.rego n'existe pas ici. Le test omega en compte 31 règles test_.
- **Preuve ou esquisse.** Le « 13/13 » local est faux. Les 31 règles sont un compte de fichier, pas une preuve de zero-trust.
- **Références.** tests/rego/omega_zero_invariants_test.rego.
- **Statut.** `FAUX`
- **Test.** `quarantine/claims/GDS-REGO-ABSENT.md`

### NORME-SSDF

- **Énoncé.** Conformité prouvée à NIST SP 800-218 (SSDF)
- **Hypothèses.** SSDF version 1.1, février 2022, tâches PO, PS, PW, RV. SP 800-218A (juillet 2024) est un profil compagnon.
- **Définitions.** La CI exécute ruff, mypy, clippy et des tests. Elle ne coche pas chaque tâche SSDF.
- **Preuve ou esquisse.** Esquisse de couverture partielle seulement. Statut FONCTIONNEL_NON_PROUVE. Pas de conformité.
- **Références.** NIST SP 800-218 version 1.1. NIST SP 800-218A.
- **Statut.** `FONCTIONNEL_NON_PROUVE`
- **Test.** `quarantine/claims/NORMES-PROUVE.md ; édition courante : SP 800-218 Version 1.1 (février 2022), profil compagnon SP 800-218A (juillet 2024), non substitutif`

### NORME-SLSA

- **Énoncé.** Alignement SLSA prouvé par l'empreinte de opa et cosign
- **Hypothèses.** SLSA demande une provenance de build, pas seulement une empreinte épinglée.
- **Définitions.** La CI vérifie le SHA-256 de opa 1.22.4 et de cosign 3.1.4.
- **Preuve ou esquisse.** Le mécanisme d'empreinte est exécutable. Il ne constitue pas un niveau SLSA.
- **Références.** SLSA specification v1.0, slsa.dev.
- **Statut.** `FONCTIONNEL_NON_PROUVE`
- **Test.** `quarantine/claims/NORMES-PROUVE.md`

### NORME-27001

- **Énoncé.** Conformité ISO/IEC 27001:2022
- **Hypothèses.** ISO/IEC 27001:2022 plus amendement 1:2024 (action climatique).
- **Définitions.** Aucune clause ni certificat n'est dans le dépôt.
- **Preuve ou esquisse.** On peut nommer des contrôles techniques voisins. On ne peut pas conclure la conformité. NON_VERIFIABLE.
- **Références.** ISO/IEC 27001:2022. ISO/IEC 27001:2022/Amd 1:2024.
- **Statut.** `NON_VERIFIABLE`
- **Test.** `Édition 2022 toujours la base ; amendement 1:2024 (action climatique) non cité ; aucune clause ni certificat`

### NORME-42001

- **Énoncé.** Conformité ISO/IEC 42001:2023 et NIST AI RMF 1.0
- **Hypothèses.** ISO/IEC 42001:2023 est l'édition internationale courante. Les adoptions EN de 2026 reprennent ce texte. AI RMF 1.0 (26 janvier 2023) n'est pas retiré. NIST AI 600-1 (26 juillet 2024) est un profil génératif.
- **Définitions.** Aucune clause de 42001 ni fonction Govern/Map/Measure/Manage n'est auditée.
- **Preuve ou esquisse.** NON_VERIFIABLE. Les garde-fous de code ne sont pas une certification.
- **Références.** ISO/IEC 42001:2023. NIST AI RMF 1.0. NIST AI 600-1.
- **Statut.** `NON_VERIFIABLE`
- **Test.** `42001:2023 est l'édition internationale courante (les adoptions EN 2026 reproduisent ce texte). AI RMF 1.0 (2023-01-26) n'est pas retiré ; profil génératif NIST AI 600-1 (2024-07-26) compagnon. Révision annoncée, pas publiée comme remplacement au 2026-04-07. Aucune clause.`

### NORME-19011

- **Énoncé.** ISO 19011 cité et à jour
- **Hypothèses.** Le dépôt ne contient pas la chaîne « 19011 ».
- **Définitions.** ISO 19011:2026, publiée le 27 mai 2026, retire ISO 19011:2018.
- **Preuve ou esquisse.** Absence constatée par lecture du dépôt. Aucune conformité n'est revendiquée, donc rien à certifier. NON_VERIFIABLE au sens « pas d'objet cité ».
- **Références.** ISO 19011:2026. ISO 19011:2018, retirée.
- **Statut.** `NON_VERIFIABLE`
- **Test.** `Aucune occurrence. Édition courante : ISO 19011:2026 (publiée 2026-05-27), qui retire ISO 19011:2018`

### NORME-AI-ACT

- **Énoncé.** Conformité au règlement européen sur l'IA et à la Loi 25
- **Hypothèses.** Règlement (UE) 2024/1689 et Loi 25 du Québec.
- **Définitions.** Aucun article n'est cité ni testé comme obligation légale.
- **Preuve ou esquisse.** Des tests d'anonymisation existent. Ils ne démontrent pas la conformité. NON_VERIFIABLE.
- **Références.** Règlement (UE) 2024/1689. Loi modernisant des dispositions législatives en matière de protection des renseignements personnels (Québec).
- **Statut.** `NON_VERIFIABLE`
- **Test.** `Règlement (UE) 2024/1689 et Loi 25 existent ; aucun article n'est cité ni certifié`

### NORME-NIS2-DORA

- **Énoncé.** Conformité NIS2 et DORA
- **Hypothèses.** Directive (UE) 2022/2555 et règlement (UE) 2022/2554.
- **Définitions.** Les numéros cités sont exacts. Aucun article n'est déroulé.
- **Preuve ou esquisse.** NON_VERIFIABLE pour la conformité.
- **Références.** JOUE, directive 2022/2555 et règlement 2022/2554.
- **Statut.** `NON_VERIFIABLE`
- **Test.** `Directive (UE) 2022/2555 et règlement (UE) 2022/2554 : éditions citées exactes, sans article démontré`

### A12-MOT

- **Énoncé.** La règle A12 est un théorème parce que le script retourne zéro orphelin
- **Hypothèses.** Le script verify_a12 compare l'arbre du dépôt à l'index à un commit donné.
- **Définitions.** Un résultat vide d'orphelins est un fait fini sur cet arbre.
- **Preuve ou esquisse.** Ce n'est pas un théorème pour tout commit futur. FONCTIONNEL_NON_PROUVE comme propriété générale, contrôle exécutable sur l'état courant.
- **Références.** scripts/verify_a12.py.
- **Statut.** `FONCTIONNEL_NON_PROUVE`
- **Test.** `quarantine/claims/NORMES-PROUVE.md`

### MAT-02-CYCLE

- **Énoncé.** Le cycle ACTIF→LATENT→RÉOUVERT est prouvé
- **Hypothèses.** La machine à états du manque est codée et testée sur les transitions prévues.
- **Définitions.** « Prouvé » exigerait une preuve que toute trace réelle reste dans ce graphe.
- **Preuve ou esquisse.** Esquisse : les tests couvrent le graphe documenté. Ils n'épuisent pas les clients hors dépôt. FONCTIONNEL_NON_PROUVE.
- **Références.** docs/constitution/STATUT_MANQUE.json. tests/test_pi0_and_manque.py.
- **Statut.** `FONCTIONNEL_NON_PROUVE`
- **Test.** `Machine testée, sans preuve de toutes les transitions hors des tests`

### MAT-08-PARITE

- **Énoncé.** La parité HTML est un théorème
- **Hypothèses.** Le générateur écrit JSON, Markdown et HTML, puis compare les empreintes.
- **Définitions.** La parité est un contrôle du produit généré, pas un théorème sur tout document.
- **Preuve ou esquisse.** Le test d'encyclopédie et le test des lois vérifient la parité des artefacts courants. FONCTIONNEL_NON_PROUVE hors de ces artefacts.
- **Références.** scripts/build_encyclopedie.py. scripts/build_proven_laws_web.py.
- **Statut.** `FONCTIONNEL_NON_PROUVE`
- **Test.** `Contrôle exécutable de la chaîne générée`

### REFLPROB

- **Énoncé.** Réflexivité probatoire
- **Hypothèses.** La formule quantifie sur toute règle R.
- **Définitions.** SelfTest n'est pas défini sans circularité dans le dépôt.
- **Preuve ou esquisse.** La fiche elle-même dit que ce n'est pas un théorème. CONJECTURE. Esquisse refusée : pas de sémantique du prédicat.
- **Références.** docs/constitution/fiches/MAT-01-REFLPROB.yaml.
- **Statut.** `CONJECTURE`
- **Test.** `Déjà étiquetée hypothétique ; ce n'est pas un théorème`

### MUL-LIPSCHITZ

- **Énoncé.** Pour k entier et x1, x2 entiers, |k x1 - k x2| = |k| |x1 - x2|
- **Hypothèses.** k, x1, x2 entiers. k fixé à 2 dans le test, le cas général est |k|.
- **Définitions.** Valeur absolue sur ℤ.
- **Preuve ou esquisse.** |k x1 − k x2| = |k| |x1 − x2| par factorisation. Boucle x1, x2 ∈ [−5, 5], k = 2.
- **Références.** Algèbre élémentaire. Ne prouve pas LAW-12.
- **Statut.** `DEMONTRE`
- **Test.** `Identité d'anneau ; ce n'est pas une stabilité du système Supela (voir LAW-12)`

### ARITH-TMAX

- **Énoncé.** Pour t_max >= 0 et t dans 0..t_max, t_max - t >= 0
- **Hypothèses.** t_max = 100, t entier de 0 à t_max.
- **Définitions.** Ordre usuel de ℕ.
- **Preuve ou esquisse.** t ≤ t_max implique t_max − t ≥ 0. La suite x_t = t diverge et satisfait le même test : l'identité n'est pas une preuve de convergence.
- **Références.** Aucune référence dynamique. scripts/verify_claims.py.
- **Statut.** `DEMONTRE`
- **Test.** `Ordre de N ; ne prouve aucune convergence dynamique (voir LAW-12)`
