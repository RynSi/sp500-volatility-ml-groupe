# Figures et interprétation

Cette galerie accompagne les [résultats du projet](../research/RESULTS.md), la [méthodologie](../research/METHODOLOGY.md) et le [dictionnaire des variables](../research/FEATURE_DICTIONARY.md). Les figures décrivent des observations et des prévisions archivées. Elles ne démontrent ni causalité, ni rentabilité d'une stratégie.

Trois populations doivent rester distinctes :

- **Exploration de développement** : 1 200 origines du 1 mars 2017 au 2 décembre 2021, dont les labels se terminent au plus tard le 31 décembre 2021.
- **Comparaison principale** : 61 origines espacées de vingt séances entre janvier 2022 et octobre 2026. Les fenêtres cibles ne partagent pas de rendement, mais les pertes peuvent rester dépendantes.
- **Extension H13 de développement** : 37 origines de 2019–2021. Elle sert à explorer une nouvelle hypothèse, sans constituer une confirmation sur une période nouvelle.

La cible est le second moment quotidien moyen sur les vingt prochaines séances. Le rendement logarithmique du jour est calculé entre deux clôtures successives.

$$
Y_t=\frac{1}{20}\sum_{h=1}^{20}r_{t+h}^{,2},
\qquad
r_t=\log\!\left(\frac{C_t}{C_{t-1}}\right).
$$

Le passage à une volatilité annualisée en points utilise la quantité $100\sqrt{252Y_t}$. Cette transformation de présentation ne mesure directement ni la volatilité latente ni la variance du rendement cumulé.

## 1. Distribution des rendements : histogramme et comparaison normale

![Histogramme des rendements normalisés et graphique quantile-quantile normal sur le développement](figures/01_distribution.png)

L'histogramme représente la répartition des rendements après normalisation descriptive. Celle-ci change leur centre et leur échelle ; elle ne supprime pas leur dépendance ou leur variation de risque. Dans le graphique quantile-quantile, un alignement sur la droite de référence correspondrait à une distribution proche de la normale. Des écarts dans les extrémités signalent que les événements extrêmes sont mal décrits par cette référence.

Sur les 1 200 observations de développement, l'asymétrie archivée vaut **−1,14** et l'excès de kurtosis **21,51**. Les baisses extrêmes et les queues épaisses comptent donc dans cet échantillon. Ces statistiques ne permettent pas de prévoir le prochain choc ou d'en déterminer la cause. Les observations extrêmes restent dans l'étude. Une normalisation descriptive de ce graphique n'est pas la standardisation utilisée par les modèles, qui est apprise séparément dans chaque train.

## 2. Dépendance des rendements et de leurs carrés

![Autocorrélations des rendements et des rendements au carré aux retards de une à vingt séances](figures/02_dependance.png)

L'autocorrélation compare une série avec elle-même décalée dans le temps. Les carrés retiennent l'amplitude des mouvements sans leur direction. Leur persistance motive l'utilisation de moyennes historiques et de filtres comme EWMA ou GARCH.

Au retard d'une séance, les valeurs archivées sont **−0,244 pour les rendements** et **+0,509 pour les carrés**. Il serait donc incorrect de décrire les rendements comme dépourvus de dépendance dans ce développement. Cette autocorrélation ne prouve cependant pas un rendement prévisible et exploitable après frais. Le diagnostic ARCH-LM de l'audit et le Ljung–Box sur les carrés soutiennent la discussion d'un risque variable ; leurs approximations asymptotiques et leur sensibilité aux extrêmes imposent une lecture prudente. Une p-value numérique affichée à zéro signifie une limite de calcul, pas une probabilité mathématique exactement nulle.

## 3. Variables et cible : associations de rang

![Corrélations de Spearman entre les variables et le logarithme de la cible Y20 sur le développement](figures/03_features.png)

La corrélation de Spearman compare les rangs. Une association positive signifie que des valeurs plus élevées de la variable sont généralement accompagnées de valeurs plus élevées de la cible ; une association négative indique l'ordre inverse. Le logarithme de la cible est croissant : son emploi ne change pas les rangs de Y20.

