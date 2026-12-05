# Prévoir le risque du S&P 500 à vingt séances

Projet collectif de Master 2 pour *Introduction to Machine Learning*, décembre 2026.

**Version de remise du 4 décembre 2026.** Le devoir présente deux expériences de marché terminées. La première compare les prévisions de risque SPX. La seconde mesure le contrôle d'un budget de risque sur l'indice à partir de ces prévisions. Le notebook s'ouvre avec les résultats et les graphiques intégrés. Les extensions de portefeuille sont documentées pour une reproduction séparée avec leurs entrées autorisées.

**Clôture locale du 5 décembre.** Les backtests SPY–cash et SPY–BND–GLD ont été exécutés sur les 61 décisions prévues. Leurs preuves et résultats de marché sont conservés dans le dossier local. Le tag de remise identifie le dossier public déjà figé.

**La question du groupe.** Les prix passés indiquent déjà si les marchés sont agités. Le VIX apporte-t-il une meilleure prévision de l’ampleur des mouvements à venir ? Si oui, cette prévision aide-t-elle à fixer une exposition qui respecte un budget de risque ?

- [Ouvrir le notebook](projet.ipynb) pour suivre les données, une ligne datée, les modèles et les graphiques intégrés.
- [Voir les dix diapositives](presentation/SP500_volatilite_ML.pdf) et préparer [l’oral à quatre](presentation/ORAL_ET_QUESTIONS.md).
- [Comprendre ce qu’on a testé et ce que signifie le poids d’exposition](COURS_PROJET.md#0-quavons-nous-testé-), puis [refaire une prévision à la main](COURS_PROJET.md#18-suivre-une-prévision-du-fichier-à-la-perte).

## Résultat à défendre

**Prévision.** Sur 61 origines de 2022 à 2026, ajouter le VIX au même Ridge hybride ramène la QLIKE moyenne de **0,231940 à 0,216199**. Le gain reste positif sur la grille quotidienne (+0,014286). Le Ridge direct et le VIX recalibré échangent leur rang selon la grille. La mémoire signée perd son gain quand on retire 2025. [Pertes appariées, années et sensibilité](COURS_PROJET.md#10-résultats-du-lot-principal-sur-les-mêmes-61-origines)

**Budget de risque.** On fixe un poids par modèle, on attend deux séances et on mesure sur vingt séances l’écart à une cible de **10 %**. Le Ridge direct réduit cet écart de **0,013 point** face au VIX recalibré. L’intervalle descriptif de **[−0,140 ; +0,165]** et le retrait de 2025 laissent ce gain incertain. Face à EWMA, la réduction moyenne atteint **0,347 point** en secondaire. Le calcul porte sur les mouvements de SPX et le risque d’une exposition à poids constant. [Agrégats contrôlés](results/budget_risque_spx.json)

## Qu’avons-nous effectivement calculé ?

| Étude | État | Où regarder |
|---|---|---|
| Références, Ridge, OLS, forêt et boosting | Calculés sur la capture historique SPX/VIX. Grille principale et sensibilité quotidienne. | [Évaluation et preuves](results/historique.json) |
| H13 et H4 corrigé | Calculés sur les 37 origines de développement de 2019 à 2021. | [Extensions de développement](COURS_PROJET.md#11-extension-h13--le-passé-améliore-t-il-un-modèle-déjà-ancré-sur-vix-) |
| Budget de risque SPX | Exécuté sur 61 blocs communs avec les prévisions archivées. | [Méthode et contrôles](COURS_PROJET.md#22-contrôle-empirique-du-budget-de-risque-sur-spx) |
| Portefeuille négociable SPY–cash | Backtest local exécuté. Les 61 décisions, le flux SPY et le proxy SOFR sont appariés. | [Protocole](COURS_PROJET.md#20-utilité-économique--de-y20-à-une-exposition-spy-contre-cash) |
| Portefeuille SPY–BND–GLD | Backtest local exécuté. Les trois actifs ont les mêmes 61 blocs. Un même moteur est accessible en Python et dans le notebook. | [Raccordement et protocole](COURS_PROJET.md#24-raccorder-un-portefeuille-actions-obligations-et-or) |
| A20, courbe du VIX et apprentissage direct sous QLIKE | Protocoles ou noyaux techniques. Aucun nouveau résultat sur le marché. | [Amplitudes](COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances) · [Courbe](results/protocole.json) · [Objectif QLIKE](COURS_PROJET.md#161-une-comparaison-contrôlée-de-lobjectif-dapprentissage) |

## Exécuter le parcours d’archives

Sur GitHub, les sorties intégrées sont visibles directement. Pour exécuter les cellules, télécharger le dossier complet ou cloner le dépôt, puis ouvrir un terminal dans sa racine. Avec Python 3.11 sur macOS ou Linux :

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
python -m pytest -o pythonpath=src -q
```

Sous Windows, créer l’environnement avec `py -3.11 -m venv .venv` et l’activer avec `.\.venv\Scripts\Activate.ps1` dans PowerShell. Poursuivre avec les commandes qui commencent par `python`.

Dans VS Code, ouvrir le dossier avec l’extension Jupyter, sélectionner le noyau de `.venv` et exécuter toutes les cellules de `projet.ipynb`. La commande `python run.py` affiche `RESULTATS_HISTORIQUES_ARCHIVES` et le budget SPX vérifié. Le notebook appelle les mêmes fonctions de lecture et de calcul que le terminal. [Mode d’emploi de VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks)

## Reproduire un calcul local

- **Prévisions SPX.** Il faut les trois fichiers d’origine et leur reçu d’usage. Renseigner `AUTORISATION` et `DONNEES` dans le notebook. `AFFICHER_VALEURS_LOCALES` ouvre l’affichage détaillé quand les droits le permettent. L’environnement Conda/OpenBLAS est celui de la reproduction historique attestée. [Données et commandes](data/README.md) · [Environnement historique](COURS_PROJET.md#13-actif-données-permissions-et-reproduction)
- **Budget de risque.** Renseigner `ARCHIVE_PREVISIONS_BUDGET` avec la sortie locale attestée ou lancer `python run.py --budget-spx /chemin/local/predictions_local.csv`. Le code utilise les prévisions et les variances déjà calculées. [Reproduction du budget](COURS_PROJET.md#223-reproduction-et-contrôle-indépendant)
- **Portefeuille multi-actifs.** Renseigner `MANIFESTE_MULTI_ACTIFS` ou lancer `python run.py --multi-actifs data/licencie/multi_asset.json`. Le service lit les trois exports bruts autorisés et les prévisions attestées, puis calcule les poids et le résultat après frais. [Entrées et commande](data/README.md#4-portefeuille-actions-obligations-et-or)
- **Extensions.** `--amplitudes`, `--courbe` et `--portefeuille` ont leurs propres contrats d’entrée. [Conditions de reprise](CONTINUATION.md)

## Remettre le devoir

L’échéance est le **6 décembre 2026**. Le PDF de cours, p. 17, encourage la combinaison du notebook et des scripts. Le notebook déroule l'expérience et les scripts contiennent le moteur qu'il appelle. Le PDF de dix diapositives et l'oral de 9 min 20 s correspondent aux résultats du notebook. Le groupe complète ses quatre noms et contributions et remet le lien du [fork officiel](https://github.com/RynSi/sp500-volatility-ml). Le tag `remise/cours-2026-12-06` identifie cette version dans le dépôt du groupe. `archive/cours-2026-12-01` conserve le lot initial. [Consignes de remise](CONTRIBUTING.md)
