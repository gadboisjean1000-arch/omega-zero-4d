# Rapport de vérification des affirmations Supela

Vérification locale du 2026-12-03. Aucune affirmation fausse ou non démontrée n'a été effacée : son texte d'origine est dans `quarantine/`, et l'emplacement vivant porte un pointeur. Le contenu `DEMONTRE` est resté en place. Il n'y a pas de certification externe, ni de signature nouvelle.

La reproduction est `python scripts/verify_claims.py --check` (SymPy, `Fraction`, contre-exemples exécutés).

Inventaire de ce rapport : 41 affirmations. DEMONTRE = 15, FONCTIONNEL_NON_PROUVE = 6, CONJECTURE = 3, FAUX = 12, NON_VERIFIABLE = 5.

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
| MERGE-24 — Sur les 4 deltas E3, l'autorité extraite ne dépend pas de l'ordre (24 permutations) | `tests/test_properties_hypothesis.py` | `FONCTIONNEL_NON_PROUVE` | Test exhaustif d'une projection, pas une preuve pour tout n |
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
