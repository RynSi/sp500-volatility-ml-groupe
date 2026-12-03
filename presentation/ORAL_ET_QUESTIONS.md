# Préparer l’oral à quatre

Dix diapositives et **9 min 20 s** de parole, suivies de **3 à 5 minutes** de questions. Les quatre membres prennent la parole selon leurs contributions réelles.

| Membre | Diapositives | Durée | Question |
|---|---:|---:|---|
| 1 | 1 à 3 | 2 min 05 | Quel risque cherche-t-on à prévoir et que montrent les données ? |
| 2 | 4 à 5 | 2 min 10 | Comment construit-on une observation et que prédit le modèle ? |
| 3 | 6 à 7 | 2 min 15 | Comment évalue-t-on une prévision à vingt séances et lit-on le classement ? |
| 4 | 8 à 10 | 2 min 50 | Quels gains résistent aux contrôles et lesquels restent incertains ? |

## Fil d’oral

**1. Question (30 s).** Partir d’un gérant qui doit ajuster son exposition au risque. Lorsqu’il s’attend à des fluctuations plus fortes, une estimation de leur amplitude peut éclairer le choix de la taille de position. Nous étudions cette prévision pour l’indice S&P 500 à vingt séances, soit environ un mois de marché. Question centrale à poser à la salle : à méthode identique, la volatilité implicite issue des options améliore-t-elle une prévision déjà informée par les prix ?

**2. Données (45 s).** Le VIX utilise des options sur SPX. Nous utilisons donc les clôtures de cet indice pour construire la cible. VIXCLS chez FRED et le VIX de Cboe sont deux distributions du même indice. Leur rapprochement vérifie les valeurs de clôture. SPY est un ETF coté qui suit l’indice et dont le prix et les distributions demandent une convention propre. Les 2 512 dates correspondent à des séances de marché alignées. Nous utilisons une clôture VIX retardée d’une séance par convention, car nous disposons de dates de séance et la réception exacte n’est pas horodatée dans les fichiers.

**3. Exploration (50 s).** Sur le graphique, la paire de barres au retard cinq compare l’autocorrélation des rendements avec celle des rendements au carré. Mettre un rendement au carré conserve son amplitude et efface sa direction. Les grandes amplitudes ont tendance à se regrouper. Le diagnostic ARCH-LM de 516,3 utilise dix retards et mesure si les carrés centrés passés aident à expliquer le carré courant. L’excès de kurtosis est de 21,5 sur la même période de développement. Ces diagnostics motivent des variables de risque passé et signalent des extrêmes. Le test prédictif à venir est une question distincte.

**4. Ligne datée (1 min 05).** Le 3 janvier 2022, calculer chaque rendement comme le logarithme du rapport de deux clôtures successives. Les entrées de 5, 20 et 60 séances moyennent les carrés jusqu’à cette date, puis prennent le logarithme. La part baissière rapporte les carrés des baisses à l’énergie totale des vingt dernières séances. La mémoire signée pondère soixante rendements avec une demi-vie de cinq séances, puis divise par la volatilité EWMA. Elle garde le sens des mouvements. Le VIX retenu a pour date le 31 décembre. Pour le mettre à l’échelle de Y20, diviser les points par 100, mettre au carré puis diviser par 252. La valeur de Y20 du 3 janvier devient observable le 1er février, après vingt rendements débutant le 4 janvier.

**5. Apprentissage (1 min 05).** Montrer à gauche la cible du Ridge direct, le log de Y20, puis à droite la cible du Ridge hybride, le log du ratio entre Y20 et EWMA. Les deux reviennent au niveau avec l’exponentielle et un facteur calculé sur l’apprentissage. L’hybride multiplie ensuite par EWMA. Dans la comparaison de familles, OLS combine les variables par une droite, Ridge freine les grands coefficients avec une pénalité et les arbres découpent les entrées selon des seuils. La forêt moyenne les prédictions de plusieurs arbres. Le boosting améliore sa prédiction par ajouts successifs. Le notebook donne les réglages réellement utilisés.

