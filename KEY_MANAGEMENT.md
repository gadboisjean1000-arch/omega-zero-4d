# Gestion des clés

Objectif seulement : en convergence vers ISO/IEC 27001:2022 A.8.24 et ITSG-33 / NIST SP 800-53 SC-12. **Aucune certification.** Ce document ne porte pas une homologation FIPS, ni un module cryptographique évalué.

## Ce qui existe dans le dépôt

- `src/omega_zero/attestation.py` produit des signatures Ed25519. Les essais génèrent des clés dans le processus. Elles ne sont pas une identité de production.
- Le job CI de mécanisme Cosign génère une paire jetable (`COSIGN_PASSWORD` d'essai) et ne la publie pas.
- `.gitignore` ignore `cosign.key` et `cosign.pub`.
- Le job keyless Fulcio/OIDC signe avec l'identité éphémère du workflow GitHub. Ce n'est pas un HSM ni un KMS du propriétaire.

## Règles

- Une clé privée ne doit pas être versionnée. `cosign.key` ne doit pas être commité.
- Un essai doit générer sa propre clé et ne doit pas réutiliser une clé de production.
- La paire jetable du CI ne doit pas être déclarée identité de production.
- Une clé de production ne doit pas être tenue pour présente dans ce dépôt tant que le propriétaire n'opère pas un HSM, un KMS ou une identité Fulcio de production documentée par lui.
- Un secret, un jeton ou une clé privée ne doit pas apparaître dans une issue, un journal CI ou un message de commit.
- Ce document ne doit pas être cité comme preuve qu'une clé est sauvegardée, escrowée ou certifiée. Aucune de ces propriétés n'est réalisée ici.

## Écart qui demeure

Il n'y a pas de politique opératoire de rotation, d'escrow ou de destruction de clés de production, parce qu'il n'y a pas de clé de production dans le dépôt. Cet écart est au propriétaire du dépôt.
