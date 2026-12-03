# Reprendre le projet SPX — une expérience à la fois

Le devoir prédit Y20, la moyenne des carrés des vingt rendements SPX suivants. Les 61 dates espacées restent principales et les 1 212 dates quotidiennes servent à vérifier la sensibilité. Le VIX améliore le Ridge hybride sur les deux grilles, de +0,015741 et +0,014286 en QLIKE. Les deux variables de signe ont un apport conjoint fragile après VIX. Le Ridge direct ne domine pas le VIX recalibré. A20 est un ajout testé en algèbre, sans score de marché. Le lot économique SPY–cash a été implémenté et testé en environnement propre, avec des entrées techniques seules. Il ne possède aucune estimation économique sur des données de marché.

## Ordre et conditions de décision

1. **Priorité immédiate, appariement du lot économique.** Intérêt scientifique et économique élevé, coût de calcul faible. Vérifier `AGENTS.md`, `COURS_PROJET.md` §§18–20, les trois preuves historiques et `configs/portfolio.json`. Vérifier l’empreinte du fichier privé de prévisions. Auditer en lecture seule un flux institutionnel SPY/USD qui autorise la comparaison et couvre chaque ouverture de la période requise, sorties incluses, à partir du 4 janvier 2021 jusqu’au 16 novembre 2026. Documenter publication, splits, distributions, réinvestissement et coût d’exécution. Raccorder le cash USD de manière homogène, avec méthode et disponibilité. Ne pas remplacer un prix négociable par l’indice SPX ou par une valeur liquidative. Le SPY local se termine au 25 septembre 2026 et ne couvre que 59 des 61 fenêtres complètes. Ne pas tronquer pour obtenir un résultat. Le droit d’utiliser les prévisions, les prix, le cash et de conserver les agrégats doit être établi par un reçu.
2. **Si ce raccordement et l’autorisation existent**, lancer une seule fois `python run.py --portefeuille data/licencie/portfolio.json`. Le notebook appelle le même service. Aucun réentraînement, changement de règle, calibration sur le test ou grille de sauvetage. Contrôler identité de la configuration, des données et des dates entre CLI et notebook, puis les rendements et métriques. La comparaison principale est l’équivalent certain net annualisé du Ridge direct avec VIX moins celui du VIX recalibré, sous la même règle et les mêmes frais. Montrer VIX recalibré, EWMA, GARCH, RV20, les Ridge appariés, achat-conservation et allocation fixe. Commenter rotation, frais, drawdown et écart à la cible de risque. Conserver l’intervalle par blocs, les sensibilités fixées, les années et régimes défavorables. Un gain instable ne justifie aucune adoption. Même favorable, le lot est exploratoire sur des dates déjà vues. Garder les sorties datées et les reçus hors de Git.
3. **Si la preuve manque**, indiquer le fournisseur et les champs exacts manquants et arrêter le lot. Garder le notebook d’archives et le constat d’indisponibilité. Ne pas simuler un rendement ni lancer une autre expérience par défaut.

## Pistes séparées et coûts

| Piste | Valeur | Condition et coût |
|---|---|---|
| A20 après H1+VIX | Isole la concentration des amplitudes. Apport prédictif inconnu. | Reçu couvrant une nouvelle comparaison et trois captures identiques. Dix Ridge, QLIKE principale sur 61 origines, VIX recalibré comme contrôle, stabilité et grille dense descriptives. Voir §16.2. |
| Variation du VIX retardé | Distingue niveau implicite et révision récente du risque évalué par les options. | Requiert un protocole et un échantillon de confirmation séparés. Une différence VIX–variance historique ne donne pas une prime de variance. |
| Courbe implicite ou mémoire plus longue | Peut ajouter une information d’horizon ou de persistance. | Nouvelles sources ou validation hors période examinée. Coût de données et de diagnostic supérieur. Aucun second balayage sur les 61 dates pour remplacer un résultat négatif. |
| Multi-actifs, covariance et budget de risque | Question distincte, utile si plusieurs expositions négociables existent. | Exiger univers, dates, liquidité et covariances attestées. Commencer par un témoin simple sous contraintes avec frais. Coût supérieur. |

## Sources à reprendre pour une décision

- Harvey et al., pp. 16–17. Règle en inverse de volatilité et effet du calcul de l’exposition. [Article](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)
- Moreira et Muir, équations 1–2 et tableau IV. Inverse de la variance ou de la volatilité, effet de cap et de coût. [Article](https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf)
- Cederburg et al., tableaux 1 et 5. Contrôles d’utilité en temps réel et fragilité de l’inférence à partir d’alpha ex post. [Article](https://www.lehigh.edu/~xuy219/research/COWY.pdf)
- Bekaert, Xu et Ye, article de novembre 2026. Référence HAR logarithmique et volatilité implicite sur données intrajournalières. [Article](https://doi.org/10.1016/j.ijforecast.2026.09.002) et [code des auteurs](https://github.com/tiangeye/VolatilityForecast-IJFreplication)
- Patton et Zhang. Justification d’une variable simple adaptée à une question, sans assimiler A20 à leurs statistiques à cinq minutes. [Article](https://public.econ.duke.edu/~ap172/Patton_Zhang_BespokeRV_2026_JoE.pdf)
- Cross Validated pour repérer les pièges de recouvrement, à confronter à la date de maturité écrite dans le code. [Discussion](https://stats.stackexchange.com/questions/443159/what-is-combinatorial-purged-cross-validation-for-time-series-data)

Terminer par une seule décision, les preuves, l’incertitude, les commandes, les sources et les figures. Actualiser le cours et le notebook existants. Vérifier le commit GitHub, le tag historique et la visibilité. Le fork de remise et l’envoi au professeur relèvent du groupe.
