# Formules, unités et preuves

## EWMA

Supposons que l'espérance du rendement conditionnel soit nulle et que l'état u représente le second moment conditionnel de la prochaine séance. Si on applique la récurrence à t+1, on obtient sous l'information disponible en t :

$$
\mathbb E_t[u_{t+1}]
=\lambda u_t+(1-\lambda)\mathbb E_t[r_{t+1}^2]
=\lambda u_t+(1-\lambda)u_t=u_t.
$$

Par application successive de cette identité, toute moyenne de prévisions de carrés futurs est égale à l'état courant. Une moyenne conditionnelle non nulle obligerait à distinguer second moment et variance. La version utilisée suppose la moyenne nulle pour la référence, sans imposer que les rendements réalisés aient une moyenne exactement nulle.

## Recalibrer un niveau par QLIKE

Soit f une suite de prévisions positives, Y les labels mûrs et c un multiplicateur positif. La partie de la perte moyenne dépendant de c est

$$
Q(c)=\frac{A}{c}+\log c+\text{constante},
\qquad
A=\frac{1}{n}\sum_{i=1}^{n}\frac{Y_i}{f_i}.
$$

En effet, le terme de rapport donne la moyenne des ratios divisée par c. Le logarithme du rapport apporte un log c de signe positif. Alors

$$
Q'(c)=\frac{c-A}{c^2}.
$$

Elle est négative sous A et positive au-dessus. A est donc le minimum unique si A est strictement positif. C'est la moyenne des ratios individuels, pondération égale des lignes, et les dates admissibles sont celles de l'apprentissage. Le passage au futur n'est pas garanti si la distribution du ratio change. Le recul d'EWMA recalibrée dans le pseudo-test est compatible avec cette limite.

## Ridge

Après standardisation sur le seul train, soit Z la matrice des variables, y la cible régressée en logarithme, a la constante non pénalisée et b le vecteur de coefficients. Scikit-learn résout le problème de somme d'erreurs :

$$
\min_{a,b}\;\lVert y-a\mathbf1-Zb\rVert^2+\alpha\lVert b\rVert^2.
$$

Les colonnes de Z sont centrées sur l'apprentissage, donc la condition du premier ordre en a donne la moyenne de y. La condition en b s'écrit alors

$$
(Z^\top Z+\alpha I)b=Z^\top(y-\bar{y}\mathbf 1).
$$

Pour tout vecteur non nul v, la forme quadratique vaut la norme au carré de Zv plus alpha fois la norme au carré de v. Si alpha est positif, elle est strictement positive et les coefficients sont identifiés, même en présence de colonnes corrélées. L'OLS sans pénalité ne bénéficie pas de cette garantie en cas de dépendance exacte. Le projet utilise le solveur auto de Ridge de la bibliothèque, sans écrire d'inverse ni annoncer une descente de gradient. Les coefficients standardisés sont archivés par année.

Si le modèle s'écrit log Y = log u + prédiction g + résidu e, alors Y = u exp(g) exp(e). En remplaçant le dernier facteur par sa moyenne d'apprentissage, on obtient le smearing global. En prévision directe, u vaut un dans ce calcul. Cette approximation est discutable quand la distribution de e varie avec les entrées. Le ratio de calibration moyen est donc publié pour tester empirique­ment l'ordre de grandeur.

## GARCH

La prévision à un pas s'appuie sur le dernier carré observé et la variance conditionnelle de sa séance. Pour les pas suivants, l'espérance du carré futur est la variance du pas précédent sous l'hypothèse de moyenne conditionnelle nulle.

$$
h_{t+1|t}=\omega+\alpha r_t^2+\beta h_t,
\qquad
h_{t+k|t}=\bar h+(\alpha+\beta)^{k-1}(h_{t+1|t}-\bar h),
\qquad
\bar h=\frac{\omega}{1-\alpha-\beta}.
$$

On moyenne k de 1 à 20, ce qui explique le terme de décroissance moyen de l'implémentation vectorisée. Le moteur individuel repris pour ce benchmark utilise une quasi-vraisemblance gaussienne, des rendements multipliés par cent pour conditionner l'échelle, une initialisation sur les 75 premiers carrés d'apprentissage au plus, trois départs préfixés, SLSQP et une contrainte de persistance inférieure à 0,999. Les sorties reviennent en unités décimales au carré. Le meilleur objectif parmi les succès faisables est retenu. Le statut logiciel et les paramètres sont conservés dans le JSON du lot. Aucun optimum global n'est inféré.

## VIX et pertes

Le VIX synthétise des prix d'options SPX à plusieurs strikes, pondérés dans la construction d'une variance annualisée à 30 jours calendaires. Sous les conventions du projet, sa transformation est :

$$
v_t^{VIX}=\frac{(VIX_{t-1}/100)^2}{252}.
$$

C'est une représentation cohérente en ordre de grandeur avec des carrés de rendements quotidiens. La différence de mesure (prix d'options risque-neutres contre observations physiques futures), de sous-période (30 jours calendaires contre 20 séances) et de prime de risque subsiste. Les résultats VIX brut et calibré sont présentés ensemble.

Pour une cible Y et une prévision f positives, QLIKE est convexe dans le ratio Y/f et vaut zéro quand ce ratio vaut un. MAE et RMSE sur Y gardent les unités de variance quotidienne. Le R² hors échantillon relatif à EWMA divise la somme des erreurs carrées du modèle par la somme des erreurs carrées d'EWMA, avant de soustraire le rapport à un. Le R² classique emploie la dispersion autour de la moyenne réalisée dans son dénominateur. Un classement QLIKE différent du classement par RMSE est donc possible. La robustesse au bruit exposée chez Patton repose sur des hypothèses et n'est pas une preuve d'absence de biais de la cible du projet.
