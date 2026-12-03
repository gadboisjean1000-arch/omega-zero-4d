# Quarantaine épistémique Supela

Aucun fichier de cette quarantaine n'est une suppression. Les formulations d'origine sont recopiées ici **intactes**, puis retirées de l'endroit où elles se présentaient comme prouvées, conformes ou vraies. L'emplacement d'origine garde un pointeur du type :

`Déplacé en quarantaine : quarantine/… (statut : …)`

Le contenu démontré reste à sa place, avec le statut `DEMONTRE`.

## Statuts

| Statut | Sens |
|---|---|
| `DEMONTRE` | Preuve complète valide, ou vérification formelle / test exhaustif qui couvre l'énoncé. Reste dans le dépôt vivant. |
| `FONCTIONNEL_NON_PROUVE` | Le code ou un test s'exécute, sans preuve de l'énoncé affiché. |
| `CONJECTURE` | Hypothèse, extension candidate ou principe normatif non dérivé. |
| `FAUX` | Contre-exemple, tautologie présentée comme preuve, ou référentiel mal nommé. |
| `NON_VERIFIABLE` | Édition éventuellement identifiable, mais aucune clause citée et aucune certification externe. |

## Ce qui est conservé

- `quarantine/snapshots/LOIS_PROUVEES_SUPELA.md` et `.json` : copie du manifeste *avant* reclassement (verdict `CONFORME_AU_PERIMETRE_FORMALISE`, 12/12 « prouvées »).
- `quarantine/claims/` : chaque affirmation déplacée, avec le texte d'origine, le statut et la raison.
- `quarantine/verbatim/LIGNES_RETIREES.md` : chaque ligne retirée du vivant, hors les deux snapshots des lois déjà complets.

La page `docs/constitution/LOIS_PROUVEES_SUPELA.html` continue d'exister et d'être copiée vers `lois-prouvees.html` par le workflow Pages. Elle affiche les statuts réels, pas le verdict de conformité retiré.

Rien ici n'est une certification, une signature ou une approbation nouvelle.
