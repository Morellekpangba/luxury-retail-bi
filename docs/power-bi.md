# Maison Orme dans Power BI Desktop

## Première ouverture

1. Télécharger le ZIP du dépôt, puis tout extraire dans un dossier court, par exemple C:\BI. Conserver Orme.Report et Orme.SemanticModel à côté de Orme.pbip.
2. Dans une version récente de Power BI Desktop pour Windows, ouvrir powerbi/Orme.pbip. Si nécessaire, activer les options de préversion des projets Power BI et du format de rapport amélioré PBIR, puis redémarrer Desktop.
3. Sélectionner **Accueil → Actualiser** pour charger les données du modèle. La première ouverture peut afficher des visuels vides avant cette étape.
4. Vérifier les chiffres ci-dessous. Pour obtenir un fichier unique, utiliser **Fichier → Enregistrer sous** et choisir **Power BI Desktop (*.pbix)**.

## Modèle en étoile

La table Ventes contient une ligne par période, canal, ville et univers. Les quatre dimensions filtrent Ventes par des relations un-à-plusieurs à sens unique. Les mois de 01 à 12 regroupent les deux années. Les mesures annuelles fixent l’année en conservant les autres filtres. Les variations divisent l’écart par la valeur de 2024.

Power Query lit une copie Base64 du CSV mensuel, promeut les en-têtes et convertit les volumes et montants en entiers. La source est autonome. Pour changer le jeu de données, remplacer data/monthly.csv en respectant sa structure puis lancer `python src/powerbi.py` depuis la racine. Cette commande régénère les définitions du rapport et du modèle. Sauvegarder les éventuelles modifications manuelles avant de la lancer.

## Mesures principales

Les 21 mesures sont définies dans [model.bim](../powerbi/Orme.SemanticModel/model.bim). Exemples en syntaxe DAX internationale, à lire séparément.

```dax
CA net = SUM('Ventes'[raw_revenue])
Contribution = SUM('Ventes'[raw_contribution])
Taux contribution = DIVIDE([Contribution], [CA net])
Taux retour = DIVIDE([Retours], [Tickets])
CA net 2025 = CALCULATE([CA net], 'Calendrier'[Année] = "2025")
Variation CA net = DIVIDE([CA net 2025] - [CA net 2024], [CA net 2024])
```

## Recette Desktop

- Sans sélection, contrôler 6 708 965 € nets et 4 189 270 € de contribution en 2025.
- Sélectionner Web et Prêt-à-porter. Vérifier 1 596 tickets, 498 retours et un taux de retour de 31,20 %.
- Sélectionner Lille puis effacer les trois sélections. Vérifier le retour aux totaux initiaux.

Les tests hors Desktop contrôlent les données, les relations et les références des visuels. Le moteur DAX et le rendu nécessitent une validation dans Desktop.

[Documentation Microsoft sur les projets Power BI](https://learn.microsoft.com/fr-fr/power-bi/developer/projects/projects-overview)
