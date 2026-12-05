# Prévoir le risque du S&P 500 à vingt séances

Projet collectif de Master 2 pour *Introduction to Machine Learning*, décembre 2026.

**Périmètre de la remise.** Le notebook suit la prévision du risque SPX et son utilisation pour dimensionner une exposition. Les figures et résultats archivés sont consultables sur GitHub. Les deux backtests de marché ont été reproduits séparément sur leurs entrées locales. [État des calculs](results/etudes_finales.json)

**La question du groupe.** Les prix passés indiquent déjà si les marchés sont agités. Le VIX apporte-t-il une meilleure prévision de l’ampleur des mouvements à venir ? Si oui, cette prévision aide-t-elle à fixer une exposition qui respecte un budget de risque ?

- [Ouvrir le notebook](projet.ipynb) pour suivre les données, une ligne datée, les modèles et les graphiques intégrés.
- [Lire le lanceur Python](run.py) et [le pipeline d’estimation](src/volatility_ml/pipeline.py). Le notebook appelle les mêmes fonctions, étape par étape.
- [Voir les dix diapositives](presentation/SP500_volatilite_ML.pdf) et préparer [l’oral à quatre](presentation/ORAL_ET_QUESTIONS.md).
- [Comprendre ce qu’on a testé et ce que signifie le poids d’exposition](COURS_PROJET.md#0-quavons-nous-testé-), puis [refaire une prévision à la main](COURS_PROJET.md#18-suivre-une-prévision-du-fichier-à-la-perte).

## Résultat à défendre

**Prévision.** Sur 61 origines de 2022 à 2026, ajouter le VIX au même Ridge hybride ramène la QLIKE moyenne de **0,231940 à 0,216199**. Le gain reste positif sur la grille quotidienne (+0,014286). Le Ridge direct et le VIX recalibré échangent leur rang selon la grille. La mémoire signée perd son gain quand on retire 2025. [Pertes appariées, années et sensibilité](COURS_PROJET.md#10-résultats-du-lot-principal-sur-les-mêmes-61-origines)

**Budget de risque.** On fixe un poids par modèle, on attend deux séances et on mesure sur vingt séances l’écart à une cible de **10 %**. Le Ridge direct réduit cet écart de **0,013 point** face au VIX recalibré. L’intervalle descriptif de **[−0,140 ; +0,165]** et le retrait de 2025 laissent ce gain incertain. Face à EWMA, la réduction moyenne atteint **0,347 point** en secondaire. Le calcul porte sur les mouvements de SPX et le risque d’une exposition à poids constant. [Agrégats contrôlés](results/budget_risque_spx.json)

## Lire l’audit

Le [chapitre d’audit](COURS_PROJET.md#26-audit-scientifique-du-5-décembre-2026) indique les études exécutées, la couverture des données et ce qu’apporteraient les comparaisons supplémentaires. Pour l’oral, suivre le notebook et les dix diapositives du devoir. Les [archives de recherche](CONTINUATION.md) donnent l’état de chaque extension.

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

## Recalculer la prévision ou reproduire le dossier complet

Utiliser le [dossier d’entrées autorisées](data/README.md#reproduire-la-remise-en-une-fois) dans l’[environnement Conda/OpenBLAS](COURS_PROJET.md#13-actif-données-permissions-et-reproduction).

- **Notebook.** Renseigner `DOSSIER_REPRODUCTION` dans la première cellule, puis tout exécuter. Le seul couple `raw/` et `autorisation.json` suffit pour la prévision SPX. Les applications économiques utilisent les manifestes disponibles séparément.
- **Prévision en Python.** Lancer `python run.py --recalculer --donnees DOSSIER/raw --autorisation DOSSIER/autorisation.json`.
- **Deux backtests et prévision.** Avec le dossier complet, lancer `python run.py --tout DOSSIER`.

Dans un clone GitHub propre, la commande complète et le notebook final ont recalculé les prévisions historiques, le budget SPX et les deux portefeuilles avec les captures locales d’origine. Les prévisions retrouvent l’empreinte historique à l’octet près. Les sorties des deux parcours sont identiques hors chronométrages. Les six comparaisons supplémentaires disposent de contrôles techniques et attendent une capture utilisable pour ces nouveaux entraînements. [Preuve historique](results/reproduction_remise.json) · [Contrôles de la version de remise](results/verification_finale.json) · [Clôture des expériences](CONTINUATION.md)

Les deux [captures publiques de taux SOFR](data/README.md#captures-publiques-du-cash-usd) sont fournies avec leurs empreintes. L’accès aux autres entrées suit le contrat de données.

## Remettre le devoir

L’échéance est le **6 décembre 2026**. Le groupe remet ensemble le notebook, les scripts Python, le cours et le PDF de dix diapositives. Le notebook explique et affiche chaque étape. Le code Python permet de refaire le calcul hors notebook et de tester ses fonctions. Le groupe complète les noms et contributions avant de remettre le lien du [fork officiel](https://github.com/RynSi/sp500-volatility-ml). La version consolidée se trouve sur `main`. Le tag `remise/finale-2026-12-05` pointe sur le jalon historique `c5735b5`. [Consignes de remise](CONTRIBUTING.md)