**6. Validation (1 min 05).** Les 37 origines de 2019 à 2021 choisissent les réglages. Puis chaque première séance annuelle de 2022 à 2026 fixe la coupure de réentraînement et la période de prévision. Pour la coupure du 3 janvier 2022, montrer la dernière cible admise qui se termine le 31 décembre 2021. Une ligne dont l’origine tombe en décembre et dont la cible se termine en janvier reste exclue de cet apprentissage. Les moyennes et écarts-types de standardisation s’estiment également sur le train. La grille d’évaluation garde une date toutes les vingt séances pour que deux cibles consécutives ne partagent aucun rendement. La grille quotidienne sert de sensibilité, avec recouvrement explicite.

**7. Classement (1 min 10).** Toutes les méthodes voient les mêmes 61 origines en évaluation. Les barres mesurent la QLIKE moyenne, une perte sans unité qui réagit au ratio entre cible et prévision. La colonne de droite mesure l’erreur absolue moyenne en points de volatilité après racine et annualisation. Le Ridge direct atteint 0,2020 en QLIKE, le VIX recalibré 0,2034 et GARCH 0,2133. La forêt atteint 4,41 points d’erreur absolue annualisée. Deux critères répondent à deux questions différentes. La proximité des deux premiers scores en QLIKE motive le calcul apparié de la diapositive suivante.

**8. Résultat principal (1 min).** Soustraire la perte du modèle enrichi à celle de la référence à chaque date. Ajouter le VIX au Ridge hybride ramène la QLIKE moyenne de 0,23194 à 0,21620. Le gain est positif sur 37 dates et négatif sur les 24 autres. Face au VIX seul recalibré, l’écart moyen du Ridge direct vaut environ 0,00140 et son intervalle traverse zéro. Nous rééchantillonnons des blocs d’origines adjacentes pour conserver une part de la dépendance temporelle. L’intervalle décrit l’incertitude du pseudo-test historique.

**9. Stabilité (1 min 05).** Les moyennes après retrait pondèrent les années restantes selon leur nombre de dates. Le gain de mémoire signée passe de +0,01302 à −0,00286 sans 2025. En 2025 seul, il est de +0,07168. À droite, l’EWMA dépasse le 75e percentile de son apprentissage annuel sur 15 dates. Le gain du VIX est positif dans les deux groupes. Celui de la mémoire signée change de signe. Ces résultats par régime restent descriptifs et n’établissent pas l’effet d’une règle qui choisirait le modèle selon le risque.

**10. Conclusion (45 s).** Nous avons testé à quoi sert la prévision pour un gérant. La règle fixe un poids à partir d’un budget de risque de 10 %, attend deux séances et mesure l’amplitude de l’exposition sur les vingt séances suivantes. Sur 61 blocs SPX, le Ridge direct gagne 0,013 point d’erreur par rapport au VIX recalibré. L’intervalle traverse zéro et l’avantage disparaît sans 2025. Le gérant dispose d’un contrôle du risque observé. La performance nette sur SPY exige la preuve d’usage des données d’exécution.

## Questions à préparer

**Pourquoi SPX et pourquoi ne pas reprendre le SPY de Tiingo ?** Le VIX provient d’options sur SPX. FRED diffuse la clôture de cet indice de prix. La capture Tiingo du laboratoire concerne SPY, un ETF négociable dont le prix et les distributions demandent une convention propre. La transposition sur l’ETF répondrait à une autre question. Les conditions d’accès institutionnel et les preuves de reproduction figurent dans le cours.

**Pourquoi garder GARCH et EWMA ?** EWMA fixe sa décroissance et adapte son état à chaque rendement. GARCH estime une constante, un poids du carré et une inertie. Sa variance de long terme ramène les horizons éloignés vers un niveau de fond. Il gagne en QLIKE moyenne et subit 32 dates défavorables sur 61 face à l’EWMA. Les grandes améliorations comptent davantage dans la moyenne que plusieurs petites pertes.

**Pourquoi prendre ces réglages ?** Quatre pénalités Ridge, deux minima de feuille de forêt et deux maxima de feuilles pour boosting ont été comparés sur validation annuelle avec les variables de prix. On conserve les réglages sélectionnés lorsqu’on ajoute le VIX. On peut ainsi attribuer l’écart à la disponibilité de cette entrée sous cette procédure. L’ajout de l’entrée permet de réestimer les coefficients des deux variantes, et l’écart n’identifie aucun effet causal.

