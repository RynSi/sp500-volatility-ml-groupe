# Prévoir l’amplitude des mouvements du S&P 500 à vingt séances

Projet collectif de Master 2 · Introduction to Machine Learning · décembre 2026.

Enseignants du cours · Mohamed El Fakir et Nicolas de Roux. Échéance · dimanche 6 décembre 2026. Le groupe renseigne les quatre noms et les contributions réelles avant remise.

**La question** est de savoir si les variables construites à partir des prix et du marché des options améliorent une prévision de risque face à des références simples. Le projet utilise le S&P 500 **SPX**, dont le VIX est construit à partir des options. La cible mesure la moyenne des carrés des vingt rendements quotidiens qui suivent la prévision.

## Consulter le projet

- [Notebook](projet.ipynb) pour suivre la couverture des données, les tests statistiques, la construction d’une ligne, les modèles et les résultats. Les graphiques sont intégrés aux sorties des cellules.
- [Cours](COURS_PROJET.md) pour les formules, les choix scientifiques et les articles lus.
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

En recalcul autorisé, le notebook peut aussi reconstruire les diagnostics de développement. La courbe datée des prévisions et les lignes individuelles demandent l’autorisation couvrant leur affichage et l’option `AFFICHER_VALEURS_LOCALES`. Pour partager le notebook, utiliser la version publiée ou effacer les sorties de la session locale.

## Résultat à défendre

Sur 61 origines 2022–2026, le VIX améliore le Ridge hybride de **0,231940 à 0,216199** en QLIKE. GARCH obtient **0,213294**, contre **0,298214** pour EWMA. Le Ridge direct atteint **0,201961**. Son écart avec le VIX recalibré (**0,203359**) reste incertain. Les données portent sur le risque, avec un pseudo-test rétrospectif. La courbe à plusieurs maturités reste un protocole, sans résultat de marché.

Sur la grille quotidienne historique, le gain du VIX demeure positif (+0,014286). Le VIX recalibré passe devant le Ridge direct en QLIKE (0,241436 contre 0,245585). Les 1 212 origines se recouvrent. Le cours §10.7 explique la sensibilité de grille et la provenance des agrégats.

Le gain de la mémoire signée dépend de 2025. Le [cours §10.5](COURS_PROJET.md#105-stabilité-annuelle-et-retrait-dune-année-à-tour-de-rôle) et la diapositive 9 montrent les résultats après le retrait de chaque année.

Le [cours §16.2](COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances) documente la nouvelle comparaison, qui ajoute une seule variable mesurant la répartition des mouvements. Le code est testé sur des cas algébriques. L’autorisation couvrant ce nouvel entraînement reste à obtenir. Le [cours §16.1](COURS_PROJET.md#161-une-comparaison-contrôlée-de-lobjectif-dapprentissage) décrit séparément l’estimateur d’apprentissage direct sous QLIKE.

## Travailler à quatre et préparer la remise

Le dépôt privé reçoit les contributions et les revues du groupe. Le tag `archive/cours-2026-12-01` conserve la version détaillée antérieure. Le cours demande une remise depuis le [fork officiel](https://github.com/RynSi/sp500-volatility-ml). La [procédure du groupe](CONTRIBUTING.md) précise comment collaborer et vérifier le périmètre des fichiers avant ce transfert.