Ce graphique est un diagnostic univarié. Une association avec la cible ne démontre ni un apport après contrôle des autres variables, ni une relation causale. Les fenêtres passées sont imbriquées et les labels futurs du développement se chevauchent ; il ne faut pas traiter les 1 200 lignes comme autant d'observations indépendantes pour calculer des significativités naïves. Les ablations chronologiques répondent à une autre question : la variable améliore-t-elle réellement une procédure de prévision donnée ?

**Précision de provenance :** le champ `development.feature_scan` de `audit_scientifique.json` contient des corrélations de **Pearson**. Ses valeurs ne sont pas les valeurs de Spearman de cette figure et ne doivent pas être recopiées sous cette étiquette.

## 4. Classement selon la QLIKE principale

![QLIKE moyenne des modèles et références sur les 61 origines principales](figures/04_classement.png)

Une QLIKE plus basse est préférable selon la métrique principale. Toutes les références de ce panneau portent sur les mêmes 61 origines. Le Ridge direct avec VIX obtient **0,201961**, le VIX recalibré **0,203359**, GARCH **0,213294**, le Ridge hybride avec VIX **0,216199** et EWMA **0,298214**.

Deux questions sont distinctes : ajouter le VIX à un Ridge historique améliore ce Ridge ; cela n'établit pas que le Ridge enrichi soit préférable au VIX seul. Le Ridge historique hybride passe de **0,231940** à **0,216199** avec VIX, mais reste derrière le VIX recalibré. La proximité des deux premières moyennes ne suffit pas à déclarer leur différence établie. Ce classement est celui d'une procédure et d'un pseudo-test rétrospectif, pas un palmarès universel des algorithmes.

## 5. Compromis entre deux mesures d'erreur

