# Prévoir le risque du S&P 500 à vingt séances

Projet collectif de Master 2 pour *Introduction to Machine Learning*, décembre 2026.

**Version de remise vérifiée le 5 décembre 2026.** Le devoir suit quatre étapes, de la prévision du risque SPX à son usage sur l’indice, puis aux portefeuilles SPY–cash et SPY–BND–GLD. Les deux backtests locaux ont couvert les 61 décisions prévues. Les figures intégrées permettent la lecture directement sur GitHub. Les résultats détaillés des deux backtests accompagnent le dossier local du groupe.

**La question du groupe.** Les prix passés indiquent déjà si les marchés sont agités. Le VIX apporte-t-il une meilleure prévision de l’ampleur des mouvements à venir ? Si oui, cette prévision aide-t-elle à fixer une exposition qui respecte un budget de risque ?

- [Ouvrir le notebook](projet.ipynb) pour suivre les données, une ligne datée, les modèles et les graphiques intégrés.
- [Lire le lanceur Python](run.py) et [le pipeline d’estimation](src/volatility_ml/pipeline.py). Le notebook appelle les mêmes fonctions, étape par étape.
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
| Portefeuille négociable SPY–cash | Backtest local exécuté sur les 61 décisions avec un flux SPY et un proxy SOFR. | [Méthode](COURS_PROJET.md#20-utilité-économique--de-y20-à-une-exposition-spy-contre-cash) |
| Portefeuille SPY–BND–GLD | Deux allocations de variance minimale sous les mêmes contraintes et mêmes frais, plus un repère fixe. | [Calcul des poids et exécution](COURS_PROJET.md#24-raccorder-un-portefeuille-actions-obligations-et-or) |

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

## Reproduire tout le devoir

Utiliser le [dossier d’entrées autorisées](data/README.md#reproduire-la-remise-en-une-fois) dans l’[environnement Conda/OpenBLAS](COURS_PROJET.md#13-actif-données-permissions-et-reproduction).

- **Notebook.** Renseigner `DOSSIER_REPRODUCTION` dans la première cellule de code, puis tout exécuter. `AFFICHER_VALEURS_LOCALES` donne accès à la lecture détaillée d’une date si les droits le permettent.
- **Scripts Python.** Lancer `python run.py --tout /chemin/vers/le/dossier`. Le lanceur reproduit le même calcul et rend le résultat structuré.

Les étapes économiques utilisent les prévisions attestées après vérification de leur égalité octet pour octet avec le recalcul. Les dates, coûts, modèles, diagnostics et résultats communs ont été rapprochés. [Preuve de la remise](results/reproduction_remise.json)

## Remettre le devoir

L’échéance est le **6 décembre 2026**. Le groupe remet ensemble le notebook, les scripts Python, le cours et le PDF de dix diapositives. Le notebook explique et affiche chaque étape. Le code Python permet de refaire le calcul hors notebook et de tester ses fonctions. Le groupe complète les noms et contributions avant de remettre le lien du [fork officiel](https://github.com/RynSi/sp500-volatility-ml). Le tag `remise/validation-2026-12-05` identifie le dossier consolidé. Les tags `archive/cours-2026-12-01` et `remise/cours-2026-12-06` conservent les versions antérieures. [Consignes de remise](CONTRIBUTING.md)

Les travaux de développement et les pistes exploratoires restent dans les [annexes de recherche](CONTINUATION.md).
