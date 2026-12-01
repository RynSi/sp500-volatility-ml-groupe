# Préparer l’oral à quatre

La présentation comporte dix diapositives et dure environ **9 min 20 s**, suivies de 3 à 5 minutes de questions selon les consignes. Répartir les parties ci-dessous avec les vraies contributions des quatre personnes. Chaque membre doit pouvoir répondre sur le tableau d’apprentissage, même hors de sa partie.

| Membre | Slides | Temps cible | Question à faire comprendre |
|---|---|---:|---|
| 1 | 1 à 3 | 2 min 05 | Quel risque veut-on prévoir, avec quelles données et pour quel usage ? |
| 2 | 4 à 5 | 2 min 10 | Comment passe-t-on des clôtures à la cible et pourquoi ces références ? |
| 3 | 6 à 7 | 2 min 15 | Comment garantit-on la chronologie et comment lire deux classements différents ? |
| 4 | 8 à 10 | 2 min 50 | Qu’est-ce que les écarts appariés permettent de conclure et quelles réserves restent ? |

## Fil d’oral

**Slides 1 à 3.** Partir d’une position dont l’exposition doit être adaptée au risque futur. Une prévision de taille des mouvements contribue à cette décision. Présenter l’indice de prix et le VIX. Justifier le retard du VIX par la convention conservatrice de séance et préciser que les horodatages de réception restent inconnus. Montrer la persistance des carrés et l’intérêt des moyennes à plusieurs vitesses.

**Slides 4 et 5.** Montrer une ligne fictive : à partir de 100, une clôture à 98 donne −2,02 % en logarithme. Le carré est positif. À une date t, les moyennes passées nourrissent la ligne, alors qu’on attend encore la réalisation de sa cible. RV20 et EWMA posent les références de persistance. GARCH estime un niveau de long terme et ramène la prévision vers lui. Le Ridge combine les variables corrélées avec pénalisation. Le Ridge hybride corrige EWMA, la version directe estime le niveau. Les arbres demandent si des interactions améliorent cette base.

**Slides 6 et 7.** Expliciter l’exemple de maturité : une dernière clôture de label en janvier empêche la ligne d’entrer dans le fit du début de janvier. Les variables de normalisation sont ajustées sur le passé. Les 37 dates de validation servent aux huit réglages, puis les 61 dates espacées servent au pseudo-test. Les pertes sont calculées sur les mêmes Y20. Le Ridge direct mène en QLIKE, la forêt en MAE annualisée. Expliquer les unités avant de citer le classement.

**Slides 8 à 10.** Le contraste H1 avec et sans VIX répond à la question marginale. La comparaison avec le VIX recalibré empêche de confondre l’utilité d’une donnée avec l’utilité d’un modèle complexe. Le gain moyen de GARCH coexiste avec 32 dates défavorables sur 61. Montrer les résultats 2021 de l’extension H13 et expliquer la rectification H4. Conclure qu’un outil de prévision du risque est une mesure à évaluer dans une future règle de décision.

## Répéter ces questions entre vous

**Que se passe-t-il quand deux variables racontent la même chose ?** Leurs poids OLS deviennent instables. Ridge pénalise la somme des carrés des coefficients. La dépendance des obs. dans le temps relève de la méthode d’évaluation par dates, distincte de la pénalisation.

**Pourquoi tester GARCH si EWMA existe déjà ?** EWMA fixe sa décroissance et n’impose aucun niveau à long terme. GARCH estime trois paramètres et prévoit une convergence de la variance espérée vers une valeur de fond. La baisse de QLIKE sur cet échantillon justifie de le présenter comme référence. En 2023, EWMA gagne.

**Pourquoi prendre ces paramètres de modèles ?** Grille volontairement petite sur validation annuelle : quatre pénalités Ridge, deux tailles minimales de feuille de forêt, deux limites du nombre de feuilles du boosting. Les transformations et la topologie du comparateur sont conservées lors de l’ablation du VIX. Voir [graphique de validation](../docs/FIGURES.md).

**Conclusion pour quelqu’un qui doit investir ?** Baisser la perte d’une prévision d’amplitude réduit une erreur de mesure du risque selon ce critère. Il faut une règle de position, des coûts, une cible de rendement et une épreuve économique indépendante pour répondre à une question de stratégie.

**Que fait l’audit de reproduction ?** Il retrouve prévisions, sélection et métriques avec les builds Conda d’origine. Un autre build numérique à versions nominales identiques fait échouer GARCH à une frontière. Voir [reproduction](../docs/REPRODUCTION.md).

Le [guide scientifique](../docs/GUIDE_EXPERIENCE.md) contient les dérivations et la correspondance avec le code. Les [diapositives](SP500_volatilite_ML.pdf) se régénèrent avec `scripts/build_presentation.py`.
