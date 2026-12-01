# Point de reprise · projet universitaire · 1 décembre 2026

Le travail sur le laboratoire personnel et la piste GEV–Hubbell est en pause. Le projet universitaire est séparé et sa base officielle est le fork public RynSi/sp500-volatility-ml de MohamedelfakirX/ai_in_finance_project. La copie de groupe peut être partagée sur le dépôt GitHub privé distinct demandé par le responsable.

Ordre de lecture : README, méthodologie, dictionnaire des variables, résultats et fiches d'audit. Les résultats historiques du laboratoire n'alimentent pas les scores du projet. Les trois captures externes de cours restent dans data/raw. La décision sur le VIX est un résultat d'ablation du pseudo-test. Les extensions non exécutées sont enregistrées dans FEATURE_RESEARCH_REGISTRY.

Validation de l'expérience : premier contrôle synthétique rejeté sur les colonnes d'entrée d'une prévision, corrigé avant toute sélection et aucun score de test lu. Neuf tests synthétiques positifs à l’époque. Harnais notebooks séparé du calcul scientifique. Le choix de marché est motivé dans le registre. Aucun réglage à partir de la comparaison principale. Les contributions, identifiants et inscription relèvent du groupe.

## Provenance du dépôt

Le PDF du cours lié à l'amont a été lu sur 21 pages. Les deux prompts fournis en pièces jointes et leurs copies ddd.txt / ddddd.txt ont les mêmes empreintes par paire. La base du laboratoire personnel est le commit 82f0a3eb51545f09531cef76f33497e63a068c08, identique au HEAD de GitHub vérifié le 1 décembre. Quinze fichiers suivis étaient modifiés localement et le laboratoire contient des résultats et contextes postérieurs à ce commit. L'audit s'est donc fondé sur les rapports et artefacts canoniques locaux. Le dossier d'options voisin contient des travaux de structure de volatilité et de pricing, avec un autre objet. Les notebooks voisins et l'ancien fichier ^GSPC non sourcé ne constituent pas une base identifiée du dépôt de groupe. Si une autre base universitaire existe sous un nom différent, elle reste à localiser avant toute fusion.

## Révision après relecture

Le projet a été recentré sur la comparaison de mécanismes de risque. La présentation explique EWMA et GARCH comme deux dynamiques distinctes. Le VIX reste une entrée dont l'apport est mesuré avec un contraste apparié. L'extension de développement H13 reprend le noyau exact du snapshot personnel à demi-vies 5 et 60 sur 252 séances et reprend la combinaison fixe H4 avec les experts du cours. Elle n'a pas rouvert le test 2022–2026. La revue ciblée du registre historique et ses trois contre-revues restent locales. Les analyses de recherche d'alpha et les cas hors corpus sont documentés et aucun backtest de rendement n'est prêt à être déployé.


## Version de groupe du 1 décembre 2026

Le [guide autonome](../docs/GUIDE_EXPERIENCE.md), le [cahier de visite](../notebooks/00_visite_du_projet.ipynb), les [huit figures](../docs/FIGURES.md) et les [dix diapositives](../presentation/SP500_volatilite_ML.pdf) forment le dossier de lecture. L’audit a maintenu le test principal et distingué les deux versions H4 de développement. [Résultats et contrôles](../docs/RESULTATS_ET_CONTROLES.md)

Le rerun local Conda/OpenBLAS a retrouvé les prévisions principales et les réglages à l’identique. Le rerun pip avec Accelerate s’arrête sur GARCH 2023. Le [contrat de reproduction](../docs/REPRODUCTION.md) documente la différence. Les données fournisseur et prévisions par date sont conservées localement. Le dépôt public du cours reste séparé.
