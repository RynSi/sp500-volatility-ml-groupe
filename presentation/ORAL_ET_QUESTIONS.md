# Préparer l’oral à quatre

La présentation comporte dix diapositives. L’oral dure 9 min 20 s dans ce déroulé, suivi de 3 à 5 minutes de questions. Les quatre membres prennent la parole selon leurs contributions réelles.

| Membre | Diapositives | Durée | Question |
|---|---:|---:|---|
| 1 | 1 à 3 | 2 min 05 | Quel risque cherche-t-on à prévoir et que montrent les données ? |
| 2 | 4 à 5 | 2 min 10 | Comment construit-on la cible et les variables, et comment apprennent les modèles ? |
| 3 | 6 à 7 | 2 min 15 | Comment évaluer une prévision à vingt séances et lire le classement ? |
| 4 | 8 à 10 | 2 min 50 | Qu’est-ce que les comparaisons établissent et que reste-t-il à vérifier ? |

## Fil d’oral

**Diapositives 1 à 3.** Partir d’un gérant qui doit ajuster son exposition au risque. Une prévision d’amplitude aide à choisir une taille de position adaptée. Expliquer le choix du SPX, car le VIX est construit à partir des options sur ce même indice. SPY est un ETF coté qui suit l’indice et dont il faut définir le traitement des distributions. La série réelle a 2 512 clôtures alignées sur les séances NYSE. Le VIX est décalé d’une séance par convention conservatrice, tandis que les heures de réception historiques restent inconnues. Montrer que les carrés des rendements présentent une autocorrélation plus persistante sur le développement. Le test ARCH-LM reste un diagnostic descriptif sur une série hétéroscédastique.

**Diapositives 4 à 5.** Partir de deux clôtures successives. Prendre le logarithme du rapport entre les deux prix, puis mettre le résultat au carré pour mesurer l’amplitude du jour. Le risque réalisé est la moyenne des carrés des vingt mouvements à venir. Les variables de la date t résument le passé. Fenêtres 5, 20 et 60 pour l’amplitude, part des carrés provenant des jours de baisse, mémoire signée pondérée sur soixante séances. Sa demi-vie de cinq séances signifie que le poids est divisé par deux tous les cinq pas de retard avant normalisation des poids. On divise la somme pondérée par la volatilité EWMA pour comparer des périodes de niveaux de risque différents. RV20 et EWMA posent les références de persistance. GARCH fait revenir la variance attendue vers un niveau de long terme. Ridge stabilise les coefficients, les arbres testent les interactions, le VIX recalibré mesure ce que les seules options apportent.

**Diapositives 6 à 7.** Une dernière clôture de cible en janvier empêche la ligne d’entrer dans l’ajustement du début de janvier. La standardisation s’estime sur le passé. Les 37 origines de validation servent aux huit réglages, puis les 61 origines espacées servent au pseudo-test. Une QLIKE plus faible est favorable. Cette perte compare la prévision et la cible en rapport et pénalise fortement une sous-estimation importante. La MAE annualisée mesure une distance en points de volatilité après transformation par racine carrée. Le Ridge direct mène en QLIKE et la forêt en MAE annualisée. La série quotidienne de diagnostic contient des cibles qui se recouvrent, raison de garder la grille espacée comme comparaison principale.

**Diapositives 8 à 10.** Ajouter le VIX au même Ridge hybride répond à une ablation. La QLIKE moyenne baisse d’environ 0,01574. Le gain est positif sur 37 dates et négatif sur les 24 autres. Face au VIX seul recalibré, l’écart moyen du Ridge direct vaut environ 0,00140 et son intervalle traverse zéro. La neuvième diapositive retire chaque année à tour de rôle. Les pertes des autres années sont pondérées par leur effectif. Le gain de mémoire signée passe de +0,01302 à −0,00286 sans 2025. En 2025 seul, il est de +0,07168. Dans le même contrôle, l’ajout du VIX reste positif pour les cinq années retirées. La part négative ajoutée seule aux amplitudes avait légèrement dégradé la perte moyenne (−0,000259), détail conservé dans le cours. Une étude de la courbe demanderait des clôtures réelles aux différentes maturités avec un contrat de données vérifié et des dates communes au VIX recalibré. Terminer en ramenant le résultat à une mesure prévisionnelle du risque.

## Questions à préparer

**Pourquoi SPX et pas SPY ?** Le VIX utilise les options sur SPX. Le S&P 500 chez FRED fournit une cible d’indice de prix avec un calendrier vérifiable. SPY fournit une mesure sur un instrument négociable dont le prix et les distributions demandent leur propre convention. Garder les dates et les variables communes permettrait de tester séparément le passage de l’indice à l’ETF.

**Pourquoi garder GARCH et EWMA ?** EWMA fixe sa décroissance et adapte son état à chaque rendement. GARCH estime une constante, un poids du carré et une inertie. Sa variance de long terme ramène les horizons éloignés vers un niveau de fond. Il gagne en QLIKE moyenne et subit 32 dates défavorables sur 61. Présenter le contraste moyen et la distribution des écarts éclaire la différence.

**Pourquoi prendre ces réglages ?** Quatre pénalités Ridge, deux minima de feuille de forêt et deux maxima de feuilles pour boosting ont été comparés sur validation annuelle. Ridge et les autres variantes gardent les réglages sélectionnés lorsque l’on ajoute une variable. Ce contrôle facilite l’attribution de l’écart à l’ajout d’information. La pénalité de Ridge stabilise les coefficients face à des variables corrélées. Le recouvrement des cibles se traite par l’évaluation temporelle.

**Pourquoi tester la pente et la courbure ?** Deux courbes peuvent avoir le même niveau à 30 jours et traduire des anticipations différentes aux autres horizons. Un écart entre échéances renseigne sur la concentration du risque dans le temps. Une composante principale cherche une direction de variance des entrées. Son pouvoir prédictif se juge ensuite sur le test. Le centrage, la mise à l’échelle et les axes sont appris sur le train.

**Quel est le lien avec un portefeuille ?** Une prévision de l’amplitude future peut éclairer un budget de risque. Pour mesurer l’effet d’une décision de portefeuille, il faudrait définir les instruments et les heures de disponibilité, puis évaluer des positions et leurs coûts selon une procédure séparée.

## Sources pour vérifier les chiffres

- Expérience historique et vérifications dans [les résultats agrégés](../results/historique.json).
- Séries de marché et définition du VIX. [FRED SP500](https://fred.stlouisfed.org/series/SP500) et [méthode Cboe](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- Dérivations, contexte historique et protocole dans [le cours](../COURS_PROJET.md). Le [support en PDF](SP500_volatilite_ML.pdf) se génère avec `python presentation/build.py` après création des figures requises.
