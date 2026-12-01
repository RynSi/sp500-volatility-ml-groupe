# Revue critique ciblée — prévision du second moment S&P 500 à vingt séances

Date de consultation : 1 décembre 2026. Revue documentaire seulement ; aucun prix téléchargé, aucun modèle ajusté, aucun test financier, aucun ordre. Le dépôt canonique du laboratoire personnel est resté en lecture seule. La revue reprend les pistes pertinentes du `research/SOURCE_MAP.md` et ouvre directement les sources primaires ci-dessous. « Texte consulté » signifie lecture ciblée de passages, jamais lecture intégrale ou réplication.

## 1. Question et frontières de transfert

La question proposée est : **l'information de volatilité implicite du VIX améliore-t-elle, au-delà des seuls rendements passés, la prévision hors échantillon de la moyenne des vingt prochains carrés de rendements logarithmiques de l'indice S&P 500 ?** La comparaison entre EWMA, régression régularisée et arbres porte ensuite sur la capacité à exploiter une information donnée. L'ajout d'une variable et le changement de modèle sont deux expériences distinctes.

Notons C_t la clôture de l'indice de prix et r_t=log(C_t/C_{t-1}), en unités décimales. La cible observée a posteriori est Y_{t,20}=(1/20)∑_{j=1}^{20}r²_{t+j}. Elle mesure un **second moment quotidien moyen sur vingt séances**. Elle n'est ni la variance empirique centrée, ni la variance du rendement cumulé, ni une variance intégrée intrajournalière. Même sous moyenne conditionnelle nulle, la variance du rendement cumulé n'est la somme des variances quotidiennes que si les covariances pertinentes sont nulles. Si la moyenne n'est pas nulle, E[r²]=Var(r)+(E[r])². Ces identités déterminent ce que le mémoire peut affirmer.

Ce choix évite de faire dépendre le cœur du projet de données intrajournalières. En contrepartie, le signal est bruité. Les références utilisant une RV calculée à partir de nombreux rendements intrajournaliers motivent des méthodes ; leurs chiffres et classements ne décrivent pas automatiquement Y20. Un ETF SPY, un future S&P et l'indice de prix SPX ne sont pas interchangeables : dividendes, nuit, calendrier, ajustements et cotation diffèrent.

## 2. Socle : score, mémoire simple, marché implicite

### Patton (2011) : pourquoi QLIKE, et ce que sa robustesse ne dit pas

[Article publié, copie auteur](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf), *Journal of Econometrics* 160, 246–256 ; en ligne en mars 2010. Lecture : résumé, introduction, §1.1 et début §2, pp.246–248, dont les pertes et les hypothèses de proxy. L'illustration concerne IBM, 1993–2003. Le papier caractérise les pertes qui préservent les classements en espérance face à certains proxies conditionnellement non biaisés ; il ne rend pas un classement fini certain et ne certifie pas notre cible.

Application propre au projet : pour h>0, utiliser ℓ(y,h)=y/h+log(h), ou sa version normalisée y/h−log(y/h)−1 lorsque y>0. Les termes supprimés ne dépendent pas du modèle. La différence entre deux prévisions est y(1/h_A−1/h_B)+log(h_A/h_B), affine en y : l'hypothèse conditionnelle sur le proxy explique la robustesse, sans enlever l'incertitude d'échantillonnage. À moyenne m=E[Y|F_t]>0, dériver m/h+log(h) donne (h−m)/h² ; le minimum est h=m. QLIKE vise donc la moyenne conditionnelle de Y. Ce calcul est notre adaptation, pas une preuve d'absence de biais pour Y20. La forme non normalisée reste définie pour y=0 ; la politique de plancher sur h doit être fixée avant les résultats.

### J.P. Morgan/Reuters (1996) : EWMA comme référence causale

