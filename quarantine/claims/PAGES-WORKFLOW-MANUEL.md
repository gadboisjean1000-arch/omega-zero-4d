# GitHub Pages « strictement manuel »

**Statut :** `FAUX`  
**Emplacement d'origine :** fiche `MAT-06-AMELIORATION-AUTO`, champ `notes`, généré par `scripts/build_encyclopedie.py`.

## Texte d'origine (intact)

« Matérialisée directement dans le workflow GitHub Pages strictement manuel (workflow_dispatch). »

## Raison

`.github/workflows/pages-encyclopedie.yml` se déclenche sur `push` vers `main` et sur `workflow_dispatch` (changement déjà fusionné par la PR #14, fichier non modifié par la présente vérification). Le workflow n'est plus strictement manuel.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `PAGES-MANUEL`).
