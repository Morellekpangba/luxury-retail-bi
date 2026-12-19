# Maison Orme · Rentabilité du retail omnicanal

**Étude de cas BI | Ange Koffi Morelle Kpangba | Python · SQLite · JavaScript**

La direction commerciale d’une maison de luxe fictive veut savoir où investir pour réduire les retours sans freiner les ventes. L’étude couvre 24 720 tickets de 2024 et 2025 à Paris, Lille et Lyon. Toutes les données sont simulées, avec une hausse volontaire du risque de retour sur le prêt-à-porter en ligne.

## Décision proposée

Tester un guide des tailles sur le site avant d’engager un déploiement national. Le prêt-à-porter en ligne concentre 287 des 429 retours supplémentaires. À volume 2025 constant, environ 175 de ces 287 retours s’expliquent par la hausse du taux, les autres par la croissance des ventes.

| Indicateur | 2024 | 2025 |
|---|---:|---:|
| Tickets | 11 700 | 13 020 |
| CA net HT | 6 235 721 € | 6 708 965 € |
| Contribution après coûts variables | 3 924 484 € | 4 189 270 € |
| Taux de contribution | 62,94 % | 62,44 % |
| Taux de retour | 7,68 % | 10,19 % |

Le CA net augmente de 7,6 % et la contribution de 6,7 %. Le coût des retours mérite donc une enquête, même si la contribution totale progresse. [Lire la note de décision](docs/decision.md).

## Deux formats disponibles

Télécharger le dépôt via **Code → Download ZIP**, puis extraire le dossier complet.

- **Power BI Desktop** — ouvrir [Orme.pbip](powerbi/Orme.pbip) sur Windows et cliquer sur **Actualiser**. Les données mensuelles sont intégrées. [Mode d’emploi et export PBIX](docs/power-bi.md).
- **Navigateur** — ouvrir [dashboard.html](dashboard.html) hors ligne.

Le rapport Power BI est fourni en sources PBIP. Ses définitions ont été contrôlées par schéma et ses données rapprochées du HTML. L’ouverture et le rendu dans Desktop restent à valider.

## Explorer le tableau de bord

Sélectionner **Web** puis **Prêt-à-porter** pour reproduire le diagnostic. Changer de ville pour examiner les écarts locaux.

## Reproduire les résultats

Depuis la racine, avec Python 3.10+ et sa bibliothèque standard, puis Node.js 18+ pour le dernier test uniquement.

```sh
python src/build.py
python -m unittest discover -s tests -v
node tests/dashboard.cjs
```

Le script régénère les CSV, la base SQLite locale et le tableau de bord. Le détail des ventes et la base sont générés à la demande. Les données agrégées sont incluses pour une lecture immédiate.

| Fichier | Utilité |
|---|---|
| [Cadrage et recette](docs/specifications.md) | Besoins, règles de calcul, limites et validation |
| [Simulation](src/build.py) | Source reproductible et génération des livrables |
| [Modèle](sql/model.sql) | Contraintes, rapprochement ventes et catalogue, agrégats |
| [Analyses](sql/analysis.sql) | Requêtes à exécuter dans data/retail.db après génération |
| [Données mensuelles](data/monthly.csv) | 576 combinaisons mois, ville, canal et catégorie |
| [Guide Power BI](docs/power-bi.md) | Ouverture du projet, modèle et mesures DAX |
| [Interface](src/template.html) | Source du tableau de bord autonome |

Cas pédagogique réalisé avec assistance IA. Les résultats décrivent les hypothèses du simulateur et ne représentent aucune entreprise réelle.
