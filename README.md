# Prévoir l’amplitude des mouvements du S&P 500 à vingt séances

Projet collectif de Master 2 · Introduction to Machine Learning · décembre 2026.

Enseignants du cours · Mohamed El Fakir et Nicolas de Roux. Échéance · dimanche 6 décembre 2026. Le groupe renseigne les quatre noms et les contributions réelles avant remise.

**La question** est de savoir si les variables construites à partir des prix et du marché des options améliorent une prévision de risque face à des références simples. Le projet utilise le S&P 500 **SPX**, dont le VIX est construit à partir des options. La cible mesure la moyenne des carrés des vingt rendements quotidiens qui suivent la prévision.

## Lire et exécuter

- **[projet.ipynb](projet.ipynb)** suit les données, les variables, l’apprentissage et les résultats jusqu’à leur interprétation. Lancer toutes les cellules ouvre l’expérience réelle archivée. Le cahier vérifie l’empreinte des fichiers s’ils sont disponibles localement. Un recalcul intégral nécessite le reçu institutionnel et la capture correspondante. Il affiche son propre statut de rapprochement à l’archive.
- **[COURS_PROJET.md](COURS_PROJET.md)** réunit les maths, les choix, la littérature et la procédure de reproduction.
- **[Présentation](presentation/SP500_volatilite_ML.pdf)** et [oral à quatre](presentation/ORAL_ET_QUESTIONS.md).
- **[Code Python](src)** · [Tests](tests) · [Données et droits](data/README.md) · [Résultats et figures](results).

```bash
python -m pip install -r requirements.txt
python run.py
python -m pytest -o pythonpath=src -q
```

Le parcours par défaut lit les résultats de la **même capture SPX/VIX** que l’expérience originale. Dans le dossier de travail, les trois fichiers ont été retrouvés à l’identique. Un clone contient les preuves agrégées. Le [cours §13](COURS_PROJET.md#13-actif-données-permissions-et-reproduction) précise comment raccorder le même jeu de données et, avec les droits nécessaires, acquérir l’archive exacte depuis une institution. La reproduction Conda/OpenBLAS a été vérifiée historiquement. Aucune source alternative, aucun prix fabriqué et aucun ETF de substitution ne sont utilisés par le notebook.

Pour suivre le calcul dans le notebook, ouvrir le cahier depuis la racine du dépôt et sélectionner l’interpréteur Python qui possède les dépendances. Les cellules déroulent la construction de la cible, la sélection, la chronologie et les comparaisons. Les tableaux et graphiques construits à partir des agrégats portent la mention archive. Le parcours de recalcul s’active uniquement avec l’autorisation décrite dans [le contrat des données](data/README.md).

## Résultat à défendre

Sur 61 origines 2022–2026, le VIX améliore le Ridge hybride de **0,231940 à 0,216199** en QLIKE. GARCH obtient **0,213294**, contre **0,298214** pour EWMA. Le Ridge direct atteint **0,201961**. Son écart avec le VIX recalibré (**0,203359**) reste incertain. Les données portent sur le risque, avec un pseudo-test rétrospectif. La courbe à plusieurs maturités reste un protocole, sans résultat de marché.

Le gain de la mémoire signée dépend de 2025. Le [cours §10.5](COURS_PROJET.md#105-stabilité-annuelle-et-retrait-dune-année-à-tour-de-rôle) et la diapositive 9 montrent les résultats après le retrait de chaque année.

Le [cours §16.1](COURS_PROJET.md#161-une-comparaison-contrôlée-de-lobjectif-dapprentissage) détaille un estimateur exploratoire qui apprend directement sous QLIKE. Il est validé sur des cas algébriques uniquement. Son intérêt sur le marché reste une question distincte.

## Travailler à quatre et préparer la remise

Le dépôt privé reçoit les contributions et les revues du groupe. Le tag `archive/cours-2026-12-01` conserve la version détaillée antérieure. Le cours demande une remise depuis le [fork officiel](https://github.com/RynSi/sp500-volatility-ml). La [procédure du groupe](CONTRIBUTING.md) précise comment collaborer et vérifier le périmètre des fichiers avant ce transfert.
