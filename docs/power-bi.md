# Reprise dans Power BI Desktop

Importer data/monthly.csv en UTF-8 avec séparateur virgule. Nommer la table monthly. Conserver period en texte et les cinq colonnes de volumes et montants en nombres entiers. Créer les colonnes calculées suivantes séparément.

```dax
Annee = VALUE(LEFT(monthly[period], 4))
Mois = VALUE(RIGHT(monthly[period], 2))
```

Créer chaque mesure séparément. Les formules utilisent les séparateurs DAX internationaux.

```dax
CA net = SUM(monthly[revenue])
Contribution totale = SUM(monthly[contribution])
Taux contribution = DIVIDE([Contribution totale], [CA net])
Taux retour = DIVIDE(SUM(monthly[returns]), SUM(monthly[tickets]))
CA precedent =
VAR AnneeChoisie = SELECTEDVALUE(monthly[Annee])
RETURN IF(NOT ISBLANK(AnneeChoisie),
    CALCULATE([CA net], monthly[Annee] = AnneeChoisie - 1))
Variation CA = DIVIDE([CA net] - [CA precedent], [CA precedent])
```

Filtrer les cartes sur 2025. Ajouter des segments city, channel et category. Pour le graphique mensuel, utiliser Mois en axe catégoriel, Annee en légende et CA net en valeur, avec les deux années visibles. Ajouter un graphique par category sur le taux de retour 2025. Vérifier les montants avec la recette avant diffusion.
