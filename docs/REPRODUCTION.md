# Consulter et reproduire l’expérience

## 1. Consulter avec les seuls fichiers du dépôt

Le [notebook 00](../notebooks/00_visite_du_projet.ipynb), les [figures](FIGURES.md) et le [PDF](../presentation/SP500_volatilite_ML.pdf) utilisent les résultats agrégés déjà présents. Pour exécuter le notebook 00 ou régénérer le support, Python 3.11 et les dépendances directes de `requirements.txt` suffisent dans l’environnement vérifié. Ouvrir le notebook dans un éditeur Jupyter ou utiliser ces commandes à la racine.

```bash
python -m pip install -r requirements.txt
python scripts/check_notebooks.py --shared
python scripts/build_group_artifacts.py
python scripts/build_presentation.py
```

Le contrôle Jupyter démarre temporairement un noyau sur la boucle locale, puis le ferme. L’option `--transport ipc` est disponible sur macOS/Linux. Le PDF utilise les images du dossier `docs/figures`. Les fichiers des notebooks sont conservés sans sorties stockées.

## 2. Reconstruire les résultats archivés sur Apple Silicon

La reproduction exacte requiert les trois captures locales dont les SHA256 figurent dans `docs/resultats_groupe.json` sous `provenance.frozen.raw`. Les indices sont soumis aux conditions de leurs producteurs. Chaque utilisateur vérifie lui-même les droits d’accès et de stockage avant d’utiliser une copie. Les captures et les prévisions individuelles restent locales.

Les builds numériques observés dans la reproduction sont inscrits dans [environment.yml](../environment.yml). Dans une copie vierge sur Apple Silicon, créer l’environnement avec Conda, puis installer les dépendances directes non encore présentes. La commande de création depuis le YAML représente le contrat numérique ciblé. Le contrôle intégral a utilisé le Conda historique et les versions consignées dans l’audit. Une installation neuve depuis le YAML et les autres systèmes n’ont pas été comparés bit à bit.

```bash
conda env create -f environment.yml
conda activate sp500-volatilite
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH=src
python -m pytest -q
python scripts/run_experiment.py select
python scripts/run_experiment.py test
python scripts/report_figures.py
python scripts/run_development_extension.py
python scripts/research_figures.py
python scripts/audit_scientifique.py
python scripts/check_notebooks.py
python scripts/verify_release.py
```

La commande de vérification est dédiée à l’archive fixe. Elle vérifie les empreintes, les cibles, le non-chevauchement des fenêtres principales, la maturité, les QLIKE et les preuves de développement. Une autre capture peut changer le nombre de dates, les scores et l’interprétation, voire rendre des fenêtres impossibles.

Pour régénérer l’export agrégé depuis cette archive, exécuter `python scripts/build_group_artifacts.py --from-local-archive`. Le script vérifie les empreintes des entrées avant d’écrire les huit figures. La commande sans option utilise directement l’export déjà partagé.

## 3. Constats de la reproduction

| Contrôle indépendant | Résultat |
|---|---|
| Python isolé, roues pip, NumPy 2.4.6 / SciPy 1.17.1, Accelerate | Sélection des mêmes réglages. Arrêt explicite sur la calibration GARCH 2023. |
| Conda historique Apple ARM64 et OpenBLAS 0.3.31, mêmes entrées et sources | Sélection et prévisions individuelles identiques octet pour octet. Les métriques, contrastes et intervalles archivés sont identiques. |
| JSON d’évaluation complet | Seul le champ `seconds` de chaque année dans `annual_fit_audit` varie. Les paramètres GARCH, coefficients standardisés et dates sont identiques. Voir le [reçu](verification_groupe.json). |

La vraisemblance GARCH est définie sur la région admissible. Quand le solveur se trouve près de la contrainte de persistance, une perturbation des différences finies peut sortir de cette région et faire apparaître un gradient infini. La reproduction indépendante a observé ce mécanisme en 2023. Les bibliothèques et leurs builds différaient. Le moteur historique et ses réglages de solveur ont été conservés. Une comparaison future entre plateformes demanderait un travail numérique distinct.

## 4. Télécharger une autre capture

`python scripts/download_data.py` acquiert les trois CSV chez leurs diffuseurs officiels, vérifie le schéma minimal et écrit une capture complète dans `data/raw` avec un reçu UTC. `--out` permet de préparer une capture dans un autre dossier. Le protocole expérimental continue de lire `data/raw` dans sa copie de travail. Une destination existante est protégée.

FRED diffuse une fenêtre glissante de dix ans pour le S&P 500. Une nouvelle capture ne peut garantir l’historique gelé de l’étude. Confirmer les dates communes et les droits des diffuseurs avant d’interpréter un rerun. [FRED SP500](https://fred.stlouisfed.org/series/SP500) · [Cboe VIX](https://www.cboe.com/tradable-products/vix/vix-historical-data/)
