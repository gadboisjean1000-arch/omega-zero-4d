# Cellules « prouvé » de la matrice institutionnelle

**Statut :** `FONCTIONNEL_NON_PROUVE` pour les mécanismes présents dans le dépôt ; le mot « prouvé » est retiré des cellules vivantes.  
**Emplacement d'origine :** `docs/constitution/MATRICE_CONFORMITE_INSTITUTIONNELLE.md`, sections 2.1 à 2.3.  
**Pointeur vivant :** `Déplacé en quarantaine : quarantine/claims/NORMES-PROUVE.md (statut : FONCTIONNEL_NON_PROUVE)`

## Texte d'origine (intact)

- « NIST SP 800-218 (SSDF) — PO / PS / PW / RV | … | ✅ Prouvé (CI) »
- « Mémoire sûre & surface d'attaque minimale | … | ✅ Prouvé (CI) »
- « Intégrité supply-chain CI (SLSA aligné) | … | ✅ Mécanisme prouvé »
- « Cloisonnement Zero-Trust & Quorum recalculé | … | ✅ Prouvé (OPA) »
- « Journalisation immuable (WORM) | … | ✅ WORM logique prouvé »
- « Identité cryptographique keyless … | … | ✅ Prouvé en CI (Fulcio/OIDC + Rekor) »
- « ISO/IEC 42001:2023 & NIST AI RMF 1.0 | … | 🔷 Aligné + ✅ Garde-fous prouvés »
- « UE AI Act & Québec Loi 25 | … | 🔷 Aligné + ✅ Tests anonymisation » (le fragment « tests » décrit des tests, pas une conformité)
- « Standards ouverts IETF / NIST / JSON | … | ✅ Vecteurs vérifiés »
- « Reproductibilité mathématique | … | ✅ Prouvé localement & CI »
- « Intégrité documentaire anti-orphelins (`Règle A12`) | … | ✅ Prouvé (0 orphelin) »

## Raison

Ruff, mypy, cargo, OPA, l'empreinte SHA-256 de deux binaires et une suite de tests sont des contrôles exécutables. Ils ne constituent pas une preuve de conformité à SSDF (PO.1–RV.3), à un niveau SLSA, à l'AI RMF (Govern, Map, Measure, Manage), à l'AI Act ni à la Loi 25. Aucun certificat d'organisme accrédité n'est dans le dépôt. Le détail des éditions courantes est dans `docs/VERIFICATION_REPORT.md`.

**Preuve reproductible :** `scripts/verify_claims.py` (claims `NORME-*`).
