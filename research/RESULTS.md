# Résultats de l'expérience universitaire · 1 décembre 2026

**L’ajout du VIX améliore la prévision du Ridge hybride sur ce pseudo-test rétrospectif. La combinaison des variables historiques et du VIX ne justifie pas, à elle seule, la complexité du modèle.** Le VIX recalibré seul est proche du premier score et devance le Ridge hybride. Le Ridge direct avec VIX obtient la plus petite QLIKE moyenne observée, avec un écart descriptif limité face à VIX recalibré.

## Ce qui a été réellement mesuré

Les captures SPX et VIX couvrent 2 512 séances du 1/12/2016 au 30/11/2026. La validation sélectionne alpha Ridge = 100, taille minimale de feuille RF = 50 et maximum de feuilles par arbre de boosting = 3, sur 37 origines 2019–2021. Ces valeurs sont appliquées aux variantes de leur famille sans second réglage. Attention, alpha = 100 est la convention scikit-learn sur la somme des résidus au carré, pas un poids moyen de 100 par ligne.

Le pseudo-test principal contient **61 origines** de janvier 2022 au 15/10/2026. Les horizons disposent d'observations jusqu'au 30/11/2026. Le diagnostic quotidien atteint le 30/10/2026, soit **1 212 origines chevauchantes**. Il y a cinq gels annuels de 2022 à 2026. Les effectifs d'apprentissage des régressions sont 1 200, 1 451, 1 701, 1 953 et 2 203. Les modèles utilisant des labels rejettent tout label finissant le jour de gel ou après. GARCH utilise des rendements observés avant ce gel, sans label futur.

## Résultats principaux

| Modèle | QLIKE ↓ | Erreur absolue annualisée, points (%) ↓ | R² MSE relatif à EWMA ↑ |
|---|---:|---:|---:|
| EWMA 0,94 | 0,298214 | 4,647843 | 0,000000 |
| EWMA recalibrée | 0,321291 | 7,040572 | −1,306373 |
| GARCH moyen 20 pas | 0,213294 | 4,584442 | −0,600337 |
| VIX brut retardé | 0,219226 | 5,035787 | 0,448546 |
| VIX seul recalibré sur le passé | 0,203359 | 4,667055 | 0,473164 |
| Ridge historique H0 hybride | 0,244705 | 5,204858 | 0,161870 |
| Ridge historique H1 hybride | 0,231940 | 5,227994 | 0,116818 |
| Ridge H1+VIX hybride | 0,216199 | 4,989586 | 0,218144 |
| Ridge H1+VIX direct | 0,201961 | 4,813429 | 0,400591 |
| OLS H1+VIX hybride | 0,209551 | 4,885507 | 0,215744 |
| Forêt H1+VIX hybride | 0,220248 | 4,407331 | 0,405121 |
| Boosting H1+VIX hybride | 0,234373 | 4,434933 | 0,336569 |

La QLIKE est prioritaire. Sur l'erreur absolue en points annualisés, la forêt devance le Ridge direct et EWMA. VIX recalibré obtient une meilleure MSE relative à EWMA que le Ridge direct. Un bon score à une métrique ne justifie donc pas un classement universel. Le Ridge hybride avec VIX présente un ratio moyen prévu/réalisé de 1,257299 sur la grille principale, un signe de surestimation en moyenne même après retransformation. La forêt (0,964422) et le boosting (0,932538) ont des ratios plus proches de 1, tout en étant moins bons en QLIKE sur cet échantillon.

### Contraste préannoncé et cas défavorables

Le gain apparié de QLIKE en ajoutant VIX au Ridge hybride H1 est **+0,015741445707322485**. L'intervalle descriptif par blocs circulaires de trois origines est **[+0,0031874 ; +0,0283684]**. La moyenne est favorable chaque année (2022 **+0,018498**, 2023 **+0,015724**, 2024 **+0,018775**, 2025 **+0,013379** et 2026 **+0,011612**). Parmi les 15 origines classées stress à partir d'EWMA et de seuils appris à l'avance par année, le gain moyen atteint +0,033037, contre +0,010101 sur les 46 autres. Ces découpages supplémentaires restent descriptifs.

Le 13/03/2025 (−0,139829) et le 23/07/2024 (−0,103660) montrent des cas où ajouter le VIX empire sensiblement la prévision. La grille quotidienne garde un gain moyen +0,014286, avec des cibles fortement dépendantes. Le résultat ne mesure aucune causalité. Le bootstrap dépend de la taille des blocs et du faible nombre d'origines. Ce jeu rétrospectif, dont une partie des périodes a déjà été étudiée dans le laboratoire, ne vaut pas confirmation prospective.

### Ablations et bilan économique

- Ajouter VIX au socle plus simple H0 améliore la QLIKE moyenne de +0,026043. Une partie de l'information implicite est complémentaire aux amplitudes historiques même sans le bloc de signes.
- Le downside seul ajouté à H0 a un effet moyen défavorable de −0,000259. À downside déjà inclus, la mémoire signée gagne +0,013024 sur la grille principale et +0,002064 sur la grille dense. Ce contraste secondaire dépend du protocole et de l'échantillonnage.
- L'hybride H1+VIX perd 0,014238 de QLIKE face au même Ridge en prévision directe. L'offset impose un niveau EWMA et ne procure pas ici un avantage automatique. EWMA recalibrée perd aussi face à EWMA brute. Un facteur choisi pour minimiser une perte passée n'est pas garanti sur un régime futur.
- Le Ridge hybride avec VIX améliore la QLIKE d'EWMA brute de +0,082015. Les preuves isolent aussi le cas où une référence simple masque une conclusion : VIX recalibré bat cette architecture. L'écart entre Ridge direct (0,201961) et VIX recalibré (0,203359) reste descriptif. Aucun contraste d'adoption entre ces deux variantes n'a été testé.

### Lecture des figures

Les historiques affichés dans les notebooks EDA s'arrêtent aux labels de développement. Sur 1 200 lignes, l'excès de kurtosis des rendements vaut 21,51 et l'autocorrélation à un pas des carrés 0,509. Cette dernière motive les variables d'amplitude, indépendamment de la direction. La corrélation 0,851 entre log RV20 et la variance VIX retardée rend l'ablation utile : une variable fortement corrélée peut encore apporter de l'information marginale. La matérialisation des figures EDA a suivi le calcul principal et n'a orienté aucun ajustement post-test. La figure des prévisions rappelle le décalage entre le niveau prévu à l'origine et la moyenne réalisée ensuite. Les barres annuelles décrivent les épisodes et la barre du VIX recalibré empêche de confondre gain d'information et gain d'algorithme.

### Preuves et reproductibilité

Les valeurs détaillées sont conservées dans `results/evaluation.json`, avec effectifs, résultats secondaires, coefficients, versions des entrées par SHA256 et limites. `results/selection.json` contient les 24 ajustements de sélection (huit réglages sur trois années). La comparaison a exécuté 45 fits ML (neuf variantes sur cinq années) et cinq ajustements GARCH, plus les facteurs de niveau calculés sur l'apprentissage. Les fichiers de prédictions et figures restent locaux. Pour une nouvelle reproduction dans un dossier de données identique, la documentation donne le CLI. Une source glissante ou révisée produit une autre capture et demande une nouvelle désignation. Les résultats anciens du laboratoire ne sont pas utilisés comme scores du cours.
