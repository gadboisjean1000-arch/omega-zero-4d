# Matrice de Conformité & Prêt-à-Auditer Institutionnel · Écosystème Supela

> **Public cible :** Auditeurs Défense / Souveraineté nationale, Administrations publiques, Universités & Jurys HDR, Organismes normatifs internationaux (ISO / NIST / IEEE).  
> **Auteur souverain :** Jean-François Gadbois ([ORCID 0009-0001-5361-6795](https://orcid.org/0009-0001-5361-6795)) · Organisation *Supela K Omega*  
> **Clause constitutionnelle d'honnêteté (`Score ≠ Preuve ≠ Vérité`) :** Aucune certification tierce non délivrée n'est revendiquée. Les anciens qualificatifs « prouvé » et « conforme » qui dépassaient la preuve sont dans `quarantine/claims/NORMES-PROUVE.md`. Les statuts utilisés sont `DEMONTRE`, `FONCTIONNEL_NON_PROUVE`, `CONJECTURE`, `FAUX`, `NON_VERIFIABLE` (`docs/VERIFICATION_REPORT.md`).

---

## 1. Cartographie Unifiée de l'Écosystème Supela

| Composant | Dépôt / Chemin | Rôle institutionnel | Licence |
|---|---|---|---|
| **Moteur formel Ω-ZERO · 4D** | [`gadboisjean1000-arch/omega-zero-4d`](https://github.com/gadboisjean1000-arch/omega-zero-4d) | Projection $\Pi_0$, 7 statuts du Manque, protocole `TEST-4D-ESC-01`, OPA Rego v1 (31 tests), Ed25519/Cosign, Runtime `L0–L7`, Bus MCP (24 outils) | Apache-2.0 |
| **Noyau durci Rust** | `omega-zero-4d/rust/supela-guard-kernel` | `#![forbid(unsafe_code)]`, **0 dépendance tierce**, `SUP-ICI-01`, `SUP-IPC-01`, journal WORM durable `File::lock()` + `sync_all()` (26 tests) | Apache-2.0 |
| **Monolithe formel K3-Ω** | [`gadboisjean1000-arch/Supela-K3-Omega`](https://github.com/gadboisjean1000-arch/Supela-K3-Omega) | Formalisme `GDS = ⟨D, O, A, γ⟩`, `VR-Fractal-Ω`, OPA 13/13, Pester WORM, Notice HDR/ISO, Docker + Trivy + Cosign | Apache-2.0 |
| **Pack Audit AIMS ISO/IEC 42001:2023** | [`gadboisjean1000-arch/supela-aims-audit`](https://github.com/gadboisjean1000-arch/supela-aims-audit) | Corpus AIMS `DRAFT_CANDIDATE_UNRATIFIED` (`0 COMPLIANT`) : 38 contrôles `SoA.json`, 27 clauses `audit_register.jsonl`, PKI P-256, RFC 3161, `aims_iso_validator.py`, sonde TPM 2.0 | Apache-2.0 |
| **Adaptateur ACP v1 (`stdio`)** | `omega-zero-4d/src/omega_zero/acp_gate.py` | Pont JSON-RPC 2.0 ACP v1 fail-closed (`initialize`, `session/new`, `session/prompt`, `session/cancel`), opérateur $Q$, sas binaire (`exit_code == 0`) & batterie `T-E01` | Apache-2.0 |
| **Corpus Académique (6 Thèses)** | `omega-zero-4d/reports/theses_orcid_0009/` | 6 PDF autonomes déterministes + métadonnées JSON + BibTeX + ORCID Work v3.0 + manifeste signé Ed25519 | Apache-2.0 |
| **Mathématiques Unifiées** | `docs/constitution/FORMALISATION_MATHEMATIQUE_UNIFIEE.md` | Preuves algébriques et vérificateurs exécutables (`MAT-00..MAT-08`, `VR-Fractal-Ω`, `GENERIC n-D` PSD, `SGG_v2`, `GRPO`) | Apache-2.0 |
| **Gouvernance OSBL (Québec Partie III)** | `docs/constitution/CADRE_DIRECTEUR_OSBL_VALORISATION.md` | Gouvernance économique sans but lucratif, ségrégation patrimoniale, TCB minimal (0 $ dépendance captive), contrat-cadre *Strictum Jus* | Apache-2.0 |

---

## 2. Alignement Défense, Gouvernement, International & Université

### 2.1 Ingénierie Défense & Chaîne d'Approvisionnement Souveraine (NIST SSDF / SLSA / Zero-Trust)

| Exigence / Standard | Implémentation Supela | Preuve exécutable | Statut |
|---|---|---|---|
| **NIST SP 800-218 Version 1.1 (SSDF, février 2022) — PO / PS / PW / RV** | Politique `SECURITY.md`, revue PR obligatoire (`VR-03`), `ruff`, `mypy --disallow-untyped-defs`, `cargo clippy -D warnings`, suite de réfutation. Le profil compagnon SP 800-218A (juillet 2024) ne remplace pas la 1.1. | `.github/workflows/omega-zero-ci.yml` | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) |
| **Mémoire sûre & surface d'attaque minimale** | Noyau Rust `#![forbid(unsafe_code)]`, `Cargo.lock` avec **0 crate externe**, lecture IPC bornée $O(1)$ | `cargo test --locked --all-targets` (26 fonctions de test recensées) | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) |
| **Intégrité supply-chain CI (empreintes SHA-256)** | Binaires CI `opa` (`v1.22.4`) et `cosign` (`v3.1.4`) vérifiés par empreinte **SHA-256** avant exécution ; signatures `--bundle`. Ceci n'est pas un niveau SLSA. | `omega-zero-ci.yml` | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) |
| **Cloisonnement et quorum** | Règles Rego v1 du fichier présent dans ce dépôt, anti-rejeu temporel (15 min). Le fichier `policies/gds_invariants.rego` n'y est pas. | `policies/omega_zero_invariants.rego` (31 règles de test dans `tests/rego/`) | Déplacé en quarantaine : `quarantine/claims/GDS-REGO-ABSENT.md` (statut : `FAUX`) pour le 13/13 local ; le reste est `FONCTIONNEL_NON_PROUVE` |
| **Journalisation immuable (WORM)** | `WormVault` Python + PowerShell (`0o444`/`IsReadOnly` + chaînage SHA-256) + `DurableJournal` Rust (`File::lock`, `sync_all`) | `test_worm_and_crypto.py` + `concurrency_recovery_tests.rs` | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) |
| **Ancrage matériel silicium (TPM 2.0 / TEE)** | Commande `make attest` / `.\omega.ps1 -Task Attest` échoue honnêtement sans `tpm2_quote` | Aucune simulation TPM | ⏳ Déclaratif (matériel requis) |
| **Identité cryptographique keyless (Sigstore Fulcio/OIDC + Rekor)** | Certificat X.509 court terme Fulcio émis sur jeton OIDC GitHub (`id-token: write`), vérifié par SAN + `issuer` + inclusion Rekor (`SHA256SUMS.txt.sigstore.json`) ; HSM souverain hors cloud reste optionnel | `omega-zero-ci.yml` (`sigstore-fulcio-oidc-keyless`) & `release-provenance-zenodo.yml` | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) · HSM hors CI `NON_VERIFIABLE` |

### 2.2 Gouvernements, Souveraineté & Réglementation Internationale

| Référentiel | Principes couverts dans Supela | Ancrage vérifiable | Statut |
|---|---|---|---|
| **ISO/IEC 27001:2022 et Amd 1:2024** *(Sécurité de l'information)* | Traçabilité append-only SHA-256, contrôle de changement par PR, non-répudiation Ed25519/Cosign, divulgation `SECURITY.md`. L'amendement climatique de 2024 n'est pas mis en œuvre ici. | `SECURITY.md` | `NON_VERIFIABLE` (édition courante identifiée, aucune clause ni certificat) |
| **ISO/IEC 42001:2023 et NIST AI RMF 1.0** *(Gouvernance IA)* | Barrière du pont GRPO, `GF1–GF5` comme code, supervision humaine (`allow_human_review`, `C10`), registre de contradictions sans effacement. L'édition 42001:2023 est courante. Le profil NIST AI 600-1 (2024) n'est pas couvert. | `grpo_bridge.py`, `omega_zero_invariants.rego`, `REGISTRE_CONTRADICTIONS.json` | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `NON_VERIFIABLE`) |
| **UE NIS2 (2022/2555) & DORA (2022/2554)** | Résilience transactionnelle (`PREPARE→VERIFY→COMMIT→CLEAN`), reprise après coupure du journal Rust, escalade CTO/CTA/TI | `protocol.py`, `journal.rs`, `.agents/rules/git-workflow.md` | 🔷 Aligné par ingénierie |
| **Règlement (UE) 2024/1689 et Québec Loi 25** | Transparence des limites (`M1–M5`), anonymisation locale par défaut (`LOCAL_UNIQUEMENT_PAR_DEFAUT`, `anonymize_local_inventory`), traçabilité humaine. Aucun article n'est cité. | `build_encyclopedie.py`, `supela_provenance_m365_1.schema.json` | `NON_VERIFIABLE` |
| **Standards ouverts IETF / NIST / JSON** | JSON Schema Draft 2020-12, FIPS 180-4 SHA-256, RFC 3339, RFC 4648, RFC 9116 (`SECURITY.md`). Ces éditions sont courantes. | `test_schemas.py`, `sha256.rs`, `clock.rs`, `base64.rs` | `FONCTIONNEL_NON_PROUVE` (vecteurs de test, pas le texte intégral des normes) |
| **Pyramide normative internationale (PI & Contrats)** | Convention de Berne (OMPI), Convention de Vienne (CVIM/CISG 1980), Convention de New York (1958, arbitrage), Droit matériel suisse (CO) & *Loi sur les compagnies du Québec* (Partie III) | `CADRE_DIRECTEUR_OSBL_VALORISATION.md` (§I–V), `LICENSE` (`Apache-2.0`), `NOTICE` | 🔷 Architecture contractuelle (revue juridique requise par engagement) |

### 2.3 Universités, Recherche & Reproductibilité Scientifique

| Standard académique | Implémentation Supela | Artefact vérifiable | Statut |
|---|---|---|---|
| **Identité chercheur persistante (ORCID)** | Liée aux 6 thèses, `CITATION.cff`, `NOTICE` et manifeste signé Ed25519 | [ORCID 0009-0001-5361-6795](https://orcid.org/0009-0001-5361-6795) | ✅ Intégré |
| **Citation logicielle normalisée (CFF 1.2.0 / BibTeX / Zenodo DOI)** | Fichiers `CITATION.cff` à la racine des 2 dépôts + export `theses_orcid_0009.bib` + `orcid_works_v3.json` + workflow Release (`SHA256SUMS.txt` signé Fulcio/OIDC + Rekor) | `CITATION.cff`, `release-provenance-zenodo.yml`, `reports/theses_orcid_0009/` | ✅ Prêt (Zenodo DOI + bundle Fulcio/Rekor automatiques sur Release) |
| **Reproductibilité mathématique** | Vérificateurs exécutables. Le détail des statuts est dans `docs/VERIFICATION_REPORT.md`. | `scripts/verify_claims.py`, `supela_math_core.py` | Voir le rapport : une partie est `DEMONTRE`, une partie est en quarantaine |
| **Intégrité documentaire anti-orphelins (`Règle A12`)** | Bijection vérifiée entre arborescence du dépôt, `INDEX_CONSTITUTION.md`, schémas JSON, OPA Rego et encyclopédie HTML/MD | `scripts/verify_a12.py`, `scripts/vr_compliance_check.py` (20/20) | Déplacé en quarantaine : `quarantine/claims/NORMES-PROUVE.md` (statut : `FONCTIONNEL_NON_PROUVE`) |

---

## 3. Protocole de Reproductibilité pour Auditeur Indépendant

Un auditeur (université, administration ou défense) peut reproduire intégralement les preuves locales sans confiance préalable :

```bash
# 1. Vérifications statiques, bijection A12 et conformité VR-01..VR-20
ruff check src/ tests/ scripts/
mypy src/ scripts/verify_a12.py scripts/build_encyclopedie.py scripts/vr_compliance_check.py
python scripts/verify_a12.py
python scripts/vr_compliance_check.py

# 2. Suite complète Python + Mathématiques unifiées + 6 Thèses + OPA Rego v1
pytest -v
opa fmt --diff policies/ tests/rego/
opa check --strict policies/ tests/rego/
opa test policies/ tests/rego/ -v --explain=fails

# 3. Noyau Rust durci (0 dépendance externe, #![forbid(unsafe_code)])
cd rust/supela-guard-kernel
cargo fmt -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --locked --all-targets

# 4. Vérification indépendante d'un bundle Sigstore Fulcio/OIDC + Rekor (CI ou Release)
cosign verify-blob SHA256SUMS.txt \
  --bundle SHA256SUMS.txt.sigstore.json \
  --certificate-identity-regexp "^https://github\.com/gadboisjean1000-arch/omega-zero-4d/\.github/workflows/" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com"
```

> **Condition de scellement institutionnel (`NOTICE-HDR-ISO-Monolithe-Probant.md`) :** l'interdiction du qualificatif **« scellé en production »** demeure **absolue et active** tant que les trois prérequis complets ne sont pas raccordés et publiés au registre :
> 1. **Identité keyless Sigstore (`Fulcio/OIDC + Rekor`)** : ✅ raccordée et prouvée en CI (`Authenticité ≠ Validité ≠ Vérité` ; HSM souverain hors cloud optionnel) ;
> 2. **Ancrage matériel silicium (`tpm2_quote`)** : ⏳ non raccordé (aucune simulation) ;
> 3. **Audit externe indépendant** : ⏳ non réalisé.
> En l'absence des prérequis 2 et 3 publiés, tout état demeure strictement au niveau d'homologation/scellement local ou partiel.
