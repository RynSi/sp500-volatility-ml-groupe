# Prévoir le risque réalisé du S&P 500 à vingt séances

Projet collectif de Master 2 · Introduction to Machine Learning · décembre 2026
Encadrement universitaire de Nicolas de Roux et Mohamed El Fakir.

**Question.** Les mouvements passés du S&P 500 et l’information du marché des options améliorent-ils la prévision de l’amplitude des vingt prochaines séances face à des références simples ? Le projet compare plusieurs façons d’exploiter cette information sur des dates identiques. Il mesure le risque réalisé à venir, une brique possible du dimensionnement d’un portefeuille.

## Comprendre l’étude

1. **[Ouvrir le notebook de visite](notebooks/00_visite_du_projet.ipynb)** pour lire les résultats agrégés et regarder les figures sans télécharger de prix.
2. **[Lire le guide de l’expérience](docs/GUIDE_EXPERIENCE.md)** pour reconstruire une ligne du tableau à la main, comprendre les variables, Ridge, GARCH, les arbres et les choix du protocole.
3. **[Voir les huit graphiques commentés](docs/FIGURES.md)** et les [résultats avec contrôles](docs/RESULTATS_ET_CONTROLES.md).
4. **[Ouvrir les dix diapositives](presentation/SP500_volatilite_ML.pdf)** puis les [notes d’oral pour quatre personnes](presentation/ORAL_ET_QUESTIONS.md).

## Ce que les résultats montrent

Le pseudo-test rétrospectif contient 61 origines espacées, de 2022 à 2026. La perte QLIKE, plus petite quand la prévision est meilleure selon ce critère, passe de **0,231940 à 0,216199** en ajoutant le VIX au Ridge hybride. GARCH obtient **0,213294**, contre **0,298214** pour EWMA. Le Ridge H1 direct avec VIX a la meilleure moyenne observée (**0,201961**). Son avance de **0,001398** sur le VIX simplement recalibré (**0,203359**) reste incertaine. La forêt obtient la plus petite erreur absolue en points de volatilité annualisée.

Le bénéfice moyen des mémoires H13 s’appuie surtout sur 2020 et les signes se dégradent en 2021. L’audit de développement a corrigé une réserve chronologique sur le comparateur H4. Sur les mêmes 37 dates, la combinaison corrigée perd face à son Ridge à pénalité fixe. Les deux versions sont documentées pour que leur portée soit vérifiable.

## Données, méthode et code

Le tableau part de 2 512 séances du 1er décembre 2016 au 30 novembre 2026. Il relie la clôture de l’indice de prix à la clôture du VIX retardée d’une séance. La cible est la moyenne des carrés de vingt rendements logarithmiques strictement futurs. Le [dictionnaire](research/FEATURE_DICTIONARY.md) justifie les six entrées et les variantes. Le [protocole figé](research/METHODOLOGY.md), les [dérivations](research/DERIVATIONS.md) et la [bibliographie commentée](research/LITERATURE_REVIEW.md) précisent les conventions et la provenance.

| Emplacement | Rôle |
|---|---|
| [src/volatility_ml](src/volatility_ml) | Lecture, calendrier, fenêtres, modèles, sélection et pseudo-test |
| [src/course_research](src/course_research) | Transferts H4/H13 de développement et mémoire causale |
| [scripts](scripts) · [tests](tests) | Acquisition locale, exécution, audit scientifique, figures, présentation et contrôles |
| [notebooks](notebooks) | Visite autonome et quatre cahiers de labo pour reconstruire le projet de Python aux résultats |
| [docs](docs) · [research](research) | Guide, résultats agrégés, figures, protocoles et sources |
| [data](data/README.md) | Sources, conditions de partage, emplacement des captures locales |

## Reproduire et travailler à quatre

La [procédure de reproduction](docs/REPRODUCTION.md) distingue la consultation sans données, le relancement avec les captures locales exactes et l’acquisition d’une nouvelle fenêtre. Sur Apple Silicon, Conda/OpenBLAS a reproduit la sélection et les prévisions à l’identique. Un environnement pip utilisant Accelerate a échoué sur la calibration GARCH 2023, même avec les mêmes versions NumPy et SciPy. Les sorties agrégées et le support restent consultables dans les deux cas.

Le dépôt de groupe peut être relu à quatre suivant le fichier [contributions](CONTRIBUTING.md) et la [fiche des consignes](context/GROUP_CHECKLIST.md). Le [dépôt du cours](https://github.com/MohamedelfakirX/ai_in_finance_project) reste la référence pour le rendu. Le dossier de groupe a son propre historique et ses propres fichiers.
