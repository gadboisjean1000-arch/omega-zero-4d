# Politique de sécurité

Ce dépôt est maintenu par une seule personne. Il n'a **aucune certification**
(ISO/IEC 27001, ITSG-33, ou toute autre). « En convergence vers » désigne un
objectif d'ingénierie, pas une conformité démontrée.

## Signaler une vulnérabilité

Ne pas ouvrir d'issue publique pour une faille exploitable.

Utiliser **GitHub Private Vulnerability Reporting** sur ce dépôt :
[Security → Advisories → Report a vulnerability](https://github.com/gadboisjean1000-arch/omega-zero-4d/security/advisories/new).

Indiquer le commit, un cas reproductible minimal et l'impact. Ne pas inclure de secret.

**Accusé de réception : sous 7 jours.** Une correction peut prendre plus longtemps.
Il n'y a pas d'astreinte.

## Versions prises en charge

| Composant | Prise en charge |
|---|---|
| Branche `main` (Python ≥ 3.11) | oui |
| `rust/supela-guard-kernel` 0.1.0 | oui |
| Autres branches, tags et forks | non |

## Serveur HTTP (`src/omega_zero/server.py`)

- Écoute **`127.0.0.1`** par défaut. `HOST` surcharge cette valeur. `0.0.0.0` n'est utilisé que si l'opérateur le fixe. Le `Dockerfile` le fait pour Cloud Run.
- Le processus parle HTTP en clair. **La terminaison TLS est attendue au proxy** (Cloud Run ou reverse proxy). Ce module ne fournit pas de certificat.
- Si `SUPELA_BEARER_TOKEN` est non vide, toutes les routes sauf `GET /healthz` exigent `Authorization: Bearer`. La comparaison est à temps constant (empreinte SHA-256, puis `hmac.compare_digest`). Jeton absent ou vide : authentification désactivée.
- `GET /healthz` reste anonyme pour les sondes de vivacité. Il ne renvoie aucun secret.
- Limite simple en mémoire : `SUPELA_RATE_LIMIT` requêtes par `SUPELA_RATE_LIMIT_WINDOW_SECONDS` et par adresse TCP (défaut 60 / 60 s). `SUPELA_RATE_LIMIT=0` désactive la limite. Derrière un proxy, l'adresse vue est celle du proxy. Le compteur n'est pas partagé entre processus.

## Ce que le dépôt vérifie

Le pipeline CI exécute les tests, des empreintes SHA-256 des binaires `opa` et `cosign`, CodeQL (Python, Rust) et des audits `pip-audit` / `cargo audit`. L'étape d'audit est en `continue-on-error` : un avis futur reste dans le journal et ne fait pas échouer le workflow à lui seul.

Non démontré : certification, test d'intrusion indépendant, WORM matériel, TPM, et absence de vulnérabilité.