[RiskMetrics, quatrième édition décembre 1996, archive MSCI](https://www.msci.com/documents/10199/5915b101-4206-4ba0-aee2-3449d5c7e95a). Lecture : chapitre 5, §5.2.1–5.2.2, imprimées78–85/PDF90–97, équations5.3–5.5 et principe multi-jours. Le filtre h_{t+1}=λh_t+(1−λ)r²_t donne plus de poids au récent ; λ=0,94 est une convention historique quotidienne, pas un optimum universel du S&P500. Initialisation et échauffement doivent être documentés. Pour Y20, une prévision plate h_{t+1} nécessite l'hypothèse explicite de maintien du second moment futur moyen ; multiplier par vingt prédirait une somme et changerait l'unité. EWMA réagit aux chocs avec peu de paramètres mais ne sépare pas les signes et n'impose pas de retour vers une moyenne de long terme.

### Cboe : le VIX est un objet construit à partir d'options

[Méthodologie officielle](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf), version6.0, révisée le26 février2026. Lecture : introduction, §2–3.1, §3.2 et information de version, PDF3–7 et9. Le VIX utilise des cotations d'options SPX/SPXW sur plusieurs strikes et interpole une maturité constante de trente jours calendaires ; sa valeur est exprimée en points de volatilité annualisée. L'information incorpore donc le smile et la microstructure des cotations, pas seulement une volatilité Black–Scholes au strike à la monnaie. Les filtres et règles peuvent évoluer : cette version actuelle ne prouve pas les conventions disponibles à chaque ancienne date.

Transfert : (VIX_t/100)²/252 est une mise en unité quotidienne de séances sous convention de252 séances/an ; ce n'est pas une identité entre trente jours calendaires et vingt séances. Une comparaison sérieuse inclut VIX brut transformé et VIX recalibré sur apprentissage seulement, avec des labels mûrs. Sa lecture sous probabilité risque-neutre et la prime de risque de variance expliquent pourquoi la mise en unité seule ne donne pas une prévision physique non biaisée. Synchroniser les heures de clôture et disponibilités : « même date » ne prouve pas « information connue à l'instant de prévision ».

## 3. Mémoires et modèles flexibles : confrontation de preuves

### Corsi (2009) : l'idée multi-échelle avant la complexité

[Texte publié sur serveur universitaire](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf), *JFEC*7(2),174–196, DOI10.1093/jjfinec/nbp001. Lecture : résumé, §2.3/équation8, §3.1–3.2, PDF6–8 et13–14. Trois composantes quotidienne, hebdomadaire et mensuelle permettent une persistance apparente riche avec un modèle parcimonieux, sans vraie mémoire longue asymptotique. Données originales haute fréquence : USD/CHF, futures S&P500 et T-Bond ; le future S&P couvre1990–juillet2007. Le calcul de RV et les conventions de temps diffèrent du close-to-close. Des moyennes passées de r² sur1/5/20 séances sont ici une **adaptation multi-échelle sur rendements quotidiens**, à nommer ainsi ; ne pas présenter cette branche comme réplication HAR-RV. L'original note aussi l'intérêt d'une représentation logarithmique pour la positivité.

### Christensen, Siggaard, Veliyev : preuve favorable au ML, avec une cible distincte

[Manuscrit daté mai2022, arXiv v1 déposé19 janvier2026](https://arxiv.org/html/2601.13014v1), article publié *JFEC*2023,21(5),1680–1727, DOI10.1093/jjfinec/nbac020. Lecture : résumé, §§2.3–2.6, §3 et passage§5/tableau6. Le dépôt2026 n'est pas une étude nouvelle de2026. Le manuscrit étudie29 constituants du DJIA sur2001–2017, avec données haute fréquence et historiques de prédécesseurs. Les auteurs trouvent des gains des méthodes ML face aux variantes HAR et des avantages plus nets aux horizons longs. Leur comparaison principale §2.6 est en MSE, pas notre classement QLIKE. Le traitement du retour du log vers le niveau rappelle que exp(E[logY|X]) n'est généralement pas E[Y|X]. Transfert limité : comparer Ridge et arbres sur **mêmes dates, même information, même cible**, avec séparation chronologique ; aucun gain universel garanti.

### Branco, Rubesam, Zevallos (2024) : contrepoint à l'avantage automatique du non-linéaire

[Notice primaire éditeur](https://www.sciencedirect.com/science/article/abs/pii/S0927539824000598), *Journal of Empirical Finance*78,101524. Accès corps403 ; résumé primaire indexé consulté, pas tableaux ou code. La référence et les précisions d'échantillon figurent déjà dans SOURCE_MAP : dix indices,2000–2021, horizons quotidien/hebdomadaire/mensuel de mesures réalisées. Le résumé indique des gains des variables supplémentaires aux horizons courts, sans supériorité statistique générale des méthodes ML non linéaires. L'exercice économique mensuel favorise des modèles simples ; il ne sera pas importé dans le projet de cours. Cette tension avec CSV motive une question falsifiable : le gain vient-il d'une meilleure information ou de la fonction de prévision ? Elle n'établit ni impossibilité du ML ni domination certaine de Ridge.

Pour le protocole cœur, Ridge sert à contrôler la variance d'estimation quand les mémoires et le VIX sont corrélés ; l'arbre teste seuils et interactions. Aucun papier ci-dessus ne permet de choisir après coup l'algorithme gagnant. Toute standardisation, sélection de variables, régularisation, profondeur et correction log→niveau utilise seulement les données autorisées au moment considéré. Si Ridge est ajusté en log sous erreur quadratique, son objectif d'apprentissage diffère de QLIKE en niveau ; la correction et sa validation sont une composante explicite du modèle.

## 4. Extensions conditionnelles, chacune avec son contrepoint

### OHLC : plus d'information dans la journée, mais risque de changer la quantité

[Rogers–Satchell, texte auteur](https://www.skokholm.co.uk/wp-content/uploads/2016/01/R_Satchell_HLOC.pdf), publié1991, *Annals of Applied Probability*1(4),504–512. Lecture : résumé et introduction PDF1–2. Sous log-prix brownien à dérive constante, l'estimateur proposé est insensible à la dérive ; les auteurs soulignent l'erreur due à l'observation discrète des extrema. Cette source permet de discuter un signal de range avec hypothèses, sans présenter les maxima/minima quotidiens comme une observation exacte de variance. L'ouverture et la nuit restent à traiter séparément. Garder Y20 en cible pour mesurer l'apport prédictif d'OHLC. Remplacer simultanément cible et entrées empêcherait cette attribution. Les formules Parkinson/Garman–Klass/Yang–Zhang exigent leur texte primaire avant une implémentation dédiée ; elles ne sont pas toutes réputées étudiées ici.

### Asymétrie et PDV : signes et amplitudes portent des informations distinctes

[Patton–Sheppard, publié2015, copie auteur](https://public.econ.duke.edu/~ap172/Patton_Sheppard_REStat_2015.pdf), *Review of Economics and Statistics*97(3),683–697. Lecture : résumé et introduction PDF1–2. Données haute fréquence du S&P500 et105actions ; les variations négatives passées et les sauts négatifs ont des relations différentes avec la volatilité future. Cela motive une ablation des mémoires positives/négatives ; des carrés de rendements quotidiens signés ne sont toutefois pas les semivariances intrajournalières de ce papier.

[Guyon–Lekeufack (2023), DOI](https://doi.org/10.1080/14697688.2023.2221281) et [code auteur](https://github.com/Jordylek/VolatilityIsMostlyPathDependent). Lecture actuelle : README et arborescence du dépôt ; notice SSRN403. SOURCE_MAP conserve la portée des lectures antérieures. Le README donne un exemple SPX/VIX Yahoo et des notebooks empiriques/pricing, non exécutés. L'inspiration est la dépendance de la volatilité à l'histoire signée et à l'amplitude des rendements ; une régression discrète positive sur Y20 reste notre adaptation. Les pourcentages expliqués du résumé ne constituent ni un score QLIKE local ni une garantie hors échantillon. Le pricing optionnel n'appartient pas au projet de cours.

### Rugosité : hypothèse de trajectoire, puis problème d'identification

[Gatheral–Jaisson–Rosenbaum, arXiv1410.3394v1 (2014)](https://arxiv.org/abs/1410.3394), publié2018 ; lecture actuelle : notice et résumé seulement. Les auteurs proposent une dynamique de log-volatilité rugueuse et rapportent des gains de prévision sur leurs mesures réalisées. Ce résultat n'identifie pas un Hurst latent à partir de Y20.

[Cont–Das, arXiv2203.13820v2 du1avril2022](https://arxiv.org/html/2203.13820v2), lecture : résumé, expériences§4.1–4.2 autour des figures14–15 et discussion§6. Le comportement rugueux d'une mesure réalisée peut résulter de son estimation ; un faible H estimé sur RV ne suffit pas à rejeter une volatilité instantanée de régularité brownienne. Une étude de H sur des moyennes chevauchantes de r² serait particulièrement délicate : agrégation, bruit et dépendance sont entremêlés. Cet axe exige une question distincte et des simulations identifiantes ; il est une extension théorique, pas une priorité pour améliorer mécaniquement le score du cœur.

### Structure par terme et PCA : décrire des facteurs avant de prédire

[Page officielle Cboe de structure par terme](https://www.cboe.com/tradable_products/vix/term_structure), lecture de la définition des indices : VIX9D, VIX30jours, VIX3M, VIX6M, VIX1Y. Ce sont des horizons distincts d'indices implicites sur options SPX ; la courbe de ces indices n'est pas une courbe de futures VIX. Disponibilités historiques et méthodologies doivent être vérifiées séparément avant constitution d'un panel.

Proposition méthodologique propre au projet, non résultat empirique de Cboe : comparer d'abord un niveau et une pente préspecifiée, puis une analyse en composantes principales (PCA). La PCA maximise la variance expliquée des entrées, pas la qualité de prévision Y20 ; première composante ≠ meilleur signal. Centrage, mise à l'échelle et vecteurs propres sont estimés sur apprentissage seulement puis appliqués aux dates suivantes ; leur signe est conventionnel. La réduction de dimension ne justifie ni disponibilité rétroactive ni avantage prédictif. Aucun article spécifique sur une PCA de courbe n'a été lu dans ce lot ; aucune citation décorative n'est ajoutée.

## 5. Conséquences opérationnelles pour un mémoire défendable

1. Fixer la quantité Y20, le prix exact, son horloge, ses unités et la convention de clôture avant de comparer. Publier séparément source observée, transformation construite et paramètre estimé.
2. Poser les baselines historiques (moyenne passée/EWMA) et VIX transformé ; comparer ensuite historique seul, VIX seul et combinaison. Pour isoler la non-linéarité, conserver les entrées entre Ridge et arbre.
3. À une origine t, un label d'origine s n'est utilisable que si s+20≤t et si l'observation finale est déjà disponible. Une validation chronologique qui ignore cette maturité peut apprendre sur le futur. Interdire toute normalisation globale.
4. Les labels quotidiens se chevauchent sur19 rendements : les pertes ne sont pas des observations indépendantes. Estimer l'incertitude par une méthode tenant compte de la dépendance, avec réglages préspecifiés et sensibilité ; un lag19 n'est pas une preuve que toute dépendance est épuisée. Les modèles de volatilité ajoutent de la persistance.
5. Réserver un test final, documenter toutes les variantes et analyser les crises sans supprimer après coup les cas défavorables. Présenter différence moyenne QLIKE, incertitude et stabilité ; un écart minuscule ne suffit pas à déclarer une domination. Ajouter une autre perte comme diagnostic seulement, avec son objet statistique expliqué.
6. Le résultat attendu est un constat testable sur l'information et le protocole, y compris absence de gain. Prévision du risque, causalité, prix d'option, profit de trading et décision d'investissement sont des conclusions différentes ; seules les premières sont visées ici.

## 6. Sources, fichiers et reproduction documentaire

Corpus local lu : `AGENTS.md` canonique, début et prescriptions pédagogiques/documentaires ; `research/SOURCE_MAP.md`, recherches ciblées et passages750–860, renvois Patton/Corsi/CSV/PDV/rough/OHLC. Le fichier entier n'a pas été relu. Les résultats d'anciennes expériences ne sont pas recalculés ni utilisés pour choisir un gagnant de cours. Les documents externes ont été ouverts dans le navigateur documentaire, avec les échecs signalés. Aucun PDF ni code tiers redistribué.

Livrables temporaires : `LITERATURE_REVIEW.md` (présent texte), `REFERENCES.bib` (métadonnées fiables et URL des versions effectivement accessibles). La date d'accès ne signifie pas disponibilité historique. La bibliographie distingue le manuscrit CSV mai2022 du publié2023 et le préprint rough2014 du publié2018 ; Cont–Das v2 est daté du1avril2022, la v3 de2023 n’a pas été étudiée. La version Cboe actuelle est v6.0/26février2026 ; elle n'est pas présentée comme une archive d'époque. Les numéros PDF indiqués partent de1 ; pagination imprimée fournie quand identifiable.

Aucune commande de reproduction financière : rien n'a été estimé. Aucune hypothèse de gain certain, aucune recommandation d'achat. Prochaine action documentaire utile : intégrer ces références au protocole cœur, puis vérifier source/horaires des données avant tout calcul. Les extensions restent conditionnelles.