**Que veut dire sous-estimer selon QLIKE ?** Pour une prévision égale à la moitié de la cible, le ratio cible/prévision est 2 et QLIKE vaut environ 0,307. Pour une prévision égale au double de la cible, le ratio vaut 0,5 et QLIKE vaut environ 0,193. C’est un exemple algébrique, avec deux écarts d’un facteur deux. Cette asymétrie compte lorsque le risque réalisé est nettement supérieur au risque prévu.

**Pourquoi garder le VIX recalibré comme référence ?** Le VIX combine, à son horizon, la variance anticipée par les prix d’options et une prime de variance. Sa mise à l’échelle et le facteur de recalibrage sont des conventions de prévision. Le recalibrage s’apprend avec les seules observations mûres. Ici, ajouter le VIX aux prix améliore le Ridge hybride. Le Ridge direct a cependant un écart trop incertain par rapport au VIX recalibré pour établir sa supériorité.

**Changer la grille change-t-il les conclusions ?** L’ajout de VIX gagne 0,01574 en QLIKE sur les 61 dates espacées et 0,01429 sur les 1 212 dates quotidiennes. L’avantage descriptif de 0,00140 du Ridge direct sur le VIX recalibré s’inverse sur la grille quotidienne (−0,00415). Elle inclut des dates intermédiaires et se termine deux semaines plus tard. Deux cibles consécutives partagent dix-neuf des vingt rendements. On conserve la grille de 61 dates pour l’évaluation principale.

**Le résultat est-il significatif et quand réajuste-t-on ?** L’intervalle descriptif à 95 % du gain VIX est [+0,00319 ; +0,02837] sur les blocs de trois origines. Les pertes sont appariées par date. L’intervalle ne mesure pas la « part de chance » et n’efface pas les choix faits après consultation de l’historique. Les réglages viennent de 2019–2021. Les coefficients sont réajustés aux coupures annuelles avec les seules cibles mûres. Une nouvelle règle doit être confirmée sur de nouvelles dates. [Clôture et contrôle statistique](../COURS_PROJET.md#21-clôture-de-la-remise)

**Pourquoi tester la pente et la courbure ?** Deux courbes peuvent avoir le même niveau à 30 jours et traduire des anticipations différentes sur les autres horizons. Un écart entre échéances renseigne sur la concentration du risque dans le temps. Une composante principale cherche une direction de variance des entrées. Son pouvoir prédictif se juge ensuite sur le test. Le centrage, la mise à l’échelle et les axes s’apprennent sur le train.

**Que mesure le nouveau ratio d’amplitude ?** À somme des carrés égale, un seul mouvement non nul donne environ 0,224 et vingt mouvements de même amplitude donnent 1. Le ratio résume la répartition des amplitudes sans privilégier hausses ou baisses. Vingt fois son carré donne un nombre effectif de séances d’amplitude égale, de 1 à 20. Les fenêtres historiques captent déjà une partie du phénomène. La comparaison proposée isole l’ajout de cette colonne au même Ridge. [Protocole](../COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances)

**Quel est le lien avec un portefeuille ?** Une prévision d’amplitude annualisée fixe le poids SPY via une cible de 10 %, avec un plafond de 100 %. Le cash USD complète l’allocation. L’exécution simulée est décalée de deux séances, et chaque changement de position paie un coût proportionnel. La preuve de code porte sur ces flux et le calendrier. Une meilleure QLIKE peut ne jamais changer un poids plafonné, produire plus de rotation ou réduire l’exposition avant un rebond. Le résultat financier reste indéterminé. [Protocole économique](../COURS_PROJET.md#20-utilité-économique--de-y20-à-une-exposition-spy-contre-cash)

## Sources pour vérifier les chiffres

- Diapositives 2, 3 et 7 à 9. [Résultats agrégés du lot historique](../results/historique.json)
- Diapositives 4 et 6. [Attestation de la première origine et des apprentissages annuels](../results/cles_historiques.json)
- Diapositives 2 et 4. [FRED SP500](https://fred.stlouisfed.org/series/SP500) et [méthode Cboe](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- Diapositives 5 et 7 à 9. [Patton, équation de QLIKE et limites liées aux proxys](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf)
- Diapositive 10. [Contrôle du budget de risque sur 61 blocs SPX](../results/budget_risque_spx.json)
- Dérivations, contexte historique et protocole. [Cours du projet](../COURS_PROJET.md). Le [support en PDF](SP500_volatilite_ML.pdf) se génère avec `python presentation/build.py` à partir des deux archives de résultats et de calendrier.
