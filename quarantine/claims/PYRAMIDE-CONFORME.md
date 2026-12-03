# Verdict de conformité de la pyramide normative

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/LOIS_PROUVEES_SUPELA.md` et `run_supela_laws_suite`.  
**Pointeur vivant :** `Déplacé en quarantaine : quarantine/claims/PYRAMIDE-CONFORME.md (statut : FAUX)`

## Texte d'origine (intact)

- Verdict : `CONFORME_AU_PERIMETRE_FORMALISE`
- « Pyramide normative internationale (`wiki.private.law` élevé & corrigé) | `True` »
- Verdict de cas : `ALIGNEMENT_NORMATIF_VERIFIE_SOUS_REVUE_JURISTE`
- « en verrouillant la conformité impérative »
- « Supela au sommet du droit privé & public »

## Raison

`MultiJurisdictionStructureCheck.evaluate` recopie des booléens fournis par l'appelant. Le cas « valide » passe `economic_substance_verified=True` sans pièce. Le même appel avec un domicile fictif et les mêmes drapeaux produit encore un modèle sans violation. Ce n'est pas une conformité à la Loi sur les compagnies, au CO suisse, à la CVIM, à la Convention de New York, à NIS2, à DORA ni à l'AI Act. Aucune certification externe n'existe dans le dépôt.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `PYRAMIDE-CONFORME`).
