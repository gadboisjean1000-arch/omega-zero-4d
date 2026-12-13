# Sauvegarde du dépôt

Objectif seulement : en convergence vers ISO/IEC 27001:2022 A.8.13 et ITSG-33 / NIST SP 800-53 CP-9. **Aucune certification.**

## Règles

- Le workflow `.github/workflows/backup.yml` doit s'exécuter chaque semaine et doit pouvoir être lancé à la main (`workflow_dispatch`).
- Il doit cloner un miroir de toutes les références, créer un `git bundle --all`, calculer l'empreinte SHA-256 du fichier bundle et la contrôler (`sha256sum -c`) avant publication.
- Le même job doit restaurer le bundle (`git bundle verify`, `git clone` du bundle) et doit refuser de continuer si le `HEAD` restauré diffère du `HEAD` du miroir.
- L'artefact (bundle + empreinte) doit être conservé 90 jours par le mécanisme d'artefacts GitHub Actions.
- Cet artefact ne doit pas être décrit comme une copie hors site, ni comme une copie chiffrée, ni comme un dépôt chez un autre fournisseur. Il doit rester identifié comme une copie sur l'infrastructure GitHub, le même fournisseur que le dépôt d'origine.
- L'empreinte SHA-256 porte sur le fichier bundle. Elle ne doit pas être présentée comme un changement d'algorithme de Git : les objets Git de ce dépôt restent en SHA-1. Le message `git bundle verify` qui cite `sha1` désigne cet algorithme d'objets, pas l'empreinte du fichier.
- Le propriétaire doit décider et réaliser, hors de ce dépôt, une copie chiffrée chez un autre fournisseur. Ce dépôt ne la crée pas.

## Écart qui demeure

La copie reste sur GitHub (artefact du même compte, même fournisseur). Ce n'est pas une sauvegarde hors site chiffrée. Cet écart est au propriétaire du dépôt.
