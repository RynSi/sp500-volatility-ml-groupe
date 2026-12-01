# Revue scientifique et technique avant partage au groupe

La revue porte sur le lot principal 2022–2026 et l’extension 2019–2021. Elle conserve les résultats et le protocole originaux et ajoute des preuves séparées. Elle distingue une erreur d'évaluation d'une limite statistique ou d'une difficulté de reproduction.

| Point contrôlé | Preuve recherchée | Portée |
|---|---|---|
| Cible et date | 20 rendements de t+1 à t+20, comparaison directe aux clôtures, dernier rendement inclus à la bonne date | Aucun rendement de t dans Y20. Une observation dont le label ne finit pas avant le gel est exclue du train. |
| Horloges et sources | Calendrier NYSE, dates uniques, VIX précédent, égalité Cboe/FRED sur le support | Dates observées cohérentes. Les fichiers finaux ne prouvent pas l'heure historique de réception. |
| Traitements appris | Standardisation, pénalité, smearing et facteurs VIX/EWMA | Apprentissage sur dates mûres. Les hyperparamètres 2019–2021 sont gelés pour les cinq années du pseudo-test. |
| Appariement, horizons et métriques | Dates, pertes et agrégation confrontées à l'archive | 61 origines principales et 1 212 secondaires. La grille principale évite le recouvrement des rendements. |
| Témoin H4 du développement | Lecture du script exécuté et du reçu de sélection | Ancienne variante contaminée pour cette comparaison par un hyperparamètre choisi sur 2019–2021. Contrôle séparé à pénalité moyenne fixe issue de H3, trois ajustements Ridge. V0/VA/VAS, les autres experts et le lot principal sont hors de ce défaut. |
| Exécution par le groupe | Dépendances locales, échec de téléchargement, résultats partagés sans séries, reconstruction des slides | Séparer la consultation de l'archive et une nouvelle capture. Un historique FRED glissant implique une possible différence de couverture. |

## Règles des diagnostics ajoutés

Les tests de séries utilisent le développement uniquement. Pour Ljung–Box et ARCH-LM, 10 retards sont annoncés. Ljung–Box sur les rendements et leurs carrés vérifie deux hypothèses distinctes de corrélation. ARCH-LM recherche une dynamique de l’amplitude après retrait d’une moyenne constante. Leurs p-valeurs utilisent leur approximation classique et ne doivent pas être interprétées comme une inférence robuste à tout changement de régime ou à toute hétéroscédasticité. Il s’agit d’exploration, et les graphiques et tailles d’effet restent visibles.

Sur les 61 dates déjà inspectées, utiliser les différences de pertes appariées. Documenter pour les trois contrastes la moyenne, la médiane, le nombre de signes positifs et les intervalles descriptifs pour des blocs circulaires de 2, 3 et 6 origines. Les contrastes sont GARCH face à EWMA, Ridge avec VIX face au même Ridge historique, puis Ridge direct face au VIX recalibré. La troisième comparaison est un audit de la référence forte ajouté après les résultats. Ces diagnostics ne deviennent pas des tests prospectifs par l’ajout d’un intervalle.

Sur le développement, reprendre le H4 décrit dans le protocole historique avec un changement borné. Substituer au Ridge ajusté après choix de sa pénalité un Ridge de même forme dont l’objectif moyen porte une pénalité fixe de 1, égale à la convention de H3. Réapprendre seulement ce Ridge pour chaque année, sur les mêmes lignes mûres qu’avant et avec les mêmes variables. Reprendre exactement les prévisions EWMA et GARCH de l’extension. Mélanger en variance avec trois poids égaux. Le diagnostic reste exploratoire et ne modifie ni l’expérience VIX/H13 ni le test principal. Préserver les deux valeurs H4.

Références : [Ljung–Box (1978)](https://doi.org/10.1093/biomet/65.2.297), [Engle (1982)](https://doi.org/10.2307/1912773), [Patton (2011)](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf). Les lags sont fixes. Aucun classement n'est recalibré pour faire gagner un modèle.
