# Archives de recherche et études complémentaires

La version de remise est identifiée par le tag `remise/finale-2026-12-05`. Les preuves historiques sont consultables depuis le notebook et le cours. L’audit du 5 décembre complète la lecture et tient l’expérimentation supplémentaire à part. [Matrice et décisions](COURS_PROJET.md#26-audit-scientifique-du-5-décembre-2026)

| Sujet | État vérifié |
|---|---|
| Prévisions et budget SPX | Prévisions sur 61 origines principales et 1 212 quotidiennes. Contrôle du budget de risque sur 61 blocs. |
| SPY–cash | **Backtest local terminé.** Les 36 ouvertures manquantes ont été raccordées et le calendrier entier a été valorisé au moyen des facteurs SPY et SOFR. |
| SPY–BND–GLD | **Backtest local terminé.** Les trois captures comportent chacune 1 476 clés. Les deux règles optimisées et le repère fixe sont évalués sur les mêmes 61 blocs. |
| XGBoost avec VIX à réglage fixe et Ridge à changement de pente | **Exploration locale antérieure.** Résultats écartés de la remise. L’ablation XGBoost avec et sans VIX est une comparaison distincte. |
| Fenêtres, ablation XGBoost, HAR journalier, Ridge–GARCH et Ridge QLIKE | Raccordés au lanceur et contrôlés sur exemples techniques. Exécution de marché en attente d’un droit applicable aux nouveaux ajustements sur les captures SPX/VIX. |
| A20 et courbe implicite | Noyaux techniques et protocoles conservés. Une évaluation exige le périmètre de données prévu pour chaque étude. |
| ARFIMA, nouveaux réseaux, courbe supplémentaire | Pistes examinées dans la littérature. Aucun lot lancé dans cet audit. |

## Ordre et conditions de décision

Le devoir répond d’abord à une seule question de prévision sur Y20. Le VIX recalibré reste le témoin économique exigeant. HAR fournit le premier contrôle supplémentaire utile pour discuter le niveau de la référence économétrique. Le cours définit chaque comparaison sur les mêmes dates, ses limites et sa commande. [Choix et exécution](COURS_PROJET.md#264-comparaisons-prêtes-à-lancer-sous-autorisation)

La capture FRED disponible ne permet aucune fenêtre d’apprentissage complète de dix ans aux coupures du devoir. À partir de 2023, comparer trois ans, cinq ans et croissante sur un même support devient possible sur le plan calendaire. Toute nouvelle source exige un rapprochement des dates, du type d’indice et des niveaux sur le chevauchement. [Admissibilité et sources](COURS_PROJET.md#262-ce-que-la-capture-permet-de-tester)

## Extension multi-actifs — prompt de continuation

La préparation historique a abouti à un lot **déjà exécuté** le 5 décembre. Les anciennes phrases « en attente » décrivaient le contrôle avant raccordement des 36 séances. Le portefeuille SPY–BND–GLD compare le VIX recalibré et le Ridge direct avec les mêmes corrélations, contraintes et frais. Il mesure d’abord les poids, puis les rendements nets. Les résultats économiques détaillés restent dans le dossier local du groupe. [Raccordement](COURS_PROJET.md#24-raccorder-un-portefeuille-actions-obligations-et-or) · [Clôture et méthode](COURS_PROJET.md#25-résultats-des-deux-backtests-de-marché)

Le protocole d’origine, les raisons de retenir les trois actifs et les anciennes pistes restent consultables à leur version figée. [Préparation archivée](https://github.com/RynSi/sp500-volatility-ml-groupe/blob/c5735b5ae5e191ae8cd0904bf3cd617139e94020/CONTINUATION.md)
