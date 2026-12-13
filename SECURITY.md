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
- Le processus parle HTTP en clair. Il n'observe pas si un proxy termine le TLS. Le journal de démarrage dit `tls: absent-at-process`. L'attente d'un proxy est une consigne d'exploitation, pas une mesure.
- Si `SUPELA_BEARER_TOKEN` est non vide, toutes les routes sauf `GET /healthz` exigent `Authorization: Bearer`. `hmac.compare_digest` compare des empreintes SHA-256 de taille fixe. Le temps de hachage du jeton présenté suit la longueur choisie par l'appelant. Le jeton configuré est toujours haché en entier. Aucune mesure ne couvre d'autres canaux temporels. Jeton absent ou vide : authentification désactivée. L'image conteneur ne pose pas de jeton, pour ne pas casser un déploiement existant.
- `GET /healthz` reste anonyme et n'entre pas dans le quota. Il ne renvoie aucun secret.
- Limite en mémoire, deux compartiments par adresse TCP (authentifié / non authentifié), défaut 60 requêtes / 60 s. `SUPELA_RATE_LIMIT=0` désactive la limite. `Retry-After` est le délai jusqu'à l'expiration de la requête la plus ancienne, arrondi à la seconde supérieure. Une table pleine évince l'entrée la moins récente. Derrière un proxy, l'adresse vue est celle du pair TCP. `X-Forwarded-For` n'est pas lu : il est falsifiable sans proxy de confiance. Le compteur n'est pas partagé entre processus. Un refus `401` ou `429` écrit une ligne JSON sur stderr (`event`, `peer`) sans jeton.

## Règles

- Un signalement de vulnérabilité exploitable ne doit pas passer par une issue publique. Il doit passer par GitHub Private Vulnerability Reporting.
- Ce dépôt ne doit pas être présenté comme certifié ISO/IEC 27001, ITSG-33, FIPS ou tout autre référentiel. « En convergence vers » ne doit désigner qu'un objectif.
- Une sauvegarde doit suivre [BACKUP.md](BACKUP.md). Elle ne doit pas être décrite comme une copie hors site.
- Une clé privée doit suivre [KEY_MANAGEMENT.md](KEY_MANAGEMENT.md). Elle ne doit pas être versionnée.
- La matrice [docs/conformite/MATRICE_VAGUE2.md](docs/conformite/MATRICE_VAGUE2.md) doit garder le statut `Partiel` tant qu'un écart résiduel est écrit sur la ligne.

## Ce que le dépôt vérifie

Le pipeline CI exécute les tests, des empreintes SHA-256 des binaires `opa` et `cosign`, CodeQL (Python, Rust) et des audits `pip-audit` / `cargo audit`. L'étape d'audit est en `continue-on-error` : un avis futur reste dans le journal et ne fait pas échouer le workflow à lui seul.

Non démontré : certification, test d'intrusion indépendant, WORM matériel, TPM, et absence de vulnérabilité.
