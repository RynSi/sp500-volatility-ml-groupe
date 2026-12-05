# Archives de recherche et études complémentaires

Le tag `remise/finale-2026-12-05` identifie la remise historique. La version consolidée reprend les mêmes résultats de marché et ajoute des contrôles de causalité et de reproduction. [Registre de clôture](results/etudes_finales.json) · [Contrôles finaux](COURS_PROJET.md#27-contrôles-finaux-et-portée-de-la-remise)

| Sujet | État vérifié |
|---|---|
| Prévisions et budget SPX | Prévisions sur 61 origines principales et 1 212 quotidiennes. Contrôle du budget de risque sur 61 blocs. |
| SPY–cash | **Backtest local terminé.** Les 36 ouvertures manquantes ont été raccordées et le calendrier entier a été valorisé au moyen des facteurs SPY et SOFR. |
| SPY–BND–GLD | **Backtest local terminé.** Les trois captures comportent chacune 1 476 clés. Les deux règles optimisées et le repère fixe sont évalués sur les mêmes 61 blocs. |
| XGBoost avec VIX à réglage fixe et Ridge à changement de pente | **Dix fits de marché terminés**, cinq par variante, sur les mêmes 61 origines principales et 1 212 quotidiennes. Deux variantes exploratoires conservées hors remise. Preuves locales dans le dossier du projet sous `output/exploration-modeles-spx-20261205`. |
| Fenêtres croissante, 3, 5 ou 10 ans | **Purge corrigée, zéro fit de marché.** La validation comporte 12 origines mûres en 2023. L’évaluation conserve 35 dates principales et 711 quotidiennes. |
| Ridge direct avec et sans VIX, XGBoost avec et sans VIX, HAR 1/5/22, Ridge–GARCH, Ridge sous QLIKE | **Implémentés et contrôlés techniquement, zéro fit de marché dans la finalisation.** Une capture utilisable pour les nouveaux fits reste nécessaire. Le noyau GARCH historique a déjà tourné. Le raccordement préquentiel a été contrôlé avec une doublure de calibration. |
| A20 et courbe implicite | Noyaux techniques et protocoles conservés. Une évaluation exige le périmètre de données prévu pour chaque étude. |
| ARFIMA, nouveaux réseaux, courbe supplémentaire | Pistes examinées dans la littérature. Aucun lot lancé dans cet audit. |

## Ordre et conditions de décision

La demande active sur l’historique porte sur sa **valeur prédictive**. La comparaison minimale garde un Ridge direct et le VIX recalibré avec le même calendrier, la même cible et les mêmes entrées. Le cours décrit les protocoles, en distinguant les expériences de marché des préparations. [Méthode](COURS_PROJET.md#264-comparaisons-prêtes-à-lancer-sous-autorisation)

Les deux `SP500.csv` retrouvés ont le même SHA256 et couvrent du 1er décembre 2016 au 30 novembre 2026. Le fichier du VIX Cboe remonte au 2 janvier 1990. Une fenêtre de dix ans dès janvier 2022 demande une clôture d’amorçage au **6 octobre 2011**. Dès janvier 2023, elle demande le 4 octobre 2012. La capture actuelle permet cinq ans complets à partir de janvier 2023. La cible du 29 décembre 2023 finit le 30 janvier 2024 après la coupure du 2 janvier. La validation de l’étude complémentaire passe donc de 13 à 12 origines. [Admissibilité et sources](COURS_PROJET.md#262-ce-que-la-capture-permet-de-tester)

Le mode `--nouvelle-capture` vérifie les empreintes propres d’une autre capture. Les appels contrôlés aux accès de marché existants ont donné un refus pour les indices chez Massive et un autre instrument pour le symbole SPX chez Tiingo. Une capture couvrant sans ambiguïté les nouveaux entraînements n’a pas été obtenue. La remise garde le contraste VIX historique et le budget de risque SPX. [Entrées et commandes](data/README.md)

## Extension multi-actifs — prompt de continuation

La préparation historique a abouti à un lot **déjà exécuté** le 5 décembre. Les anciennes phrases « en attente » décrivaient le contrôle avant raccordement des 36 séances. Le portefeuille SPY–BND–GLD compare le VIX recalibré et le Ridge direct avec les mêmes corrélations, contraintes et frais. Il mesure d’abord les poids, puis les rendements nets. Les résultats économiques détaillés restent dans le dossier local du groupe. [Raccordement](COURS_PROJET.md#24-raccorder-un-portefeuille-actions-obligations-et-or) · [Clôture et méthode](COURS_PROJET.md#25-résultats-des-deux-backtests-de-marché)

Le protocole d’origine, les raisons de retenir les trois actifs et les anciennes pistes restent consultables à leur version figée. [Préparation archivée](https://github.com/RynSi/sp500-volatility-ml-groupe/blob/c5735b5ae5e191ae8cd0904bf3cd617139e94020/CONTINUATION.md)
