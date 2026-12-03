# Prévoir l’amplitude des mouvements du S&P 500 à vingt séances

Projet collectif de Master 2 · Introduction to Machine Learning · décembre 2026.

Enseignants du cours · Mohamed El Fakir et Nicolas de Roux. Échéance · dimanche 6 décembre 2026. Le groupe renseigne les quatre noms et les contributions réelles avant remise.

**La question** est de savoir si les variables construites à partir des prix et du marché des options améliorent une prévision de risque face à des références simples. Le projet utilise le S&P 500 **SPX**, dont le VIX est construit à partir des options. La cible mesure la moyenne des carrés des vingt rendements quotidiens qui suivent la prévision.

**Périmètre de la remise.** Le devoir compare les prévisions de variance SPX et mesure leur effet sur un budget de risque de 10 % à partir de 61 blocs observés. Le volet SPY–cash définit la suite qui permettrait de mesurer la performance nette. L’usage des prix Tiingo pour cette comparaison reste à confirmer. [Contrôle empirique du budget](COURS_PROJET.md#22-contrôle-empirique-du-budget-de-risque-sur-spx)

## Consulter le projet

- [Notebook](projet.ipynb) pour suivre la couverture des données, les tests statistiques, la construction d’une ligne, les modèles et les résultats. Les graphiques sont intégrés aux sorties des cellules.
- [Guide du calcul de A à Z](COURS_PROJET.md#18-suivre-une-prévision-du-fichier-à-la-perte) pour refaire une ligne, suivre les formules et retrouver chaque fonction Python.
- [Audit final et suite de la recherche](COURS_PROJET.md#19-audit-final-et-prochaine-décision-de-recherche) pour lire les limites et le rôle de chaque source.
- [Prochaine décision de recherche](CONTINUATION.md) pour reprendre le raccordement des prévisions à une allocation SPY–cash ou arrêter ce lot si les entrées manquent.
- [Dix diapositives](presentation/SP500_volatilite_ML.pdf) et [notes d’oral](presentation/ORAL_ET_QUESTIONS.md) pour préparer la présentation.

## Exécuter le parcours d’archives

Pour une première lecture, ouvrir le notebook sur GitHub. Les tableaux et les graphiques intégrés sont visibles sans exécuter de cellule. Leurs légendes indiquent s’ils viennent de l’archive ou d’un exemple algébrique. Pour exécuter les cellules, récupérer le dossier complet avec **Code → Download ZIP** ou en clonant le dépôt. Avec **Python 3.11** installé, ouvrir un terminal dans le dossier du projet. Sur macOS ou Linux.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Sous Windows, créer l’environnement avec `py -3.11 -m venv .venv` et l’activer dans PowerShell avec `.\.venv\Scripts\Activate.ps1`. Les deux dernières commandes sont les mêmes.

Dans **VS Code** avec l’extension Jupyter, ouvrir le dossier du projet puis `projet.ipynb`. Choisir le noyau Python de `.venv` en haut à droite et cliquer sur **Run All**. Le résultat attendu de `python run.py` est `RESULTATS_HISTORIQUES_ARCHIVES`. Si les fichiers de marché sont absents, le parcours d’archives fonctionne avec les preuves agrégées du dépôt. [Mode d’emploi de VS Code](https://code.visualstudio.com/docs/datascience/jupyter-notebooks)

## Vérifier le code et les preuves

```bash
python -m pytest -o pythonpath=src -q
python run.py --donnees data/raw
```

La deuxième commande compare les empreintes des trois fichiers et consulte les résultats archivés. Pour reproduire les entraînements, utiliser la capture d’origine et le reçu d’usage décrit dans le [contrat des données](data/README.md). Le [cours §13](COURS_PROJET.md#13-actif-données-permissions-et-reproduction) explique la reproduction historique sous Conda/OpenBLAS et les limites de la configuration pip/Accelerate.

Le PDF du cours (p. 17) autorise un notebook ou des scripts Python et encourage leur combinaison. Le notebook exécute et explique les étapes. `run.py` et `src/` portent les mêmes fonctions pour le notebook, le terminal et les tests.

En recalcul autorisé, renseigner `AUTORISATION` et `DONNEES` dans le notebook, redémarrer le noyau, puis exécuter toutes les cellules dans l’ordre. Le chargement, la construction du panel, les diagnostics, la sélection, les ajustements et les pertes sont exécutés dans des cellules distinctes. La courbe datée et les lignes individuelles demandent l’autorisation couvrant leur affichage et l’option `AFFICHER_VALEURS_LOCALES`. `ACQUERIR=True` est réservé aux URL institutionnelles du reçu et exige un dossier de destination explicite. Pour partager le notebook, utiliser les sorties du mode consultation ou effacer les sorties de la session locale. L’option `AUTORISATION_A20` concerne un lot distinct.

Le notebook et le lanceur comparent les origines, maturités et coupures attestées avant les ajustements. Ils contrôlent de nouveau les clés de prévision, Y20 et EWMA avant le calcul des pertes.

## Résultat à défendre

Sur 61 origines 2022–2026, le VIX améliore le Ridge hybride de **0,231940 à 0,216199** en QLIKE. GARCH obtient **0,213294**, contre **0,298214** pour EWMA. Le Ridge direct atteint **0,201961**. Son écart avec le VIX recalibré (**0,203359**) reste incertain. Les données portent sur le risque, avec un pseudo-test rétrospectif. La courbe à plusieurs maturités reste un protocole, sans résultat de marché.

Sur la grille quotidienne historique, le gain du VIX demeure positif (+0,014286). Le VIX recalibré passe devant le Ridge direct en QLIKE (0,241436 contre 0,245585). Les 1 212 origines se recouvrent. Le cours §10.7 explique la sensibilité de grille et la provenance des agrégats.

Le gain de la mémoire signée dépend de 2025. Le [cours §10.5](COURS_PROJET.md#105-stabilité-annuelle-et-retrait-dune-année-à-tour-de-rôle) et la diapositive 9 montrent les résultats après le retrait de chaque année.

Le [cours §16.2](COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances) documente la nouvelle comparaison, qui ajoute une seule variable mesurant la répartition des mouvements. Le code est testé sur des cas algébriques. L’autorisation couvrant ce nouvel entraînement reste à obtenir. Le [cours §16.1](COURS_PROJET.md#161-une-comparaison-contrôlée-de-lobjectif-dapprentissage) décrit séparément l’estimateur d’apprentissage direct sous QLIKE.

Le §20 du [cours](COURS_PROJET.md) convertit une prévision de variance en règle d’exposition à SPY, avec un solde en cash USD et des frais explicites. Le notebook présente le calendrier et utilise le même moteur que `python run.py --portefeuille data/licencie/portfolio.json`. Le 4 décembre, l’API Tiingo a confirmé les 36 dates SPY absentes de la copie locale et le cash USD a été apparié. Le reçu couvrant la comparaison dans le cadre du cours reste à établir. Le [contrat des entrées économiques](data/README.md) décrit ce contrôle.

Sur les 61 blocs SPX, le Ridge direct réduit l’erreur de budget à 10 % de **0,013 point** face au VIX recalibré, avec un intervalle descriptif de **[−0,140 ; +0,165]**. L’écart s’inverse sans 2025. En secondaire, la réduction moyenne face à EWMA atteint **0,347 point**. Ce diagnostic porte sur l’amplitude annualisée d’une exposition indicielle à poids constant. Le notebook affiche les résultats par modèle et par année. Le recalcul local utilise `python run.py --budget-spx /chemin/local/predictions_local.csv`. [Agrégats contrôlés](results/budget_risque_spx.json)

## Travailler à quatre et préparer la remise

Le tag `archive/cours-2026-12-01` conserve la version détaillée antérieure. Le cours demande une remise depuis le [fork officiel](https://github.com/RynSi/sp500-volatility-ml). La [procédure du groupe](CONTRIBUTING.md) précise comment collaborer et vérifier le périmètre des fichiers avant ce transfert.
