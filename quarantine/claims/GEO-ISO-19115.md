# Topologie géodésique et conformité ISO 19115

**Statut :** `FAUX`  
**Emplacement d'origine :** `docs/constitution/LOIS_PROUVEES_SUPELA.md`, section 4, et `GeoTopologyEngine.build_iso19115_metadata`.  
**Pointeur vivant :** `Déplacé en quarantaine : quarantine/claims/GEO-ISO-19115.md (statut : FAUX)`

## Texte d'origine (intact)

- « Topologie géodésique 4D & ISO 19115 (apports ArcGIS Pro en 0 $ PMU) | `True` »
- « Topologie de géodatabase (MUST_NOT_OVERLAP, MUST_BE_COVERED_BY, MUST_NOT_HAVE_GAPS) exécutable en Python pur (0 licence propriétaire). »
- « Cube Spatio-Temporel 4D (lon, lat, époque UTC, niveau normatif) relié aux états gouvernés Supela. »
- « Branch Versioning multi-acteurs avec détection déterministe des conflits concurrents sans écrasement silencieux. »
- « Métadonnées normalisées ISO 19115-1 / ISO 19139 avec lignage cryptographique SHA-256 et ORCID. »
- `"standard": "ISO 19115-1 / ISO 19139"`

## Raison

Le code compare des rectangles alignés sur les axes et des aires en degrés carrés. Ce n'est pas une distance géodésique sur l'ellipsoïde. Le dictionnaire produit n'est pas un enregistrement ISO 19115-1 ni un XML ISO 19139. ISO 19139:2007 encodait ISO 19115:2003 ; l'encodage XML actuel du modèle 19115-1 est ISO 19115-3:2023. Le drapeau `zero_silent_overwrite: True` était une constante, pas une observation d'un moteur ArcGIS.

La comparaison de rectangles (chevauchement, couverture, trou d'aire positive) reste démontrée pour ce prédicat, séparément de cette revendication.

**Preuve reproductible :** `scripts/verify_claims.py` (claim `GEO-ISO`).