![Position des méthodes selon la QLIKE et l'erreur absolue en points de volatilité annualisée](figures/05_compromis.png)

Les deux axes sont à minimiser. Un point plus bas et plus à gauche est préférable sur les deux mesures affichées. Lorsque deux points améliorent chacun un axe différent, leur ordre dépend du critère retenu.

La forêt obtient une erreur absolue annualisée de **4,407 points**, contre **4,813** pour le Ridge direct avec VIX, alors que la QLIKE favorise ce dernier. Le VIX recalibré atteint **4,667 points**. Cette divergence ne constitue pas une anomalie : QLIKE compare des ratios sur l'échelle de variance, tandis que l'autre perte prend la racine avant de mesurer une distance absolue. La seconde n'est pas la racine de la MAE de variance. Aucun axe ne représente un rendement financier ; choisir après coup celui qui favorise le modèle souhaité modifierait la question de départ.

## 6. Différences appariées et sensibilité des intervalles

![Trois contrastes appariés de QLIKE et intervalles descriptifs pour des blocs de deux, trois et six origines](figures/06_ecarts_apparies.png)

Chaque différence est définie comme **perte de la référence moins perte du challenger** : une valeur positive favorise le challenger. L'audit conserve les trois contrastes :

| Contraste | Différence moyenne | Origines favorables au challenger | Intervalle descriptif, blocs de 3 |
|---|---:|---:|---:|
| GARCH contre EWMA | +0,084919 | 29 sur 61 | [+0,012137 ; +0,168027] |
| Ajout du VIX au Ridge hybride H1 | +0,015741 | 37 sur 61 | [+0,003187 ; +0,028368] |
| Ridge direct avec VIX contre VIX recalibré | +0,001398 | 30 sur 61 | [−0,018616 ; +0,021523] |

Le premier contraste montre qu'un gain moyen peut coexister avec une majorité de dates défavorables : la taille des écarts compte autant que leur nombre. Pour l'ajout du VIX, les intervalles des trois longueurs de blocs restent positifs. Pour Ridge direct contre VIX recalibré, ils traversent tous zéro : l'écart de moyenne ne permet pas de trancher ici.

Les blocs de deux, trois et six origines examinent la sensibilité à une représentation de la dépendance temporelle. Ils ne créent pas trois confirmations indépendantes. Les intervalles rééchantillonnent des différences déjà calculées et ne reproduisent pas tout le choix des modèles, des réglages et du protocole. Les contrastes ajoutés dans l'audit restent descriptifs ; seul l'ajout VIX constituait le contraste principal annoncé du lot initial. La réutilisation historique des périodes limite aussi l'interprétation de cet intervalle principal.

## 7. Extension de développement : amplitudes puis signes après le VIX

![Gains annuels V0 moins VA et VA moins VAS dans l'extension de développement 2019–2021](figures/07_memoires.png)

V0 conserve le VIX et ajuste son niveau sur le passé. VA ajoute deux mémoires d'amplitude à une correction Ridge ; VAS ajoute ensuite les deux mémoires signées. Les comparaisons emploient la même ancre et les mêmes origines. Une barre positive représente une réduction de QLIKE.

| Année | V0 − VA : amplitudes | VA − VAS : signes après amplitudes |
|---|---:|---:|
| 2019 | +0,015355 | +0,059196 |
| 2020 | +0,098079 | +0,126398 |
| 2021 | +0,048693 | −0,055877 |

L'ajout des amplitudes a le même signe sur ces trois années ; l'ajout des signes dégrade la prévision en 2021. En additionnant les deux effets, VAS est légèrement moins bon que V0 cette année-là (**V0 − VAS = −0,007184**). Les moyennes globales favorables ne doivent pas effacer ce cas.

Ce lot comprend seulement 37 origines et ses années ont des effectifs différents : la moyenne globale pondère les origines, pas les trois années également. Le résultat ne doit pas être comparé directement au niveau de QLIKE de 2022–2026. Il motive une hypothèse future et ne sélectionne aucun nouveau finaliste du lot principal. La transposition de H4 est un autre témoin ; ses chiffres initiaux et sa correction d'audit ne sont pas mélangés avec ces ablations V0/VA/VAS.

## 8. Réglages évalués sur validation chronologique

![QLIKE de validation des réglages regroupés par famille de modèles](figures/08_selection.png)

Le graphique regroupe les candidats par famille pour ne pas assimiler leurs paramètres : alpha Ridge règle une pénalité, la forêt fait varier le nombre minimal d'observations par feuille, et le boosting le maximum de feuilles par arbre. Les résultats archivés sur 37 origines de validation 2019–2021 retiennent :

| Famille | Paramètre retenu | QLIKE de validation |
|---|---:|---:|
| Ridge | alpha = 100 | 0,959486 |
| Forêt | minimum de 50 observations par feuille | 1,304725 |
| Boosting | maximum de 3 feuilles par arbre | 1,278559 |

La sélection retient le minimum **dans chaque grille finie**, pas un optimum parmi tous les réglages possibles. Les candidats sont évalués sur H1 historique hybride, puis le réglage de chaque famille est partagé entre ses variantes pour isoler les changements de variables ou d'architecture. Chaque variante n'a donc pas été optimisée individuellement. Alpha = 100 correspond à la pénalisation d'une somme de carrés dans le lot principal ; l'extension H13 emploie une autre convention explicitement documentée.

Ces scores de validation et ceux du pseudo-test ne décrivent pas les mêmes épisodes. Leur différence de niveau ne mesure pas à elle seule une amélioration du modèle. La grille et les règles sont conservées ; les nouvelles figures n'autorisent aucun réglage après lecture du pseudo-test.

## Sources et portée de la galerie

Les repères numériques proviennent des archives locales `results/evaluation.json`, `results/selection.json`, `results/eda.json`, `results/development_extension/summary.json` et `results/audit_scientifique.json`. Les fichiers contiennent les effectifs, conventions et empreintes utiles au rapprochement. Les figures présentent ces analyses ; elles ne constituent pas une nouvelle expérience indépendante. La distinction Pearson/Spearman du panneau 3 doit être conservée dans toute réutilisation.

La [revue de littérature](../research/LITERATURE_REVIEW.md) explique le rôle des sources scientifiques et leurs limites de transfert. La [note sur l'alpha](../research/ALPHA_RESEARCH.md) distingue la prévision du risque d'une éventuelle recherche de rendement. Aucun résultat de cette galerie ne démontre un alpha ni ne constitue une recommandation d'investissement.
