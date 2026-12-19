# Contrat de données et recette

La direction commerciale compare les années civiles complètes. Le responsable e-commerce doit pouvoir isoler un canal et un univers, puis comparer les villes. Le contrôle de gestion rapproche les montants des tickets avec les totaux affichés.

## Modèle

- **product** — une ligne par sku, avec category, prix catalogue HT (price) et coût d’achat (cost), en euros entiers. Huit références à coût constant.
- **sale** — une ligne par ticket mono-article. period au format AAAA-MM, channel pour le canal, city pour la zone de vente ou de livraison, sku pour le lien au catalogue, discount en pourcentage, returned égal à 1 si remboursé intégralement.
- **economics** — jointure plusieurs-vers-un avec product. Les prix sont divisibles par dix. Le montant payé vaut price × (100 − discount) / 100.
- **monthly** — regroupement par mois, canal, ville et catégorie. tickets compte toutes les ventes initiales, returns les remboursements et billed la facturation après remises avant retours.

Le CA net (revenue) exclut les tickets remboursés. La contribution (contribution) déduit le coût des pièces conservées, 12 € de traitement web ou 4 € en boutique par ticket et 18 € par retour. Toutes les pièces retournées sont revendables. Les charges fixes restent hors périmètre. Le taux de contribution divise la somme des contributions par le CA net. Le taux de retour divise la somme des retours par les tickets.

La simulation utilise une graine fixe et des cohortes closes. En production, valider la clôture des remboursements, historiser les coûts et traiter les retours partiels à la ligne avant agrégation. Une actualisation mensuelle incomberait à l’équipe BI.

## Critères de recette

| Action | Résultat attendu |
|---|---|
| Rembourser un article web à 100 € remisé de 10 %, coût 40 € | CA nul, contribution −30 € au lieu de 38 € |
| Charger un ticket déjà présent | Rejet par clé primaire |
| Filtrer Web et Prêt-à-porter | 1 596 tickets, 498 retours et 559 046 € de CA net en 2025 |
| Réinitialiser | Deux canaux et 6 708 965 € de CA net en 2025 |
| Réconcilier les deux années | 24 720 tickets, 2 225 retours, 12 944 686 € nets |

Les tests Python contrôlent le cas de remboursement, les doublons, les liens produit, les agrégats et l’exécution des requêtes. Le test Node simule les contrôles du tableau de bord et vérifie les 60 combinaisons de filtres.
