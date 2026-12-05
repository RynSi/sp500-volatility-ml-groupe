# Comprendre et défendre l’expérience de prévision du risque S&P 500

Parcours de remise. Suivre d’abord les [données et la cible](#2-variables-unités-et-cible-à-prévoir), les [modèles](#6-les-modèles-et-leurs-calculs), le [calcul d’une date réelle](#18-suivre-une-prévision-du-fichier-à-la-perte), puis les [résultats principaux](#10-résultats-du-lot-principal-sur-les-mêmes-61-origines). Le [budget de risque SPX](#22-contrôle-empirique-du-budget-de-risque-sur-spx) sert d’application à l’oral. Les études de marché locales et les comparaisons supplémentaires figurent dans les chapitres de fin. Les [contrôles finaux](#27-contrôles-finaux-et-portée-de-la-remise) distinguent les calculs, les archives et les questions empiriques ouvertes.

## 0. Qu’avons-nous testé ?

Le projet part d’une question de prévision, puis pose une question de gestion. Au moment où l’on observe une nouvelle clôture du S&P 500, quelle sera l’ampleur de ses mouvements pendant les vingt séances suivantes ? Une fois cette ampleur prévue, quelle fraction du capital exposer pour viser 10 % de risque annualisé ?

| Étude | Ce que les modèles produisent | Comment on les juge | Ce qui a été fait |
|---|---|---|---|
| **1. Prévision du risque SPX** | Une estimation de la moyenne des carrés des vingt prochains rendements, appelée **Y20** | Sur chaque même date, on compare les prévisions au Y20 réalisé avec la perte QLIKE. Une perte plus faible indique une meilleure prévision selon ce critère. | **Exécuté.** Comparaison principale sur 61 dates espacées, puis contrôle de sensibilité sur 1 212 dates quotidiennes. L’ajout du VIX au même Ridge hybride améliore les deux moyennes. [Résultats](#10-résultats-du-lot-principal-sur-les-mêmes-61-origines) |
| **2. Dimensionnement du risque sur SPX** | La prévision passe dans une règle commune qui fixe un **poids d’exposition** entre 0 % et 100 % | Après deux séances d’attente, on mesure sur vingt séances l’écart entre l’amplitude observée de l’exposition et le budget de 10 %. | **Exécuté.** 61 blocs sur les mouvements historiques de SPX. Le Ridge direct et le VIX recalibré donnent un contrôle du risque très proche. [Résultats](#22-contrôle-empirique-du-budget-de-risque-sur-spx) |
| **3. Performance nette d’un portefeuille SPY–cash** | La prévision règle combien investir dans l’ETF SPY et combien laisser en cash USD. | Ouvertures, distributions, rémunération du cash et frais permettent de mesurer richesse et risque. | **Backtest local exécuté sur 61 décisions.** [Protocole](#20-utilité-économique--de-y20-à-une-exposition-spy-contre-cash) |
| **4. Portefeuille actions, obligations et or** | Une matrice de risque guide la répartition entre SPY, BND et GLD. Deux variantes changent seulement la prévision du risque actions. | On vérifie d’abord les poids, puis les rendements nets, les coûts, le risque et l’équivalent certain. | **Backtest local exécuté sur 61 décisions.** [Contrôles et protocole](#24-raccorder-un-portefeuille-actions-obligations-et-or) |

**Est-ce de l’optimisation de portefeuille ?** Les exercices ont deux mandats. Pour SPY–cash, une formule dimensionne une exposition à partir d’une cible de volatilité. Pour SPY–BND–GLD, un optimiseur choisit les poids de variance minimale sous contraintes. Dans les deux cas, le modèle ML prévoit d’abord le risque. Les portefeuilles évaluent ensuite ce que cette prévision change dans les décisions. [Contrôle et optimisation](#212-allocation-contrôle-et-optimisation)

## 1. La question financière exacte

**Après observation de la clôture du S&P 500, peut-on mieux prévoir l’amplitude moyenne de ses mouvements pendant les vingt séances suivantes que par une mesure historique simple ?**

Trois questions se succèdent. La persistance des fluctuations justifie-t-elle une référence EWMA ou une dynamique GARCH ? Des variables historiques et une régression améliorent-elles cette référence ? Une information issue des options, le VIX, ajoute-t-elle quelque chose au même modèle historique ? Le contraste principal annoncé avant les scores répond à cette dernière question : comparer deux Ridge hybrides qui ne diffèrent que par la présence du VIX.

Une hausse de 3 % et une baisse de 3 % ont la même amplitude et des conséquences opposées pour une position longue. Le modèle estime l’ampleur des mouvements. Cette estimation donne ensuite une taille d’exposition dans le test de budget SPX. Une erreur de taille se mesure en points de risque. Le portefeuille SPY–cash prolonge ce test en valorisant une position négociable, ses flux et les frais.

Le S&P 500 est ici un **indice de prix**. Il décrit le niveau d’un panier d’actions, sans réinvestissement des dividendes dans la série utilisée. SPY, un ETF négociable qui cherche à répliquer cet indice, est un autre objet. Les remplacer l’un par l’autre changerait les données, les ajustements et certaines conventions économiques.

## 2. Variables, unités et cible à prévoir

Une séance est une journée d’ouverture du marché. L’indice t parcourt les séances du calendrier XNYS, sans compter les week-ends ni les jours de fermeture. Les symboles utilisés sont les suivants.

| Symbole | Définition | Unité |
|---|---|---|
| C_t | Clôture de l’indice de prix à la séance t | Points d’indice |
| r_t | Rendement logarithmique clôture à clôture | Décimal, sans unité |
| Y_t | Moyenne des vingt carrés strictement futurs | Rendement quotidien décimal au carré |
| u_t | État EWMA après observation du rendement de t | Même unité que Y_t |
| f_t | Prévision de Y_t produite à l’origine t | Même unité que Y_t |
| v_t | Proxy quotidien construit à partir du VIX retardé | Même échelle conventionnelle que Y_t |
| X_t | Vecteur des variables explicatives connues à l’origine | Selon chaque variable |
| ℓ(Y_t,f_t) | Erreur QLIKE constatée après maturité de la cible | Sans dimension |

On définit d’abord le rendement :

$$
r_t=\log\!\left(\frac{C_t}{C_{t-1}}\right).
$$

Les logarithmes permettent d’additionner les rendements de plusieurs périodes pour retrouver le logarithme du rapport des prix. Le modèle distingue le carré de cette somme de la somme des carrés.

La cible est :

$$
Y_t=\frac1{20}\sum_{h=1}^{20}r_{t+h}^{\,2}.
$$

Le rendement de t n’entre pas dans cette cible. Le premier est celui entre C_t et C_(t+1) ; le dernier est celui entre C_(t+19) et C_(t+20). Il faut donc **vingt et une clôtures** pour construire vingt rendements. La date de maturité du label est la vingtième séance après l’origine.

Ce n’est pas une variance empirique centrée. En notant la moyenne des vingt rendements r̄, on obtient :

$$
\frac1{20}\sum_{h=1}^{20}r_{t+h}^{\,2}
=\frac1{20}\sum_{h=1}^{20}(r_{t+h}-\bar r)^2+\bar r^{\,2}.
$$

Pour le démontrer, développer le carré de r−r̄, puis utiliser la somme des écarts à la moyenne, qui vaut zéro. La cible contient donc aussi le carré de la moyenne réalisée. Au niveau conditionnel, le même principe donne E[r²|information] = Var(r|information) + E[r|information]².

La présentation en points de volatilité annualisée est :

$$
\sigma_t^{ann}=100\sqrt{252Y_t}.
$$

Le facteur 252 est une convention de séances par année. Cette transformation sert à lire l’ordre de grandeur ; elle ne transforme pas Y_t en volatilité latente exactement observée. La variance du rendement cumulé sur vingt séances ferait intervenir les covariances entre rendements, si elles ne sont pas nulles.

**Lien avec le code.** [data.py](src/volatility_ml/data.py), fonction `make_panel`, calcule les rendements, les variables, `label_end` et `y`. La moyenne mobile de carrés décalée de vingt lignes correspond à la formule strictement future sur le calendrier conservé.

## 3. Données observées et transformations construites

La capture granulée reste locale. Ses empreintes sont dans [historique.json](results/historique.json). L’audit d’entrée du résultat principal constate **2 512 séances**, du **1 décembre 2016 au 30 novembre 2026**.

| Série observée | Source et colonne | Convention et utilisation |
|---|---|---|
| S&P 500 | [FRED SP500](https://fred.stlouisfed.org/series/SP500), `SP500` | Clôture d’indice de prix en points ; aucune reconstruction de dividendes |
| VIX | [Cboe, historique](https://www.cboe.com/tradable-products/vix/vix-historical-data/), `CLOSE` | Points de volatilité annualisée, horizon de trente jours calendaires |
| VIXCLS | [FRED VIXCLS](https://fred.stlouisfed.org/series/VIXCLS) | Rapprochement de la clôture du même indice VIX, pas une mesure indépendante |
| Séances de marché | `exchange_calendars`, calendrier `XNYS` | Calendrier extérieur au fichier SPX, pour détecter les dates attendues |

Les fichiers sont des captures reçues le 1 décembre 2026. La diffusion FRED du S&P 500 est glissante sur dix ans : demander aujourd’hui une date de début plus ancienne ne fournit pas nécessairement cette histoire. Les fichiers locaux, leurs empreintes SHA256 et le protocole identifient l’expérience exécutée. Une capture plus récente peut présenter une autre couverture ou des révisions.

Le lecteur refuse les dates dupliquées, non ordonnées ou manquantes, les valeurs observées non positives et une clôture SPX absente sur une séance attendue. Il ne rapproche pas deux prix distants en supprimant silencieusement le jour manquant. Les VIX absents restent absents ; aucune valeur future ne les remplit. L’audit exécuté rapporte zéro clôture SPX et zéro VIX manquants sur les 2 512 séances, et une différence maximale Cboe/FRED égale à zéro sur leur support commun.

Une date de séance n’est pas une preuve d’heure de réception. Le marché américain se lit en **America/New_York**, avec jours courts et changements d’heure ; les fichiers utilisés portent une date de séance sans horodatage de disponibilité complet. L’origine t signifie ici une construction rétrospective **après disponibilité des données de t**, et non un ordre exécuté exactement à 16 h. Le VIX est retardé d’une séance pour ne pas supposer deux clôtures simultanément disponibles. Ce retard ne certifie pas à lui seul une exécution réelle sur la clôture SPX courante.

Les niveaux SPX et VIX sont les observations. Les rendements, Y20, EWMA, parts baissières et mémoires sont des transformations reconstruites. Les coefficients, facteurs de niveau, arbres et paramètres GARCH sont estimés. Les fenêtres, le retard, les grilles et le calendrier de réestimation sont des choix de protocole. Cette distinction empêche de présenter un paramètre appris comme une donnée directement observée.

**Code.** [run.py](run.py) compare les empreintes des trois fichiers avant toute lecture d’apprentissage. [data.py](src/volatility_ml/data.py), fonctions `read_series` et `load`, contrôle les dates, les séances et le rapprochement VIX. Voir §13 pour la procédure autorisée.

## 4. Pourquoi ces variables explicatives ?

Une **feature** est une colonne d’entrée ; un modèle est la règle qui apprend à combiner ces colonnes. Une variable économiquement plausible peut être redondante ou trop bruitée pour améliorer un score futur. Chaque ajout est donc confronté à une variante qui conserve les autres éléments du protocole.

### 4.1 Amplitudes historiques à cinq, vingt et soixante séances

Pour m dans {5,20,60} :

$$
RV_{m,t}=\frac1m\sum_{k=0}^{m-1}r_{t-k}^{\,2},
\qquad x_{m,t}=\log RV_{m,t}.
$$

Le log de RV5 décrit une intensité récente, sensible à un changement rapide. RV20 représente un niveau d’environ un mois et fournit aussi une prévision naïve séparée en niveau. RV60 aide à distinguer un choc bref d’un régime élevé persistant. Le logarithme réduit les différences d’échelle entre épisodes et permet des corrections multiplicatives ; ce choix ne garantit pas la normalité des erreurs.

Les trois fenêtres se recouvrent : elles ne constituent pas trois sources indépendantes. Cette redondance motive une comparaison entre OLS et Ridge. Ajouter toutes les différences entre ces mêmes colonnes ne créerait pas automatiquement de nouvelle information.

Le projet nomme **H0** ce paquet de trois log-amplitudes. Il reprend l’idée de mémoires multiples associée au HAR de Corsi, mais ne calcule pas la variance réalisée intrajournalière du papier original. Ici, RV est une notation de moyennes de carrés quotidiens ; le projet est une adaptation de l’idée multi-échelle.

### 4.2 Fraction de l’énergie provenant des baisses : downside20

$$
D_t=\frac{\sum_{k=0}^{19}r_{t-k}^{\,2}\mathbf1_{\{r_{t-k}<0\}}}
{\sum_{k=0}^{19}r_{t-k}^{\,2}}.
$$

Le numérateur est une sous-somme de termes positifs du dénominateur, donc D est entre 0 et 1 lorsque le total est positif. D décrit une **part de carrés**, pas la proportion de journées négatives. Une baisse de 4 % peut peser davantage que plusieurs petites hausses. À énergie totale égale, une histoire dominée par les baisses peut être associée à un risque futur différent ; le modèle teste cette hypothèse, il n’identifie pas un mécanisme causal de levier ou de ventes contraintes.

Dans ce code, une fenêtre de total nul rend le ratio indisponible et la ligne sort du support commun ; elle n’est pas remplie par une valeur future. Le laboratoire H9 utilisait une convention neutre 0,5 dans ce cas. Le projet doit donc être décrit par son code effectif, même lorsqu’aucun cas réel de ce type n’a modifié le résultat archivé.

L’ablation ajoute D à H0. Son effet principal observé est légèrement défavorable : l’hypothèse n’est pas imposée par son intuition économique.

### 4.3 Mémoire signée courte : signed5

Pour k de 0 à 59, les poids sont :

$$
b_k=\frac{2^{-k/5}}{\sum_{j=0}^{59}2^{-j/5}},
\qquad R_{1,5,t}=\sum_{k=0}^{59}b_kr_{t-k},
\qquad S_{5,t}=\frac{R_{1,5,t}}{\sqrt{u_t}}.
$$

Le rendement courant a le poids le plus élevé. Un rendement vieux de cinq séances reçoit deux fois moins de poids qu’un rendement courant : cinq est la **demi-vie**, soixante la profondeur de fenêtre. La division par √u exprime la mémoire en unités de risque récent. Elle ne permet pas de lire S comme une probabilité.

Contrairement aux carrés, les rendements positifs et négatifs peuvent se compenser. Cette mémoire conserve aussi la récence et l’ordre des chocs, que la fraction uniforme D ne décrit pas de la même façon. Un signe négatif ne constitue pas un signal de rendement négatif futur : la sortie du modèle reste une intensité positive.

Le paquet **H1 du cours** est H0 + downside20 + signed5. Ce nom n’est pas l’expérience H1 du laboratoire sur les lois de distribution. La mémoire du premier lot est une adaptation courte de l’idée H13, avec profondeur 60, et non le paquet complet H13 à profondeur 252.

### 4.4 Information implicite retardée : log_vix_lag1

La transformation utilisée est :

$$
v_t=\frac{(VIX_{t-1}/100)^2}{252},
\qquad x_t^{VIX}=\log v_t.
$$

Le VIX en points est d’abord divisé par 100, puis mis au carré et ramené à une échelle quotidienne conventionnelle. Le logarithme est celui de cette variance proxy, pas simplement celui des points VIX bruts. La constante d’un modèle avec intercept peut absorber une transformation d’échelle constante, mais les comparaisons de prévisions brutes exigent des unités explicites.

Le VIX provient de prix d’options sur le même indice. Il peut refléter des anticipations et une compensation pour le risque absentes du seul historique. Il est cependant lié à une mesure risque-neutre et à trente jours calendaires ; Y20 décrit vingt séances futures réalisées. La mise en unité ne supprime ni ce décalage d’horizon ni une prime de risque de variance.

Deux références sont indispensables : VIX transformé brut et VIX transformé **recalibré sur le passé**. Le second contrôle empêche de créditer un modèle compliqué d’un gain qu’un simple ajustement de niveau apporte déjà. La comparaison H1/H1+VIX isole l’ajout de cette information à un estimateur commun, et non sa causalité économique.

La section 15 explique la comparaison de maturités et la PCA préparées. Les mesures d’ouverture et d’extrêmes resteraient réservées à une série OHLC dont la provenance et le sous-jacent sont établis.

## 5. Hypothèses : ce que le modèle suppose réellement

Les références EWMA et GARCH supposent une moyenne conditionnelle des rendements nulle pour interpréter le second moment comme variance. Cette hypothèse est une approximation de modèle, pas l’affirmation que chaque échantillon de rendements a une moyenne exactement nulle.

Les régressions supposent qu’une relation estimée dans le passé reste assez utile pendant l’année suivante. La réestimation annuelle permet une évolution des coefficients ; elle ne garantit pas l’absence de rupture pendant l’année. Le smearing global suppose qu’une correction résiduelle commune constitue une approximation raisonnable du passage log→niveau.

Les diagnostics de développement du fichier [export de l’audit dans results/historique.json](results/historique.json) ne permettent pas d’affirmer que les rendements sont indépendants : Ljung–Box à dix retards rejette l’absence de corrélation sur les rendements et leurs carrés selon son approximation classique ; ARCH-LM relève une dynamique des carrés après retrait d’une moyenne constante. Le développement comprend 1 200 lignes, un skew de −1,1402 et un excès de kurtosis de 21,5066. Ces observations motivent la prudence sur les queues et les approximations asymptotiques. Une p-valeur stockée à 0,0 pour les carrés signifie ici une limite de représentation numérique, pas une probabilité mathématiquement nulle.

Ces diagnostics sont exploratoires. Ils ne prouvent ni le mécanisme générateur exact, ni la validité d’un modèle gaussien, ni la supériorité prédictive d’un algorithme. La quasi-vraisemblance gaussienne de GARCH est un objectif d’estimation ; elle n’impose pas que les rendements observés ressemblent parfaitement à une normale.

## 6. Les modèles et leurs calculs

### 6.1 Références historiques : RV20 et EWMA

RV20 prévoit simplement Y par les vingt carrés passés. La longueur de son passé est la même que celle de la cible future, sans coefficient estimé.

EWMA actualise son état après chaque clôture :

$$
u_t=\lambda u_{t-1}+(1-\lambda)r_t^2,
\qquad \lambda=0{,}94.
$$

La pondération est positive et la somme des deux coefficients vaut un. En développant récursivement :

$$
u_t=\lambda^j u_{t-j}
+(1-\lambda)\sum_{k=0}^{j-1}\lambda^kr_{t-k}^2.
$$

Les chocs anciens reçoivent donc un poids géométriquement décroissant. Dans le cours, l’initialisation est le premier carré observable. λ=0,94 vient d’une convention historique quotidienne ; il n’a pas été sélectionné sur le pseudo-test comme optimum du S&P 500.

Pour prévoir vingt séances, il faut une hypothèse supplémentaire, et non multiplier automatiquement u par vingt. Si E_t[r_(t+1)²]=u_t, la récurrence donne :

$$
\mathbb E_t[u_{t+1}]
=\lambda u_t+(1-\lambda)\mathbb E_t[r_{t+1}^2]
=u_t.
$$

Par itération, chaque carré futur a la même prévision et leur moyenne est également u_t. EWMA prévoit donc Y20 par u_t. Multiplier par vingt prévoirait une somme et changerait la cible.

### 6.2 GARCH : choc récent et retour vers un niveau de fond

Le modèle utilise une variance h_t disponible avant le rendement r_t :

$$
h_t=\omega+\alpha r_{t-1}^2+\beta h_{t-1},
\qquad \omega>0,\quad\alpha\geq0,\quad\beta\geq0.
$$

α mesure la réaction au dernier carré et β la persistance de l’état. Avec ρ=α+β<1, le niveau de long terme du modèle est :

$$
\bar h=\omega+\rho\bar h
\quad\Longrightarrow\quad
\bar h=\frac{\omega}{1-\rho}.
$$

À la clôture t, le premier pas est h_(t+1|t)=ω+αr_t²+βh_t. Pour les pas suivants, l’hypothèse de moyenne conditionnelle nulle remplace le futur carré par son espérance :

$$
h_{t+k|t}=\omega+\rho h_{t+k-1|t}.
$$

En soustrayant h̄, chaque pas multiplie l’écart précédent par ρ. D’où :

$$
h_{t+k|t}=\bar h+\rho^{k-1}(h_{t+1|t}-\bar h),
\qquad
f_t^{GARCH}=\bar h+
(h_{t+1|t}-\bar h)\frac1{20}\sum_{j=0}^{19}\rho^j.
$$

Cette moyenne des vingt pas est la prévision adaptée à Y20. Le premier pas seul serait un autre objet. EWMA peut se lire comme une limite sans constante, avec α=0,06 et β=0,94, donc ρ=1 : sa formule de niveau stationnaire n’existe alors pas et son profil prévu reste plat.

**Estimation effective.** Le code [garch.py](src/volatility_ml/garch.py) minimise une quasi-log-vraisemblance gaussienne négative, à une constante près :

$$
Q(\omega,\alpha,\beta)
=\frac12\sum_{i\in train}\left(\log h_i+\frac{r_i^2}{h_i}\right).
$$

Le filtre h dépend de tous les paramètres ; minimiser Q ajuste donc une dynamique, pas une simple moyenne. Pour conditionner les nombres, le moteur multiplie les rendements par cent pendant l’optimisation et reconvertit les variances en décimales au carré. L’état initial est la moyenne des 75 premiers carrés d’apprentissage au plus.

Le moteur emploie SLSQP, trois départs préfixés, un maximum de 2 000 itérations et une tolérance d’objectif de 10⁻¹¹. Il borne la persistance à 0,999, conserve le meilleur objectif parmi les succès faisables et s’arrête si aucun n’est admissible. Ces contrôles ne sont pas un certificat d’optimum global ni un diagnostic complet de résidus. Les états sont ensuite filtrés causalement ; calculer une série entière par récurrence ne fait pas entrer les rendements futurs dans les états antérieurs.

### 6.3 Recalibrer un niveau sans ajouter de variables

Pour une référence positive f_i et les seuls labels mûrs d’apprentissage, on cherche un multiplicateur c>0. La perte QLIKE est :

$$
\ell(Y,cf)=\frac{Y}{cf}-\log\!\left(\frac{Y}{cf}\right)-1.
$$

La partie de sa moyenne qui dépend de c est A/c+log c, avec A=mean(Y_i/f_i). Alors :

$$
Q'(c)=-\frac{A}{c^2}+\frac1c=\frac{c-A}{c^2}.
$$

La dérivée est négative sous A et positive au-dessus. Le minimum unique est donc :

$$
c^*=\frac1n\sum_{i\in train}\frac{Y_i}{f_i}.
$$

C’est une moyenne des ratios, généralement différente de mean(Y)/mean(f). Le code [models.py](src/volatility_ml/models.py), fonction `fit_multiplier`, applique cette formule à EWMA et VIX. Le facteur est renouvelé chaque année sur le passé mûr. Être optimal sur ce passé n’assure pas une amélioration future : EWMA recalibrée fournit ici un contre-exemple.

### 6.4 Ridge hybride et Ridge directe

Pour la forme hybride, la réponse d’apprentissage est la correction logarithmique :

$$
z_i=\log(Y_i/u_i).
$$

Pour chaque colonne j, le scaler apprend uniquement sur le train sa moyenne m_j et son écart-type s_j ; il applique X̃_(ij)=(X_(ij)−m_j)/s_j aux dates suivantes. Une entrée constante ne doit pas provoquer une division par zéro. Ridge minimise, dans la convention scikit-learn utilisée :

$$
J(a,b)=\sum_{i\in train}(z_i-a-\widetilde X_i b)^2
+\alpha\sum_jb_j^2.
$$

La constante a n’est pas pénalisée. Les colonnes standardisées sont centrées sur train : annuler la dérivée en a donne a=z̄. En dérivant ensuite en b et en regroupant les termes :

$$
-2\widetilde X^T(z-\bar z\mathbf1-\widetilde Xb)+2\alpha b=0,
$$

$$
(\widetilde X^T\widetilde X+\alpha I)b
=\widetilde X^T(z-\bar z\mathbf1).
$$

Pour α>0, toute direction b non nulle reçoit une courbure positive : la pénalité limite les compensations instables entre fenêtres corrélées. Elle introduit aussi un biais. La bibliothèque choisit le solveur de Ridge avec son option automatique ; le projet ne prétend pas avoir exécuté une descente de gradient pour ce système ni formé explicitement une inverse de matrice.

La version directe prend z_i=log Y_i, sans offset EWMA. Les deux utilisent les mêmes variables pour le contraste d’architecture. La forme hybride peut faciliter une correction autour d’un état utile ; elle peut aussi imposer une ancre défavorable. L’expérience mesure cette possibilité au lieu de déclarer l’hybride supérieur par construction.

**Attention à α.** Le laboratoire personnel utilisait une erreur moyenne pondérée, avec poids de somme un. La convention scikit-learn ci-dessus utilise une somme. Pour conserver une pénalité moyenne fixe de 1 sur n lignes d’un seul actif, il faut α=n. Le lot principal a sélectionné α=100 dans sa propre convention. L’extension et H4 corrigé utilisent α=n pour reprendre une pénalité moyenne fixe ; ces nombres ne sont pas contradictoires et ne sont pas directement comparables.

### 6.5 Du logarithme à une prévision de niveau positive

Si z=g(X)+ε et Y=u exp(z), alors :

$$
\mathbb E[Y\mid X,u]
=u\exp(g(X))\mathbb E[\exp(\varepsilon)\mid X,u].
$$

Le facteur final ne vaut pas nécessairement un. Le code emploie le smearing global de train :

$$
S=\frac1n\sum_{i\in train}\exp(z_i-\widehat g(X_i)),
\qquad
f_t=u_t\exp(\widehat g(X_t))S.
$$

Pour la forme directe, u vaut un dans ce calcul. Standardisation, coefficients et S restent ceux du passé autorisé de l’année. Ce facteur corrige le retour en niveau en moyenne d’apprentissage ; il ne garantit pas la calibration dans chaque régime. Des résidus fortement hétéroscédastiques peuvent rendre un facteur global insuffisant.

### 6.6 OLS, forêt et boosting : ce qu’ils ajoutent

OLS reprend l’objectif quadratique logarithmique sans la pénalité Ridge. Il contrôle si la contraction des coefficients améliore réellement le futur. Son résultat ne permet pas d’affirmer que régulariser est toujours utile.

Une forêt aléatoire construit des arbres de régression sur des rééchantillonnages du **train autorisé**, puis moyenne leurs sorties dans l’espace logarithmique. Un arbre découpe l’espace des variables en régions où la réponse est représentée simplement ; il peut exprimer un seuil ou une interaction entre amplitudes. Les réglages sont 150 arbres, toutes les variables candidates aux divisions, un thread et une graine fixe. La taille minimale de feuille est choisie entre 20 et 50 lignes ; 50 est retenu. Cinquante lignes dont les cibles se recouvrent ne sont pas cinquante observations indépendantes. Le bootstrap interne sert à construire l’estimateur, pas à calculer notre intervalle d’incertitude temporelle.

Le boosting ajoute successivement de petits arbres. Pour une perte demi-quadratique sur z :

$$
L(g)=\frac12(z-g)^2,
\qquad \frac{\partial L}{\partial g}=g-z.
$$

Le négatif du gradient est le résidu z−g. Un nouvel arbre approche cette direction, et le prédicteur devient :

$$
g_m(X)=g_{m-1}(X)+\eta T_m(X).
$$

HistGradientBoosting utilise une construction par histogrammes et des calculs de courbure ; cette formule décrit le principe, sans prétendre reproduire toutes ses subdivisions internes. Le cours fixe 120 itérations, η=0,05, au moins 30 lignes par feuille et une régularisation L2 de 1 ; il compare 3 et 7 feuilles maximales, puis retient 3. L’arrêt anticipé est désactivé : aucune validation interne aléatoire ne sélectionne une durée avec des dates futures.

La forêt et le boosting utilisent H1+VIX et la même cible log(Y/u) avec smearing. Leur capacité à représenter des interactions n’est pas une preuve de gain. Les réglages sont limités pour contenir le nombre de variantes, le coût et le risque de surapprentissage ; ils ne sont pas présentés comme des optima universels.

Les constructeurs et le retour en niveau sont dans [models.py](src/volatility_ml/models.py). Les grilles, le retard VIX et les constantes se trouvent dans [experiment.json](configs/experiment.json).

## 7. Lire un résultat réel étape par étape

Le tableau agrégé contient une ligne par méthode. Pour les deux Ridge comparés dans le test principal, on retrouve 0,231940 avec les seules variables historiques et 0,216199 avec le VIX ajouté. La différence des moyennes vaut environ 0,015741. Elle est égale à la moyenne des différences par date puisque les deux modèles ont exactement les mêmes 61 origines et la même pondération. Ce calcul compare des pertes sans dimension. On ne peut pas le lire comme un nombre de points de volatilité ou un rendement.

Sur les 61 différences, 37 favorisent le modèle enrichi. Un petit nombre de grandes améliorations peut compter davantage que plusieurs petites dégradations. GARCH illustre le même mécanisme de façon plus nette face à EWMA : il a la meilleure moyenne avec seulement 29 dates favorables.

Le [notebook](projet.ipynb) suit la couverture des données, les diagnostics, la construction d’une ligne, les coupures, les réglages et les résultats. Il contient les graphiques du parcours d’archives et une démonstration de seuil de régression à quatre valeurs algébriques. Le tableau des réglages utilise les paramètres des estimateurs effectivement instanciés par le code. Les lignes individuelles et les prévisions datées restent dans la capture et les sorties locales autorisées.

## 8. Chronologie : empêcher le futur d’entrer dans le passé

### 8.1 Sélection des méthodes et estimation annuelle sont deux opérations

La **sélection** choisit un hyperparamètre, comme la force de Ridge ou la taille de feuille. L’**entraînement** ajuste ensuite les coefficients ou les arbres pour ce choix. Le **test** évalue des prévisions après fixation de la méthode. Un **état** EWMA ou GARCH peut évoluer chaque jour avec un nouveau rendement connu sans qu’un paramètre soit réestimé chaque jour.

Le lot principal sélectionne les hyperparamètres sur les seules origines de validation 2019–2021, avec apprentissages annuels croissants. Les cibles de validation doivent finir au plus tard le 31 décembre 2021. La sélection est conduite sur H1 hybride **sans VIX**, puis le même paramètre est conservé dans toutes les variantes d’une famille. Elle choisit α Ridge=100, feuille minimale RF=50 et maximum de feuilles boosting=3, sur 37 origines de validation. Cela fournit des ablations à réglage commun ; ce n’est pas une optimisation séparée de chaque variante.

Le pseudo-test commence en janvier 2022. À chaque première séance annuelle, le code ne conserve dans train que les lignes dont :

$$
\text{label\_end}<\text{première séance annuelle}.
$$

Un label de décembre dont la fin tombe en janvier n’est donc pas connu au gel et doit être écarté. La vérification porte sur sa **fin**, pas seulement sur la date de son origine.

| Année évaluée | Dernière fin de label dans le train principal | Nombre de lignes d’apprentissage |
|---|---|---:|
| 2022 | 31 décembre 2021 | 1 200 |
| 2023 | 30 décembre 2022 | 1 451 |
| 2024 | 29 décembre 2023 | 1 701 |
| 2025 | 31 décembre 2024 | 1 953 |
| 2026 | 31 décembre 2025 | 2 203 |

Les résultats d’une année déjà écoulée peuvent entrer dans l’apprentissage d’une année suivante une fois mûrs. C’est une évaluation séquentielle à fenêtre croissante, pas un unique estimateur figé avant 2022. Les hyperparamètres, eux, restent ceux sélectionnés avant le pseudo-test. GARCH utilise des rendements observés avant le gel ; il n’a pas besoin de labels Y20 pour son estimation de vraisemblance.

### 8.2 Chevauchement : trois situations à ne pas confondre

Les lignes d’apprentissage sont quotidiennes : deux labels voisins partagent dix-neuf rendements. Cela n’est pas une fuite si tous leurs rendements sont déjà observés, mais réduit l’information indépendante par rapport au nombre de lignes.

La grille principale d’évaluation garde une origine toutes les vingt séances. Elle est ancrée à la première séance de la partition et ne redémarre ni à chaque année ni après un trou. Les 61 cibles principales ne partagent pas de rendement, même si deux fenêtres peuvent partager la clôture qui sépare leurs rendements. Les fenêtres d’entrée, les régimes de marché et les trains restent dépendants : absence de recouvrement ne signifie pas indépendance.

La grille quotidienne secondaire comporte **1 212 origines** et des cibles recouvrantes. Elle vérifie la sensibilité de la moyenne à la phase d’échantillonnage, mais ne multiplie pas par vingt la preuve statistique. Aucun intervalle naïf supposant 1 212 observations indépendantes n’est utilisé pour le principal.

Le code vérifie des clés de dates uniques, le support commun des variantes et l’absence de recouvrement des horizons principaux. Les colonnes du modèle sans VIX sont elles aussi comparées sur le support commun avec VIX : aucun modèle ne reçoit un sous-échantillon choisi parce qu’il y gagne.

### 8.3 Pourquoi dire « pseudo-test rétrospectif » ?

La série 2022–2026 est séparée de la sélection numérique du lot principal. Mais une partie de ces périodes a déjà été inspectée dans le laboratoire et les hypothèses viennent d’une recherche existante. Des entrées causales ne rendent pas automatiquement le choix de protocole historiquement vierge. Le résultat est donc un **soutien rétrospectif exploratoire**, pas une confirmation prospective.

Le retard VIX, la purge des labels et la standardisation passée contrôlent des fuites mécaniques précises. Ils n’effacent ni l’influence de recherches antérieures, ni les révisions possibles des fichiers finaux, ni l’incertitude des horloges de publication.

**Code et protocole.** [annual_folds dans data.py](src/volatility_ml/data.py), [select/predict_folds/summarize dans pipeline.py](src/volatility_ml/pipeline.py), méthodologie du tag `archive/cours-2026-12-01`.

## 9. Évaluer les prévisions avec des pertes appariées

### 9.1 QLIKE, le critère principal

Pour Y>0 et f>0 :

$$
\ell(Y,f)=\frac{Y}{f}-\log\!\left(\frac{Y}{f}\right)-1.
$$

Avec q=Y/f, la dérivée en q est 1−1/q et la dérivée seconde vaut 1/q²>0. La perte est minimale, égale à zéro, lorsque q=1. Les ratios éloignés de un sont pénalisés ; une forte sous-prévision rend le terme Y/f très grand.

Pour savoir quel objet elle cherche en moyenne, notons m=E[Y|information]. Les termes en f de la perte attendue sont m/f+log f. Leur dérivée est :

$$
\frac{f-m}{f^2}.
$$

Le minimum est f=m. QLIKE vise donc la moyenne conditionnelle de la cible positive. Le résultat théorique de Patton sur les proxys imparfaits suppose des conditions précises de biais conditionnel ; il ne certifie pas automatiquement notre Y20 ni un classement dans un petit échantillon fini.

Le code refuse Y≤0 et f≤0 pour la forme normalisée utilisée ; aucune série de pertes n’est sauvée par un plancher choisi après lecture des scores. Une politique différente pour Y=0 exigerait un protocole explicite.

### 9.2 Métriques secondaires et unités

$$
MAE=\frac1N\sum_t|Y_t-f_t|,
\qquad RMSE=\sqrt{\frac1N\sum_t(Y_t-f_t)^2}.
$$

MAE et RMSE gardent les unités de variance quotidienne ; la MSE sous la racine est en rendement à la puissance quatre. L’erreur absolue annualisée compare séparément les racines :

$$
MAE_{ann}=\frac{100}{N}\sum_t
\left|\sqrt{252Y_t}-\sqrt{252f_t}\right|.
$$

Elle s’exprime en points de volatilité annualisée, pas en points de rendement gagné. La racine étant non linéaire, minimiser cette erreur ne revient pas à minimiser la MSE sur variance.

Deux R² ont des dénominateurs différents :

$$
R^2=1-\frac{\sum(Y-f)^2}{\sum(Y-\bar Y)^2},
\qquad
R^2_{EWMA}=1-\frac{\sum(Y-f)^2}{\sum(Y-u)^2}.
$$

Le second mesure une réduction d’erreur quadratique face à une référence disponible à l’origine. Le premier compare à la dispersion autour de la moyenne réalisée de l’échantillon ; il ne transforme pas cette moyenne future en prévision utilisable. Un R² négatif est possible. Le ratio mean(f)/mean(Y) décrit un niveau moyen, sans prouver une calibration correcte à chaque date.

### 9.3 Contrastes et incertitude

Pour comparer un témoin A et un candidat B, calculer sur **chaque même date** :

$$
d_t=\ell(Y_t,f_{A,t})-\ell(Y_t,f_{B,t}).
$$

Une moyenne positive favorise B. Les mêmes dates évitent qu’une crise absente d’un modèle modifie artificiellement le classement. La moyenne, la médiane, le nombre de dates gagnantes et les résultats annuels répondent à des questions différentes : un gain moyen peut provenir de quelques grands écarts.

Le bootstrap circulaire rééchantillonne des **blocs de dates consécutives**, avec retour au début de la séquence, puis recalcule la moyenne de d. Le principal emploie trois origines par bloc, 4 000 tirages et une graine fixée. L’audit ajoute des blocs de deux et six. Les intervalles sont les quantiles 2,5 % et 97,5 % de ces moyennes.

Cette méthode conserve une part de dépendance locale sans supposer que chaque date est indépendante. Elle ne recrée pas des trajectoires complètes de collecte, de sélection et de réentraînement, et ne corrige pas toute recherche adaptative passée. Avec 61 origines et des régimes variables, elle reste descriptive. Des bornes positives pour plusieurs tailles de blocs ne constituent pas une preuve prospective ni une garantie de stationnarité.

## 10. Résultats du lot principal sur les mêmes 61 origines

Les valeurs sont lues dans [évaluation agrégée](results/historique.json). Les origines principales vont du **3 janvier 2022 au 15 octobre 2026** ; le diagnostic quotidien s’étend jusqu’au 30 octobre 2026 avec des labels mûrs au plus tard le 30 novembre.

| Prévision | QLIKE ↓ | Erreur absolue annualisée en points ↓ | R² MSE face à EWMA ↑ |
|---|---:|---:|---:|
| RV20 passé | 0,328264 | 4,420811 | 0,090284 |
| EWMA brute | 0,298214 | 4,647843 | 0,000000 |
| EWMA recalibrée | 0,321291 | 7,040572 | −1,306373 |
| GARCH, moyenne de vingt pas | 0,213294 | 4,584442 | −0,600337 |
| VIX retardé brut | 0,219226 | 5,035787 | 0,448546 |
| VIX recalibré | 0,203359 | 4,667055 | 0,473164 |
| Ridge H0 hybride | 0,244705 | 5,204858 | 0,161870 |
| Ridge H0+VIX hybride | 0,218662 | 4,878927 | 0,298631 |
| Ridge H0+part baissière hybride | 0,244964 | 5,239281 | 0,163292 |
| Ridge H1 hybride | 0,231940 | 5,227994 | 0,116818 |
| Ridge H1+VIX hybride | 0,216199 | 4,989586 | 0,218144 |
| Ridge H1+VIX directe | 0,201961 | 4,813429 | 0,400591 |
| OLS H1+VIX hybride | 0,209551 | 4,885507 | 0,215744 |
| Forêt H1+VIX hybride | 0,220248 | 4,407331 | 0,405121 |
| Boosting H1+VIX hybride | 0,234373 | 4,434933 | 0,336569 |

La plus petite QLIKE moyenne observée appartient au Ridge direct, mais son écart au VIX recalibré est minuscule comparé à son incertitude. La forêt fait mieux en erreur absolue annualisée que le Ridge direct ; VIX recalibré fait mieux en MSE que ce Ridge. GARCH améliore QLIKE face à EWMA mais dégrade la MSE. Ces différences sont des résultats substantiels, pas des détails à cacher derrière un classement unique.

### 10.1 Le contraste principal : ajouter VIX au même Ridge hybride

Le gain moyen est **+0,01574145**. L’audit retrouve 37 dates favorables et 24 défavorables, une médiane de +0,00958170, et l’intervalle blocs3 **[+0,00318742 ; +0,02836841]**. Les intervalles blocs2 et blocs6 restent positifs. Les moyennes annuelles sont favorables en 2022, 2023, 2024, 2025 et 2026 partielle.

Cela soutient l’utilité marginale du VIX **dans cette architecture et sur cet échantillon**. Le 13 mars 2025 et le 23 juillet 2024 restent des dates où l’ajout dégrade fortement la prévision. L’effet moyen quotidien vaut +0,014286 sur les 1 212 origines recouvrantes ; c’est une sensibilité descriptive cohérente, pas une nouvelle expérience indépendante.

### 10.2 GARCH face à EWMA : moyenne favorable, fréquence de victoire minoritaire

Le gain QLIKE moyen est **+0,08491942**, avec intervalle blocs3 **[+0,01213736 ; +0,16802691]**. Mais GARCH ne gagne que **29 dates sur 61** ; sa médiane de gain vaut **−0,00350152**. L’année 2023 est défavorable, contrairement aux autres moyennes annuelles observées.

GARCH évite donc certaines erreurs assez coûteuses pour améliorer la moyenne, tout en perdant légèrement plus souvent qu’il ne gagne. Cela explique pourquoi « meilleure moyenne » n’équivaut ni à « gagne presque toujours » ni à « domine sur chaque perte ».

### 10.3 Ridge direct face au VIX recalibré : avantage non établi

Le gain moyen est **+0,00139849**, mais la médiane est **−0,00087340**, avec 30 dates favorables et 31 défavorables. L’intervalle blocs3 est **[−0,01861615 ; +0,02152316]** ; ceux de blocs2 et blocs6 contiennent également zéro. Les années 2022, 2023 et 2026 sont défavorables ; 2025 porte un gain important.

L’audit de ce témoin fort a été ajouté après les résultats. Il permet de conclure que **la supériorité du Ridge direct sur VIX recalibré n’est pas établie**, malgré sa moyenne un peu plus faible. Il serait injustifié de promouvoir ce modèle comme gagnant confirmé.

### 10.4 Autres ablations et revers

L’ajout VIX à H0 améliore la moyenne QLIKE de +0,026043. L’ajout de downside20 seul à H0 a un effet de −0,000259. À downside déjà inclus, signed5 apporte +0,013024 sur la grille principale, mais seulement +0,002064 sur la grille dense : ce résultat secondaire dépend du support temporel.

L’hybride H1+VIX perd 0,014238 face à la version directe. EWMA recalibrée perd aussi face à EWMA brute. Un ancrage et une correction de niveau raisonnables ne garantissent pas une généralisation meilleure. Le ratio moyen prévu/réalisé du Ridge hybride avec VIX vaut 1,257299, indiquant une surestimation en moyenne même après smearing.

Le lot principal contient 24 fits de sélection, puis 45 fits ML et cinq calibrations GARCH pour les cinq années évaluées. Les facteurs de niveau sont des estimations scalaires supplémentaires, sans optimisation itérative. Le nombre de fits ne mesure pas le nombre de preuves indépendantes.

### 10.5 Stabilité annuelle et retrait d’une année à tour de rôle

L’écart apparié d’une origine est la perte de la référence moins celle de la variante. Une valeur positive est favorable à la variante. Le contraste principal ajoute le VIX au même Ridge hybride. Les deux autres colonnes sont des diagnostics secondaires : ajout de la mémoire signée après la part baissière, puis Ridge direct avec VIX face au VIX recalibré seul.

On note $n_y$ le nombre d’origines de l’année $y$ et $\bar d_y$ son gain moyen. Le gain en retirant l’année $k$ s’obtient sans recalculer les prévisions.

$$
\bar d_{-k}
= \frac{\displaystyle\sum_{y \ne k}n_y\,\bar d_y}
       {\displaystyle\sum_{y \ne k}n_y}.
$$

Cette pondération laisse le même poids à chaque origine conservée. Le retrait est effectué à tour de rôle pour chacune des cinq années. Cette sensibilité décrit des sous-échantillons du même pseudo-test et garde les paramètres d’origine.

| Année | Origines | VIX ajouté | Mémoire signée ajoutée | Ridge direct vs VIX recalibré |
|---|---:|---:|---:|---:|
| 2022 | 13 | +0,018498 | −0,003000 | −0,010378 |
| 2023 | 13 | +0,015724 | −0,017243 | −0,004086 |
| 2024 | 12 | +0,018775 | +0,010116 | +0,004326 |
| 2025 | 13 | +0,013379 | +0,071684 | +0,024757 |
| 2026 | 10 | +0,011612 | +0,000434 | −0,010041 |

| Année retirée | Origines restantes | VIX ajouté | Mémoire signée ajoutée | Ridge direct vs VIX recalibré |
|---|---:|---:|---:|---:|
| Aucune | 61 | +0,015741 | +0,013024 | +0,001398 |
| 2022 | 48 | +0,014995 | +0,017364 | +0,004588 |
| 2023 | 48 | +0,015746 | +0,021221 | +0,002884 |
| 2024 | 49 | +0,014999 | +0,013736 | +0,000681 |
| 2025 | 48 | +0,016381 | −0,002863 | −0,004928 |
| 2026 | 51 | +0,016551 | +0,015493 | +0,003642 |

Les cinq moyennes restantes sont positives pour le contraste principal. La mémoire signée passe de **+0,013024** à **−0,002863** lorsqu’on retire 2025. Le Ridge direct passe lui aussi à un écart négatif en retirant 2025, et l’intervalle descriptif de son écart traverse zéro sur l’ensemble des dates. Le tableau n’évalue ni la stabilité des coefficients ni une performance en temps réel.

### 10.6 Information, représentation et algorithme

Une corrélation mesure l’association entre deux colonnes prises seules. Pour décider si une entrée mérite sa place, la comparaison utile est celle du modèle sans cette entrée face au même modèle qui la reçoit, sur les mêmes dates d’évaluation. Sur les 1 200 lignes de développement, la corrélation de Pearson avec le logarithme de Y20 vaut **+0,646 pour VIX**, **+0,586 pour l’amplitude à 20 séances**, **+0,261 pour la part baissière** et **−0,311 pour la mémoire signée**. La part baissière corrèle donc positivement avec la cible, alors que son ajout au Ridge dégrade légèrement la perte future moyenne. Les amplitudes peuvent déjà capter une partie de l’information. La corrélation ne permet pas de trancher cette explication.

Le diagnostic par niveau de risque réutilise le seuil de l’expérience. Chaque année, on estime le 75ᵉ percentile de l’EWMA sur son apprentissage. Une origine est classée en stress lorsque son EWMA dépasse ce seuil. La classification utilise ainsi une mesure disponible à l’origine et aucun rendement de sa cible.

| Ajout au Ridge hybride | 46 dates hors stress | 15 dates en stress |
|---|---:|---:|
| VIX à H1 | +0,010101 | +0,033037 |
| Mémoire signée, part baissière déjà incluse | +0,022399 | −0,015724 |
| Part baissière à H0 | +0,001059 | −0,004302 |

Chaque nombre est une moyenne de différences de QLIKE sur les dates de sa colonne. Un gain positif favorise l’ajout. VIX améliore la moyenne dans les deux groupes. La mémoire signée est défavorable en stress, et son gain global dépend de 2025. Ces petits groupes descriptifs ne permettent pas d’établir une interaction statistique ni de construire un modèle qui active les variables selon le régime. [Archive, développement et diagnostic de régime](results/historique.json)

Pour examiner l’algorithme, on garde les mêmes entrées H1+VIX et la même correction multiplicative d’EWMA. La linéaire sans pénalité (OLS) obtient **0,209551** en QLIKE, devant Ridge **0,216199**, la forêt **0,220248** et le boosting **0,234373**. La forêt garde la meilleure MAE annualisée de ces quatre modèles, **4,407** points contre **4,886** pour OLS. Les rangs sont descriptifs et les réglages ont été sélectionnés avec H1 sans VIX. Ces résultats donnent une raison empirique de garder le modèle linéaire et le VIX recalibré comme témoins solides.

### 10.7 La grille de prévision change-t-elle le verdict ?

La grille principale réunit 61 prévisions espacées de vingt séances. Une seconde lecture reprend les mêmes modèles annuels et inclut les prévisions des séances intermédiaires. Elle compte 1 212 origines, jusqu’au 30 octobre 2026, contre le 15 octobre sur la grille principale. Deux cibles quotidiennes adjacentes partagent 19 rendements sur 20. Cette seconde lecture change le poids des épisodes et étend légèrement la fin de la fenêtre. Elle ne permet pas d’attribuer un déplacement de classement à un mécanisme unique. L’intervalle principal reste celui des 61 dates.

| Écart de QLIKE en faveur de la variante | 61 espacées | 1 212 quotidiennes |
|---|---:|---:|
| Ajout du VIX au Ridge hybride | +0,01574145 | +0,01428623 |
| Ajout de la mémoire signée après la part baissière | +0,013024 | +0,00206429 |
| Ridge direct face au VIX recalibré | +0,00139849 | −0,00414934 |

Le VIX recalibré obtient **0,203359** sur la grille principale et **0,241436** sur la grille quotidienne. Le Ridge direct obtient respectivement **0,201961** et **0,245585**. La comparaison entre modèles, au sein de chaque grille, montre une inversion de classement. Le témoin différencie deux questions. Le VIX apporte une information supplémentaire au modèle qui utilise les prix. La supériorité du Ridge direct sur le VIX recalibré seul reste à démontrer. La forêt garde le plus petit MAE annualisé quotidien (4,466 points). Le VIX recalibré a une QLIKE quotidienne plus faible (0,241436 contre 0,259119).

L’[export de la grille dense](results/grille_dense_historique.json) provient de l’évaluation historique après contrôle de SHA256, de la configuration source et de concordance exacte de toute la partie principale déjà publiée. L’export exclut les observations et prévisions par date ainsi que les traces de calibrations annuelles. Le notebook vérifie effectif, variantes, métriques finies et cohérence des contrastes. Avec le fichier d’évaluation exact sous droits locaux, `dense_evidence` permet de refaire le contrôle et l’extraction.

## 11. Extension H13 : le passé améliore-t-il un modèle déjà ancré sur VIX ?

Le résultat principal ne répond pas à la question réciproque. Ajouter VIX à un modèle historique peut aider sans que l’ajout d’un historique détaillé batte un VIX déjà recalibré. L’extension formule cette réciproque sur le **développement 2019–2021**, après consultation des résultats principaux ; elle ne sert pas à sélectionner un nouveau finaliste.

### 11.1 Reprise du noyau de mémoire, adaptation du problème

Le noyau [h13_memory.py](src/course_research/h13_memory.py) est extrait de la copie exécutée H13 du laboratoire personnel, avec attribution et empreinte source dans le fichier. Pour H dans {5,60}, il utilise une profondeur **252** et :

$$
b_{H,k}=\frac{2^{-k/H}}{\sum_{j=0}^{251}2^{-j/H}},
\quad R_{1,H,t}=\sum_{k=0}^{251}b_{H,k}r_{t-k},
\quad R_{2,H,t}=\sum_{k=0}^{251}b_{H,k}r_{t-k}^2.
$$

Puis :

$$
A_{H,t}=\log\!\left(\frac{\max(R_{2,H,t},10^{-12})}{\max(u_t,10^{-12})}\right),
\qquad S_{H,t}=\frac{R_{1,H,t}}{\sqrt{\max(u_t,10^{-12})}}.
$$

Les divisions rendent les variables sans dimension. Le plancher est fixé pour le domaine des logarithmes ; il ne change pas le signe de R1. Inverser tous les rendements conserve R2 et change le signe de R1. Un trou demeure dans les convolutions concernées ; la chauffe exige une histoire complète. Cinq et soixante sont deux demi-vies, et non deux longueurs de fenêtres.

Le modèle H13 historique avait six cellules Ridge/boosting et conservait aussi un socle OHLC multi-actifs. L’extension du cours conserve seulement le noyau et son organisation amplitudes→signes, avec une nouvelle ancre VIX et un indice unique. Elle ne reproduit ni tout H13 ni le modèle continu Guyon–Lekeufack.

### 11.2 V0, VA et VAS

V0 est VIX retardé, multiplié par le facteur QLIKE appris sur train. VA et VAS ajustent une correction du logarithme du ratio Y/v : VA utilise A5 et A60 ; VAS utilise ces deux amplitudes et S5/S60. Le Ridge applique une pénalité moyenne fixe de 1, donc α=n_train dans la convention de somme. Le smearing sur train est aussi le multiplicateur QLIKE optimal d’une forme v exp(g) déjà fixée.

Les trois variantes ont exactement les mêmes origines et le même train admissible à chaque année. La profondeur252 réduit les trains à 251, 503 puis 756 lignes, dont les labels finissent avant les gels de 2019, 2020 et 2021. Les 37 origines vont du 2 janvier 2019 au 9 novembre 2021 ; la dernière fin de label est le 8 décembre 2021. Douze fits composent le lot initial, dont six Ridge VA/VAS et les six fits des témoins Ridge/GARCH.

| Période | V0 recalibré | VA amplitudes | VAS amplitudes et signes | Gain V0−VAS |
|---|---:|---:|---:|---:|
| 2019 | 0,447323 | 0,431968 | 0,372772 | +0,074551 |
| 2020 | 1,489221 | 1,391143 | 1,264745 | +0,224477 |
| 2021 | 0,572914 | 0,524222 | 0,580098 | −0,007184 |
| 37 origines | 0,850733 | 0,796402 | 0,747805 | +0,102928 |

Le gain moyen se partage arithmétiquement en +0,054331 pour V0−VA et +0,048597 pour VA−VAS. Cette décomposition de pertes n’est pas une identification causale d’amplitudes et de signes indépendants. En 2021, ajouter les signes à VA coûte 0,055877. Les amplitudes améliorent la moyenne de chaque année de cet échantillon, mais trois années et un épisode de crise majeur ne suffisent pas à une adoption.

Les valeurs sont dans [export de développement dans results/historique.json](results/historique.json). Le protocole original et son compte rendu restent dans le tag d’archive. Les opérations financières du lot sont bornées à 2021. Le lecteur lit les fichiers bruts complets et les hache avant de conserver ce passé ; cela ne signifie pas que des observations ultérieures entrent dans les fits ou scores de l’extension.

## 12. H4 corrigé : une moyenne simple peut aussi perdre contre un composant

H4 combine en **variance**, à parts égales : EWMA brute, Ridge historique H1 du cours et GARCH. La formule est :

$$
f_t^{H4}=\frac{u_t+f_t^{Ridge}+f_t^{GARCH}}3.
$$

Elle n’apprend aucun poids. Pour trois prévisions positives, elle est positive et comprise entre leur minimum et leur maximum. Cette propriété ne prouve pas une perte inférieure à chaque composant : elle décrit un niveau, pas une cible inconnue.

### 12.1 Le défaut de l’ancien témoin

Le premier H4 de développement utilisait α=100, choisi sur les pertes de **toute la période 2019–2021**, pour prévoir ces mêmes années. Les coefficients de chaque fit utilisaient des labels passés, mais la sélection de l’hyperparamètre bénéficiait de pertes ultérieures par rapport aux origines de 2019 et 2020. Ce témoin était donc descriptif sur sa période de sélection, pas une procédure entièrement disponible historiquement.

Le défaut touche ce Ridge et sa combinaison H4, sans invalider V0/VA/VAS à pénalité moyenne fixe, ni le pseudo-test principal dont la sélection précède 2022. L’ancienne valeur est conservée pour traçabilité, pas remplacée silencieusement.

### 12.2 La correction archivée et son résultat

L’audit a réappris uniquement le Ridge H1 sur les mêmes lignes mûres, avec pénalité **moyenne fixe de 1** ; α vaut donc 251, 503 puis 756. Les prévisions EWMA et GARCH ont été reprises de l’extension. Trois fits supplémentaires, documentés dans [export de l’audit dans results/historique.json](results/historique.json), produisent :

| Période | Ridge corrigé | H4 corrigé | Ancien H4 | GARCH repris |
|---|---:|---:|---:|---:|
| 2019 | 0,475153 | 0,403537 | 0,388354 | 0,372104 |
| 2020 | 1,527964 | 1,813973 | 1,901155 | 1,976081 |
| 2021 | 0,347406 | 0,250647 | 0,257960 | 0,251537 |
| 37 origines | 0,807081 | 0,853642 | 0,881113 | 0,899819 |

La correction ne doit pas être jugée à son effet sur le score, mais à l’absence de sélection future de son hyperparamètre. Sa moyenne QLIKE améliore l’ancien H4, mais **H4 corrigé perd contre son Ridge corrigé** : 0,853642 contre 0,807081. Il reste aussi légèrement derrière V0 recalibré, 0,850733, sur les mêmes 37 origines. Il fait mieux que GARCH et EWMA en moyenne, mais pas mieux que tous ses composants. Il n’existe donc aucune raison de promouvoir la combinaison sur cette seule preuve.

La version corrigée est une intervention **postérieure à l’audit**, avec réglage constant et contrôles de maturité ; elle ne devient pas pour autant une expérience prospective préannoncée avant 2019. Elle montre surtout pourquoi une relecture doit vérifier hyperparamètres, entrées et période de sélection, au-delà de la seule date de fit.

Le H4 historique du laboratoire utilisait EWMA brute, Ridge H3 de base avec cinq entrées et GARCH figé avant 2022 ; le cours utilise un autre Ridge et un GARCH annuel. Le nom commun désigne une transposition de la moyenne, pas les mêmes experts numériques. H4b géométrique/harmonique et H5 à objectif QLIKE direct ne sont pas de nouveaux modèles exécutés dans le présent cours.

## 13. Actif, données, permissions et reproduction

| Source examinée | Ce qui est établi | Décision |
|---|---|---|
| FRED SP500, S&P DJI | Cours de clôture de l’indice de prix en points. FRED diffuse une fenêtre glissante de dix ans. | Conserver la capture de 2 512 séances du 1er décembre 2016 au 30 novembre 2026. Une nouvelle récupération ne garantit ni les mêmes dates ni les mêmes octets. |
| Cboe VIX et FRED VIXCLS | Deux diffuseurs du même indice. Les 2 512 clôtures alignées coïncidaient sur la capture. | Conserver les deux fichiers et le contrôle de rapprochement d’origine. |
| Tiingo EOD | Capture locale `20260926_history/SPY/eod.csv` : 8 472 dates du 29 janvier 1993 au 25 septembre 2026, avec cours, volume, splits et distributions. L’offre publique et les archives inspectées n’établissent pas l’accès au SPX officiel et aux cinq clôtures Cboe. La vérification de disponibilité par compte relève de l’API EOD autorisée. | SPY permettrait une étude de transfert. Il a ses cours, ses frais et ses distributions. Le traiter comme une nouvelle étude avec conventions explicites. |
| Accès universitaire ou licence directe | S&P DJI documente la licence d’indices. Cboe documente le flux d’indices. WRDS référence les données Cboe et des fichiers CRSP contenant le S&P 500. | Vérifier les droits de l’établissement, les séries, les fenêtres et la capacité à retrouver les trois fichiers d’origine. |

SPX est le symbole de l’indice de référence, en particulier pour les options Cboe. SP500 est l’identifiant de série choisi par FRED. SPY est un fonds coté, en dollars, qui cherche à répliquer le S&P 500. Avec SPX, prix et options se rapportent au même indice. Une clôture unique limite les variables disponibles : on ne peut pas reconstruire les hauts et bas depuis ce seul nombre. Avec SPY, l’OHLC et l’historique local sont plus riches. Les distributions et l’écart de suivi changent la cible de prix.

FRED §II et ses conditions API restreignent l’usage pour développer ou entraîner des logiciels et des systèmes de ML. L’avis de juin 2024 documente déjà la modification. Les mentions SP500 et la licence S&P DJI encadrent la reproduction. Cboe prévoit une demande d’autorisation pour les usages au-delà de sa licence standard. Tiingo §§1.6–1.7 distinguent la rétention, certains modèles internes en fonction du plan et les droits de diffusion. Un groupe et un enseignant doivent pouvoir utiliser l’archive dans le périmètre réellement accordé. Aucun contrat applicable confirmant cet usage pour **les trois fichiers exacts** n’a été retrouvé pendant cette revue. [Conditions FRED](https://fred.stlouisfed.org/legal/terms/) · [Avis FRED](https://fred.stlouisfed.org/news/2024/06/weve-updated-our-terms-of-use-action-requested) · [SP500](https://fred.stlouisfed.org/series/SP500) · [S&P DJI](https://www.spglobal.com/spdji/en/about-us/data-index-licensing/) · [Cboe](https://www.cboe.com/terms) · [Tiingo EOD](https://www.tiingo.com/documentation/end-of-day) · [Tiingo §§1.6–1.7](https://www.tiingo.com/tos/) · [Catalogue WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/cboe-chicago-board-options-exchange/)

### Contrat de lecture et reproduction

Le parcours par défaut ouvre [projet.ipynb](projet.ipynb), vérifie si la capture locale correspond aux trois SHA256 et affiche les résultats archivés sur les **vraies données**. Les figures et les diagnostics d’exploration historiques portent leur source. En mode recalcul, la sélection, les métriques et les diagnostics appariés viennent de l’exécution locale. Les diagnostics de développement H4/H13 restent signalés comme historiques.

L’[attestation des clés](results/cles_historiques.json) relie les originaux de `predictions_local.csv`, `evaluation.json` et `selection.json` aux SHA256 du [reçu historique](results/reproduction_historique.json). Elle contient des empreintes de deux listes ordonnées, les **1 212 origines quotidiennes** et les **61 principales**, avec pour chacune la date de fin de cible et l’indicateur de la grille principale dans la sérialisation. Les dates, effectifs, cinq coupures annuelles et maturités sont comparés exactement. L’attestation expose une seule chronologie pédagogique et aucune prévision individuelle.

**Première origine principale, le 3 janvier 2022.** Les cinq rendements récents commencent le 28 décembre 2021, les vingt le 6 décembre, et les soixante le 8 octobre. Pour former ce premier rendement de la fenêtre longue, il faut la clôture du 7 octobre. Le VIX vient du 31 décembre. La cible prend les rendements du 4 janvier au 1er février. L’ajustement annuel est coupé le 3 janvier et sa dernière cible mûre finit le 31 décembre. Ces dates décrivent des séances. Elles ne certifient pas les heures historiques de réception. Les valeurs de la ligne restent masquées par défaut. Le réglage `AFFICHER_VALEURS_LOCALES` s’utilise en recalcul si les droits couvrent aussi cet affichage.

Pour les comparaisons numériques, le contrôle fixe une tolérance relative de $10^{-8}$ et absolue de $10^{-12}$, ramenée à $10^{-14}$ pour MAE et RMSE sur l’échelle de variance quotidienne. Ces seuils sont bien inférieurs à la précision des résultats présentés et laissent une marge aux arrondis flottants. Les preuves historiques sous Conda/OpenBLAS étaient plus fortes et donnaient des octets identiques sur les prévisions et la sélection. Le lanceur actuel signale les divergences au lieu d’en déduire une reproduction. Sa ligne de commande retourne un code de sortie non nul si le calcul est terminé mais que la concordance reste incomplète. Quand l’attestation de clés manque, il indique que les clés restent sans preuve. Le contrôle courant compare les clés, les maturités et les résultats agrégés appariés. En reproduction intégrale, il sérialise aussi le CSV des prévisions selon le format d’origine et exige l’empreinte exacte. Cette garde porte sur chaque ligne et chaque colonne du CSV.

Le recalcul s’active avec une autorisation institutionnelle documentée. Le code consigne la déclaration et les empreintes, tandis que le titulaire de la licence établit les droits. Le reçu JSON local doit contenir `scope` égal à `historical_spx_educational_ml`, une `permission_reference` qui identifie l’autorisation écrite, et `sha256` égal au dictionnaire `provenance.frozen.raw` de [l’archive](results/historique.json). Le répertoire local contient `SP500.csv`, `VIX_History.csv` et `VIXCLS_crosscheck.csv`. Si l’établissement met la capture exacte à disposition par trois URL HTTPS stables et autorisées, une clé facultative `urls` associe chaque nom de fichier à son URL. `--acquerir` exige une destination explicite et valide le lot avant de l’installer.

```bash
python run.py
python -m pytest -o pythonpath=src -q
python run.py --recalculer --donnees data/raw --autorisation data/licencie/autorisation.json
```

Sous Apple Silicon, [environment.yml](environment.yml) consigne les builds numériques validés. Conda/OpenBLAS a retrouvé dans la vérification d’origine les prévisions et la sélection octet pour octet. Le reçu pip/Accelerate documente trois statuts d’échec SLSQP, 5, 4 et 5, sur les 1 530 rendements utilisés pour GARCH 2023. Même avec des versions NumPy et SciPy identiques, ce parcours échouait. Le code donne un mécanisme plausible à la frontière : une différence finie qui déplace un coefficient seul peut franchir la borne sur la somme des deux coefficients. L’objectif vaut alors l’infini et le gradient approché peut devenir inutilisable. Les statuts ne retracent pas tous les points sondés et ne démontrent pas que la bibliothèque est à elle seule la cause. La procédure historique conserve ses options. [Reçu du lot historique](results/reproduction_historique.json) · [SciPy, options SLSQP](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-slsqp.html)

Une paramétrisation possible pour une étude numérique distincte consiste à estimer la persistance $p=\alpha+\beta$ et la part $q$ attribuée au choc. On pose $\alpha=pq$ et $\beta=p(1-q)$ avec $p$ entre zéro et la borne historique et $q$ entre zéro et un. Les deux coefficients et leur somme restent admissibles par construction. À persistance nulle, la part $q$ est indéterminée. Le modèle et les contraintes peuvent être équivalents, tandis que le chemin du solveur et la solution numérique obtenue peuvent différer. Cette piste n’a pas été utilisée dans le devoir. L’empreinte du fichier historique `pipeline.py` diffère de celle du fichier courant après retrait de l’ancienne orchestration. Les corps de la sélection, du filtrage GARCH, des prévisions, du bootstrap et de l’évaluation ont été rapprochés avec la copie d’origine. La preuve historique sur les octets porte sur l’ancien environnement et les sorties archivées.

## 14. Ce que le laboratoire transmet au devoir

Les configurations du laboratoire partent de **19 ETF et 14 actions**. Le catalogue Tiingo élargi contient **48 instruments**. H3 admissible utilise **45 instruments** avec CEG, VRT et XLC hors de l’échantillon initial faute d’historique suffisant. Les données Tiingo étaient quotidiennes, en USD, avec ajustement des splits et convention de variation de prix. Le volet A2 avait déjà comparé Tradier observé et des conventions Massive split-only et rendement total. Le devoir se concentre sur le même indice que les options VIX, avec une date commune par observation et une profondeur moindre.

| Travail historique vérifié | Observation et portée utile |
|---|---|
| H3 | Le Ridge poolé utilisait Y20, une correction EWMA et de l’OHLC. Le gain du désaccord des estimateurs vaut environ 0,000073 avec un intervalle traversant zéro. Le cours conserve la cible et la mémoire historique. |
| H4 / H4b | Mélange fixe des trois experts à 0,216259 dans le laboratoire. Poids adaptatifs à 0,217093. Les versions géométrique et harmonique sont également derrière. Voir §12 pour le contrôle H4 du cours. |
| H5 | Entraînement direct sous QLIKE sur le panel de 45 actifs. Le Ridge de référence obtient 0,235333 et H5 0,236869 sur 59 origines. Gain Ridge−H5 de −0,001536 et cinq années défavorables. Le résultat motive un témoin fort et une comparaison à information égale pour toute adaptation SPX. |
| H7 | La régression sur composantes de variables historiques obtient 0,238191 contre 0,235333 pour Ridge. Cela interroge la compression des variables historiques. La courbe implicite ajouterait des observations différentes. |
| H10 | Écart GARCH moins GJR d’environ −0,000447, intervalle couvrant zéro. Le modèle GJR reste écarté ; une variable baissière se teste séparément. |
| H11 | Premier lot non résolu. H11-C distinct étaye à titre exploratoire l’ajustement annuel GARCH sur 46 dates, avec 20 actifs défavorables. |
| H13 / H16 / H18 | H13 soutient à titre exploratoire les signes après amplitudes, avec sept actifs défavorables et concentration en 2020. H16 contexte SPY non adopté. H18 sur SPY n’a pas donné de comparaison prédictive intégrale admissible. |

Sources lues dans le laboratoire canonique : `configs/universe_daily.json`, `configs/tiingo_history.json`, `configs/tiingo_research_extension.json`, `docs/PROJECT_STATE.md` et les rapports au sein de `research/volatilite/experiences`. [Dépôt historique du laboratoire](https://github.com/RynSi/quant-portfolio-management)

## 15. Courbe implicite : prochaine comparaison, sans résultat de marché

Les indices ciblent 9, 30, 93, 184 et 366 **jours calendaires**. La documentation Cboe place les premières valeurs publiées en janvier 2011 pour VIX9D, septembre 2009 pour VIX3M, janvier 2008 pour VIX6M et janvier 2007 pour VIX1Y. Les lancements effectifs sont postérieurs. Il faut relever les dates de marché, les versions rétrospectives, les trous du panel et les conditions de diffusion. Cboe a changé la sélection des strikes le 10 février 2025. Les contrats admissibles varient selon l’échéance. Les indices ne sont pas des contrats à terme VIX. [Cboe, méthodologie §§2 et 7](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Selected_SPX_Target_Expected_Volatility_Term_Indices.pdf) · [Note sur la sélection des strikes](https://cdn.cboe.com/resources/release_notes/2025/Modifications-to-the-Strike-Selection-in-Volatility-Index-Calculations.pdf)

On garde **prix + VIX** dans chaque Ridge. On compare ensuite trois représentations de la forme de la courbe. On retarde toutes les échéances d’une séance. Pour une maturité $T$, la colonne $L_T$ est le log de la variance implicite annualisée. La pente oppose la moyenne des trois maturités longues au 9 jours. La courbure mesure l’écart du 30 jours à l’interpolation entre 9 et 93 jours sur l’axe des jours calendaires.

$$
\begin{aligned}
L_T &= 2\log\!\left(\frac{\mathrm{IV}(T)}{100}\right),\\
S &= \frac{L_{93}+L_{184}+L_{366}}{3}-L_9,\\
K &= L_{30}-\left(\frac{3}{4}L_9+\frac{1}{4}L_{93}\right).
\end{aligned}
$$

Le Ridge principal compare les variables prix + VIX aux mêmes variables augmentées de $S$ et $K$. Les maturités brutes supplémentaires et la PCA tronquée sont des diagnostics préfixés, ainsi que le VIX recalibré seul. Dans la PCA, on soustrait $L_{30}$ à chaque autre maturité et on standardise ces différences sur le train. Les vecteurs propres de leur matrice de covariance sont les directions des scores. Les valeurs propres mesurent leur variance. Deux directions sont conservées et appliquées à l’évaluation avec le scaler et la PCA du train. Le VIX reste une entrée distincte. Un signe de composante est arbitraire. On compare les produits scalaires absolus entre directions exprimées dans les coordonnées standardisées de leurs années. Des valeurs propres voisines peuvent faire tourner les axes. Une rotation PCA complète, non blanchie, sans renormaliser les scores, conserverait la norme pénalisée du Ridge. La compression teste donc une véritable restriction, avec une géométrie de pénalité qui peut différer des facteurs manuels.

Le protocole utilise un Ridge direct à pénalité moyenne fixe de 0,05, identique pour les quatre cellules et fixé avant scores. La grille d’évaluation garde tous les rangs de séances avant de contrôler la présence de la courbe. Chaque année exige 250 labels mûrs dans le train et six dates valides en évaluation. Le nombre de dates admissibles doit atteindre 90 % de la grille mûre. Le bootstrap par blocs de trois utilise les origines conservées, avec possibilité d’un espacement supérieur si une date manque. Un soutien exploratoire demanderait un gain principal moyen et une borne basse positifs, quatre années positives sur cinq et une QLIKE sous celle du VIX recalibré. Les autres variantes ne remplacent pas le contraste principal après examen.

Plusieurs mesures supplémentaires ont des hypothèses propres. Le VVIX mesure la volatilité implicite du VIX à partir d’options sur le VIX. SKEW renseigne sur une autre dimension de distribution implicite. Une variation du VIX pourrait traduire la surprise du marché d’options. Une différence VIX carré moins variance historique reste une différence d’observables. Une prime de variance demande une espérance physique future et des horizons comparables. L’ouverture de ces comparaisons dépend d’une couverture et d’une question distinctes. [Indices de volatilité Cboe](https://www.cboe.com/tradable-products/vix/vix-historical-data/) · [Bekaert et Hoerova](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/The%20VIX%2C%20the%20variance%20premium%20and%20stock%20market%20volatility.pdf)

**Décision.** Aucun fichier historique autorisé contenant les cinq maturités n’a été reçu. La disponibilité réelle date par date reste inconnue. Le code de comparaison est préparé. Le lanceur `python run.py --courbe data/licencie/courbe.json` ne fonctionne qu’avec un nouveau fichier SPX et cinq maturités sous permission documentée et contrôles de calendrier. Les résultats de marché disponibles proviennent de l’expérience SPX/VIX d’origine.

## 16. Articles et conséquences sur le protocole

**Mémoire des prix.** Corsi propose d’expliquer la volatilité de demain par les mesures réalisées au jour, à la semaine et au mois. Cette régression HAR à trois coefficients résume un grand nombre de retards en trois blocs. L’article travaille notamment sur des transactions de futures S&P 500 et estime la volatilité intrajournalière par la méthode des deux échelles. Les fenêtres 5, 20 et 60 de notre projet suivent cette intuition, avec une autre cible et un autre observable, les carrés de rendements entre clôtures. Nous comparons donc ces fenêtres aux références RV20, EWMA et GARCH. La relation GARCH de Bollerslev précise pourquoi un choc peut persister tout en s’atténuant vers un niveau de long terme. Hansen et Lunde trouvent qu’un GARCH simple résiste à des variantes sur les changes, tandis que l’asymétrie aide sur IBM. La comparaison doit porter sur notre indice et notre horizon. [Corsi, §2.3 et §3.1](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf) · [Bollerslev, §2](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf) · [Hansen et Lunde, introduction](https://onlinelibrary.wiley.com/doi/10.1002/jae.800)

**Courbe implicite.** Chang, Hung, Wang et Yen examinent des options SPX d’OptionMetrics de 1998 à 2016 et calculent la variance réalisée à partir de rendements de cinq minutes. Leur fenêtre roulante de 2 000 séances compare notamment PC1 seule à PC1 + PC2, puis le niveau de variance implicite à 30 jours à ce même niveau augmenté de l’écart entre 60 et 30 jours. Dans le tableau 5, ces ajouts réduisent respectivement la MSE hors échantillon à un jour de 12,54 % et 6,54 % face à leurs témoins. Le gain de R² ajusté sur échantillon de l’approche PCA décroît de 4,77 points à un jour à 1,22 point à deux mois. Le résultat motive l’ajout parcimonieux d’une pente ou de facteurs appris, avec une nouvelle comparaison pour nos vingt séances et notre QLIKE. [Chang et al., §2, §3 et §5, tableaux 4–5](https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/78ef10d8-ae16-413b-a181-62dc356ff5f1/content)

Shi, Zhang, Xu et Zhao extraient une courbe d’options à la monnaie par inversion Black–Scholes et en résument la forme avec Nelson–Siegel. Leurs données SPX couvrent 2001 à 2016. Leur cible est un écart-type de rendements de clôture sur environ 21 séances. Les régressions présentent un apport du facteur de court terme après contrôle du VIX et de la volatilité historique. Leurs R² ajustés motivent une ablation et leur analyse des transactions omet les coûts. Les indices à maturités de Cboe permettent de définir une comparaison simple à partir de séries publiées. Pour l’exécuter, il faut établir leurs conventions et la couverture des dates communes. [Shi et al., « Data », équations 17–19 et tableaux 7a et 9a](https://eprints.gla.ac.uk/185293/1/185293.pdf)

**Ce que change l’algorithme.** Christensen, Siggaard et Veliyev utilisent 29 constituants du DJIA entre 2001 et 2017. Leur cible mensuelle moyenne 22 variances réalisées, estimées avec des données à cinq minutes. Dans leur comparaison à ce délai, la forêt a une MSE relative de 1,019 avec les entrées HAR seules, puis 0,604 avec les entrées enrichies, face au HAR de référence du tableau. Les variables changent donc la lecture du gain de l’algorithme. Avec dix indices entre 2000 et 2021, Branco, Rubesam et Zevallos observent surtout l’intérêt de nouvelles variables aux horizons journalier et hebdomadaire et aucune domination statistique générale du non-linéaire. Dans sa révision de 2026, Kilic compare HAR, ARFIMA, régimes et modèles ML sur le SPX et 40 actions. À délai 22, son modèle vise la volatilité d’une seule journée calculée en intrajournalier. ARFIMA ressort souvent à ce délai. Notre cible agrège vingt séances clôture à clôture. Les études motivent un témoin linéaire ou économétrique solide et une comparaison à information égale. [Christensen et al., §3–5 et tableaux 6–7](https://arxiv.org/html/2601.13014v1) · [Branco et al., résumé éditeur](https://www.sciencedirect.com/science/article/abs/pii/S0927539824000598) · [Kilic, §§3.1 et 5.1.1](https://www.federalreserve.gov/econres/feds/files/2025061r1pap.pdf)

**Forme de la courbe.** Un indice de volatilité implicite d’échéance $T$ donne en points de pourcentage une volatilité annualisée. On le divise par 100 avant de l’élever au carré pour obtenir une variance annualisée $v(T)$. Avec des échéances et une méthode comparables, l’additivité des variances cumulées donne la relation suivante.

$$
v_{\mathrm{fwd}}(T_1,T_2)
=
\frac{T_2\,v(T_2)-T_1\,v(T_1)}{T_2-T_1},
\qquad 0<T_1<T_2 .
$$

Le numérateur isole ce que la maturité longue contient entre les deux échéances. Une différence de volatilités ou un ratio décrit la forme de la courbe. Pour interpréter une pente en variance forward, il faut vérifier les horizons et la cohérence des valeurs avant d’utiliser la formule. La prime de variance demande aussi une espérance physique future à horizon comparable. La variance historique seule ne fournit pas cette espérance. [Mathématiques Cboe, §4(b)](https://cdn.cboe.com/resources/indices/governance/Cboe_Volatility_Index_Mathematics_Methodology.pdf) · [Bekaert et Hoerova, §1–2](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/The%20VIX%2C%20the%20variance%20premium%20and%20stock%20market%20volatility.pdf)

Pour comparer la courbe brute, les facteurs manuels et la PCA, on conserve le même calendrier, le même témoin VIX et la même famille de régression. Le centrage, la mise à l’échelle et les directions PCA s’ajustent sur le passé d’apprentissage. Les poids de chaque composante indiquent si elle ressemble à un niveau ou à une pente. Leur signe global est arbitraire. On compare donc les directions entre années après avoir aligné leurs signes. Une PCA complète sans blanchiment ni remise à l’échelle de ses scores produit, à l’arrondi près, le même Ridge que les entrées standardisées. La rotation conserve la norme des coefficients. Pour tester une compression, il faut supprimer des composantes selon une règle fixée avant les scores. La variance expliquée mesure la reconstruction des entrées. Le gain de prévision se mesure séparément. [Jolliffe et Cadima, §2](https://doi.org/10.1098/rsta.2015.0202)

**Limites des autres pistes.** Les noyaux de Guyon et Lekeufack séparent trajectoire signée et amplitude, ce qui motive les mémoires H13. Leur modèle dynamique vise aussi les smiles SPX et VIX. L’hypothèse rugueuse de Gatheral et al. repose sur un autre niveau d’observation. Cont et Das montrent par simulation qu’une trajectoire de volatilité instantanée lisse peut donner un estimateur apparemment rugueux. Nos clôtures quotidiennes ne permettent pas de départager ces mécanismes. Patton motive QLIKE lorsqu’un proxy du risque latent est conditionnellement non biaisé. Cette propriété ne transforme pas notre Y20 en mesure exacte de variance conditionnelle. [Guyon et Lekeufack, résumé éditeur](https://doi.org/10.1080/14697688.2023.2221281) · [Gatheral et al., §5](https://arxiv.org/pdf/1410.3394) · [Cont et Das, exemple 7](https://ora.ox.ac.uk/objects/uuid%3Aa3f9156d-b170-42f8-9585-94c84fcb8a35/files/r2f75r927h#page=30) · [Patton, propositions 3–4](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf)

### 16.1 Une comparaison contrôlée de l’objectif d’apprentissage

Le Ridge historique apprend les pentes avec une erreur quadratique sur le logarithme du ratio cible/prévision de référence. Il évalue ensuite sa prévision positive avec QLIKE. Puke et Schweikert alignent ces deux étapes dans un HAR additif sur des variances intrajournalières. Le tableau 2 donne une QLIKE plus faible pour 491 des 504 configurations à cinq minutes. Ces comparaisons réutilisent les mêmes séries et ne sont pas indépendantes. Les données, l’horizon et la forme des modèles diffèrent du devoir. Le H5 du laboratoire donne un contrepoint défavorable (§14). [Puke et Schweikert, algorithme 1, §§3.1 et 3.3, tableau 2](https://doi.org/10.1002/for.70114)

**Hypothèse.** Modifier la façon d’apprendre les pentes pourrait diminuer les erreurs les plus coûteuses en QLIKE à information et ancrage identiques. Une forme log-linéaire garantit une prévision positive. Pour les $n$ lignes mûres du train, on note $y_i>0$ la cible Y20, $b_i>0$ la prévision de référence déjà disponible à l’origine et $x_i$ les variables centrées et réduites sur le train. Le vecteur $\beta$ rassemble les pentes, $a$ est un intercept et $\lambda>0$ la pénalité des seules pentes.

$$
\begin{aligned}
f_i &= b_i\,\exp\!\left(a+x_i^\top\beta\right),\\
z_i(\beta) &= \log y_i-\log b_i-x_i^\top\beta .
\end{aligned}
$$

On substitue $f_i$ dans QLIKE, puis on retire les termes qui ne dépendent ni de $a$ ni de $\beta$. La moyenne des termes $y_i/f_i$ devient le premier terme ci-dessous. Le terme $a+\bar x^\top\beta$ vient de $\log f_i$.

$$
\begin{aligned}
A(\beta) &= \frac{1}{n}\sum_{i=1}^{n}\exp\!\left(z_i(\beta)\right),\\
J(a,\beta) &= A(\beta)\exp(-a)
              +a+\bar x^\top\beta+\frac{\lambda}{2}\lVert\beta\rVert^2,\\
\frac{\partial J}{\partial a} &= 1-A(\beta)\exp(-a).
\end{aligned}
$$

La dérivée s’annule en $a^\star=\log A(\beta)$. La dérivée seconde vaut $A(\beta)\exp(-a)>0$, donc cet intercept minimise bien $J$ pour les pentes fixées. Le même facteur $A(\beta)$ apparaît déjà lorsque le smearing corrige une forme ajustée à l’erreur quadratique. L’essai envisagé porte donc sur la **pente**. Il ne gagnerait aucun degré de liberté en ajoutant une seconde correction de niveau.

$$
\begin{aligned}
J_{\mathrm{profilé}}(\beta)
 &= \log A(\beta)+\bar x^\top\beta
    +\frac{\lambda}{2}\lVert\beta\rVert^2,\\
w_i(\beta)
 &= \frac{\exp(z_i(\beta))}{\displaystyle\sum_{j=1}^{n}\exp(z_j(\beta))},\\
\nabla J_{\mathrm{profilé}}(\beta)
 &= \bar x-\sum_{i=1}^{n} w_i(\beta)x_i+\lambda\beta,\\
\nabla^2 J_{\mathrm{profilé}}(\beta)
 &= \sum_{i=1}^{n}w_i(\beta)(x_i-\mu_w)(x_i-\mu_w)^\top+\lambda I,\\
\mu_w &= \sum_{i=1}^{n}w_i(\beta)x_i .
\end{aligned}
$$

Les poids $w_i$ augmentent pour les cibles grandes relativement à la prévision de leur forme courante. Le premier terme de la Hessienne est une covariance pondérée. Il est positif ou nul dans chaque direction. L’ajout de $\lambda I$ rend la courbure strictement positive et entraîne l’existence et l’unicité du minimiseur pour les pentes en dimension finie. Ce résultat porte sur l’objectif exact du train. Le code contrôle encore le succès du solveur L-BFGS-B, la finitude et la norme infinie du gradient. Il calcule la somme des exponentielles sur l’échelle logarithmique pour limiter les débordements.

**Contrôle effectué.** Pour un exemple algébrique où chaque $y_i$ est exactement trois fois $b_i$, la solution donne des pentes nulles et $a^\star=\log(3)$. Les autres contrôles rapprochent le gradient et la Hessienne des différences finies, vérifient la standardisation d’apprentissage, le changement d’échelle, la positivité et un exemple où la pente est utile. Ces cas ne contiennent aucun prix et ne reconstituent aucune performance de marché. [Noyau technique](src/course_research/qlike_ridge.py) · [Contrôles](tests/test_qlike_ridge.py)

**Comparaison de marché préparée au §26.4.** L’appelant reprend l’EWMA comme ancre afin de comparer le modèle QLIKE au Ridge hybride avec VIX réellement utilisé dans le devoir. La proposition antérieure d’ancrage VIX constitue une autre question. Les lignes mûres, les variables et l’échelle de pénalisation sont communes. Le résultat de marché est en attente d’une autorisation couvrant les nouveaux ajustements.

### 16.2 La répartition des mouvements sur vingt séances

**Question.** À amplitude quadratique passée donnée, un mois où quelques séances concentrent les mouvements annonce-t-il le même risque qu’un mois où les mouvements sont répartis ? Les fenêtres de 5, 20 et 60 séances captent déjà des différences de récence. La part baissière distingue le signe et la mémoire signée pondère la trajectoire. Il reste à tester si la répartition des valeurs absolues à l’intérieur de la fenêtre apporte quelque chose après ces contrôles.

**État des travaux.** La recherche dans les modules, configurations et rapports du devoir et du laboratoire a retrouvé les amplitudes au carré, les mémoires de signe, la part baissière, des diagnostics latents et des références à la quarticité. Elle n’a pas identifié cette comparaison de deux Ridge directs sur SPX avec le ratio ci-dessous. Le constat porte sur les fichiers inspectés.

| Lecture | Données, cible et témoin | Conséquence pour cette comparaison |
|---|---|---|
| [Ghysels, Santa-Clara et Valkanov, §§1.1, 1.3, 2.2 et tableau 3](https://rady.ucsd.edu/_files/faculty-research/valkanov/predicting-volatility.pdf) | Indice Dow Jones et actions américaines. Prédicteurs aux fréquences quotidienne et cinq minutes. Prévision de volatilité sur une à quatre semaines, comparaison en MSE face à un modèle ARFI de référence. | Les auteurs trouvent une information utile dans les valeurs absolues. Nous construisons un rapport entre moments sur des clôtures quotidiennes. L’article ne mesure pas ce rapport. |
| [Christensen, Siggaard et Veliyev, §§3, 5 et tableaux 6–7](https://arxiv.org/html/2601.13014v1) | Constituants du DJIA et variances journalières calculées avec des rendements à cinq minutes. L’horizon mensuel vise la moyenne de 22 variances. Les tableaux comparent les MSE relatives dans deux ensembles d’entrées. | L’intérêt des arbres change lorsque les variables changent. Ici, on maintient l’algorithme pour isoler l’apport de la variable. |
| [Kılıç, révision de septembre 2026, §§3.1–3.3](https://www.federalreserve.gov/econres/feds/files/2025061r1pap.pdf) | SPX et 40 actions. Volatilité quotidienne issue de données à cinq minutes. La cible à délai 22 est la volatilité d’une seule journée. Les témoins comprennent HAR et ARFIMA. | Y20 moyenne vingt séances clôture à clôture. Les classements empiriques de l’article ne répondent pas à la question du devoir. |
| [Patton et Zhang, 2026, introduction, §2 et §5](https://public.econ.duke.edu/~ap172/Patton_Zhang_BespokeRV_2026_JoE.pdf) | À partir de données intrajournalières sur 886 actions, leurs formes structurées d’estimation de la variance améliorent la prévision. Leur construction entièrement flexible prédit moins bien. | L’article justifie de donner un rôle économique précis à une seule variable. Notre ratio entre séances est fixe. Nous adaptons l’idée de construction de variable aux clôtures disponibles. |
| [Kambouroudis et al., §2.1 et §4, tableaux 2–4](https://onlinelibrary.wiley.com/doi/full/10.1002/fut.22241) | Sur dix indices, les variantes HAR avec volatilité implicite se distinguent. Pour le S&P 500 à un jour, l’effet de levier ajouté au HAR-IV dégrade leur comparaison tandis que la variation de la volatilité aide. | Les variables de signe et de dispersion ont des apports distincts. On conserve VIX comme témoin. La variance de la volatilité réalisée de l’article diffère de notre ratio. |
| [Bollerslev, Patton et Quaedvlieg, §§2.1–2.2, équation 5](https://public.econ.duke.edu/~get/browse/courses/pbc/Readings/BollerslevPattonQuaedvliegJoE2016.pdf) | Variance réalisée à partir de rendements intrajournaliers du S&P 500 et des actions du DJIA. HAR et HARQ, avec une quarticité calculée au cours de chaque séance. | Le ratio proposé mesure la répartition des amplitudes sur plusieurs séances. Les observations nécessaires à la quarticité intrajournalière de HARQ sont absentes. |

**Construction.** Les vingt rendements $r_{t-j}$ vont de la séance $t-19$ à la séance $t$. Ils sont exprimés en décimal. Pour calculer le rendement de $t-19$, il faut aussi la clôture de la séance précédente. En notant $x_j=|r_{t-j}|$, on compare la moyenne arithmétique des amplitudes à leur moyenne quadratique.

$$
\begin{aligned}
A_{20,t}
 &= \frac{\displaystyle \frac{1}{20}\sum_{j=0}^{19}x_j}
         {\displaystyle \sqrt{\frac{1}{20}\sum_{j=0}^{19}x_j^2}}\\[6pt]
 &= \frac{\displaystyle\sum_{j=0}^{19}x_j}
         {\displaystyle\sqrt{20\sum_{j=0}^{19}x_j^2}}.
\end{aligned}
$$

Lorsque le dénominateur est positif, la somme des produits croisés donne la première inégalité ci-dessous. Cauchy–Schwarz donne la seconde.

$$
\sum_{j=0}^{19}x_j^2
\,\leq\,
\left(\sum_{j=0}^{19}x_j\right)^2
\,\leq\,
20\sum_{j=0}^{19}x_j^2,
\qquad
\frac{1}{\sqrt{20}}\leq A_{20,t}\leq 1.
$$

Un seul mouvement non nul donne la borne basse. Vingt mouvements de même amplitude donnent la borne haute. Dans les deux cas, on peut obtenir la même somme des carrés. Le ratio est sans unité et un changement d’échelle commun aux rendements se simplifie entre le numérateur et le dénominateur. Il ignore l’ordre et le signe des mouvements à l’intérieur de la fenêtre. Un trou ou vingt zéros rendent la variable indisponible. `amplitude_shape` conserve le calendrier complet avant de construire la fenêtre. Si la variable rend une ligne historique inutilisable, le lot s’arrête avant estimation.

Pour interpréter le ratio, normaliser les amplitudes en parts $p_j=x_j/\sum_k x_k$. L’inverse de la concentration des parts s’écrit

$$
N_{\mathrm{eff}}
= \frac{1}{\displaystyle\sum_{j=0}^{19}p_j^2}
= \frac{\left(\displaystyle\sum_{j=0}^{19}x_j\right)^2}
       {\displaystyle\sum_{j=0}^{19}x_j^2}
=20A_{20,t}^{\,2}.
$$

Cette transformation est monotone. Le Ridge reçoit toujours $A_{20,t}$ comme seule nouvelle colonne. $N_{\mathrm{eff}}$ exprime combien de séances de même amplitude donneraient la même concentration. Si un choc isolé disparaît vite, sa prévision peut différer de celle d’une série de mouvements diffus de même somme quadratique. L’hypothèse opposée est plausible si un choc isolé marque un changement de régime durable. L’ordre, le signe et la récence restent du ressort des autres variables.

**Expérience fixée.** Le témoin est le Ridge direct avec les six entrées H1+VIX. Le modèle enrichi ajoute uniquement $A_{20,t}$. Les deux utilisent la standardisation du train, la cible logarithmique, la pénalité historique `alpha=100` et le même smearing. L’intérêt est d’attribuer l’écart à l’ajout de la variable sous cette procédure. Les coefficients changent parce que chaque modèle s’ajuste avec ses propres colonnes.

Le code vérifie avant le premier ajustement les 61 origines principales, les 1 212 origines quotidiennes et leurs fins de cible, les cinq coupures et les effectifs par rapport à l’attestation. Les deux modèles reçoivent le même tableau d’apprentissage par année. Le reçu historique n’atteste pas chaque clé d’apprentissage. Le nouveau lot produira donc ses propres empreintes d’apprentissage et ajustera de nouveau le témoin et le modèle enrichi sur ces lignes, soit **dix Ridge**. Le VIX recalibré est calculé par facteur scalaire sur le même train. Le lanceur vérifie d’abord que les preuves des **deux** grilles sont disponibles. Il ajuste ensuite les cinq Ridge témoins avec leur VIX recalibré scalaire. Leurs métriques doivent concorder avec les agrégats historiques selon les tolérances de reproduction **avant** le premier ajustement du Ridge enrichi. C’est une correction d’orchestration. La version précédente cherchait les métriques denses dans l’archive principale qui ne les exposait pas. Les fits, seuils et références du protocole restent les mêmes.

**Lecture des résultats.** L’écart principal est la QLIKE du Ridge témoin moins celle du Ridge enrichi sur les 61 origines. Une moyenne positive favorise l’ajout sur ces dates. L’intervalle descriptif circulaire réutilise la taille de bloc et la graine historiques. Un intervalle qui traverse zéro laisse le gain moyen incertain. Un changement de signe au retrait d’une année indique une dépendance à cette année. La MAE, la RMSE, le VIX recalibré et la grille quotidienne complètent la lecture. Ils ne remplacent pas le contraste principal. La période a déjà été inspectée.

**État du lot.** Les bornes, la causalité, l’absence de compression, l’égalité des lignes et l’ajustement des deux Ridge ont été contrôlés sur des cas algébriques. L’autorisation couvrant la nouvelle comparaison reste à établir. Il n’existe aucun score de marché de cette extension. Quand l’usage des trois fichiers est autorisé, préparer le reçu local avec `scope` égal à `spx_amplitude_shape_educational_ml`, la référence écrite dans `permission_reference` et les trois `sha256` originaux. Le reçu, les dates défavorables du nouveau lot et les résultats détaillés restent locaux. [Contrat des données](data/README.md)

```bash
mkdir -p results/runs
python run.py --amplitudes --donnees data/raw --autorisation data/licencie/amplitudes.json \
  > results/runs/amplitudes.json
```

## 17. Où regarder le code et préparer le rendu

| Fichier | Calcul / preuve |
|---|---|
| [run.py](run.py) et [evidence.py](src/course_research/evidence.py) | Contrats de fichiers, lecture des preuves, comparaison du recalcul, synthèse annuelle pondérée |
| [data.py](src/volatility_ml/data.py) | `load`, `make_panel`, `annual_folds`. Calendrier, rendements, entrées, cible et maturité |
| [models.py](src/volatility_ml/models.py) | `fit_log_model`, `forecast_log`, `fit_multiplier`, `qlike`, métriques |
| [garch.py](src/volatility_ml/garch.py) et [pipeline.py](src/volatility_ml/pipeline.py) | Estimation, filtrage, sélection 2019–2021, prévisions annuelles et écarts appariés |
| [licensed_data.py](src/course_research/licensed_data.py) et [curve.py](src/course_research/curve.py) | Contrat institutionnel de la courbe et préparation de la comparaison. Aucun résultat de marché nouveau |
| [qlike_ridge.py](src/course_research/qlike_ridge.py) | Estimation QLIKE log-linéaire régularisée. Noyau validé sur cas algébriques, hors du lot historique |
| [amplitude_shape.py](src/course_research/amplitude_shape.py) et [ses tests](tests/test_amplitude_shape.py) | Ratio d’amplitude, preuve d’appariement avant les fits, comparaison et sensibilité |
| [reporting.py](src/course_research/reporting.py) | Libellés de modèles et ordre de soustraction dans le notebook et le PDF |
| [development.py](src/course_research/development.py) et [ses tests](tests/test_development.py) | Recalcul optionnel des diagnostics du développement. Bloc de lignes mûres, autocorrélations, Ljung–Box, ARCH-LM, distribution et corrélations. Les tests comparent les calculs à des références algébriques et contrôlent la temporalité |
| [Tests](tests) | Conventions temporelles, positivité, références numériques, contrôles d’acquisition et des empreintes |
| [Résultats](results/historique.json) et [figures](results/figures/historiques) | Archives agrégées de la capture initiale. Les pages, notebooks et scripts antérieurs restent dans le tag |

Le PDF pédagogique du professeur `Course 6 Project`, 21 pages, fixe en pp. 5–6 l’oral de 8–10 minutes, 3–5 minutes de questions et dix diapositives maximum. Les pages 7–14 couvrent les étapes ML, les variables et l’évaluation ; la page 17 fixe le 6 décembre et le dépôt de rendu. Le PDF prévoit quatre à six étudiants, le fichier GitHub trois à quatre. Le groupe de quatre satisfait les deux. Les pages 19–21 demandent attribution, compréhension et participation. [Consignes GitHub du professeur](https://github.com/MohamedelfakirX/ai_in_finance_project/blob/master/PROJECT_GUIDELINES.md)

La remise demande un transfert par le groupe vers le [fork officiel](https://github.com/RynSi/sp500-volatility-ml). La copie de préparation fournit le notebook et le script principal, le cours, les tests, les résultats diffusables sous réserve des droits et les dix diapositives. Le groupe doit compléter la répartition des contributions et trancher le droit de diffuser les résultats dérivés avant un dépôt public.


**Vérification de la consolidation du commit 21a1e47.** Les tests de la version initiale ont été exécutés avant archivage. Les 48 contrôles actifs de la version consolidée ont réussi. Les six cellules de code du notebook ont été exécutées dans des noyaux propres, avec la capture reconnue localement et dans une copie sans les fichiers de marché. Les dix diapositives ont été rendues puis inspectées. Ces vérifications concernent le parcours d’archives et les contrats de code. Le recalcul financier n’a pas été relancé dans cette révision.


**Vérification de la consolidation du commit d361bae.** Les 54 tests ont réussi depuis une copie propre sans les CSV. Le parcours d’affichage du recalcul a été exercé avec une doublure issue des agrégats historiques.

**Vérification de la comparaison des amplitudes au commit 2008f0b.** Les 68 tests ont réussi depuis une copie sans les fichiers de marché. Un noyau Jupyter Conda a exécuté les 13 cellules de code de cette version en consultation, avec l’attestation de dates absente, puis avec une doublure du recalcul alimentée par les agrégats historiques. Le test d’estimation de la nouvelle comparaison ajuste réellement des Ridge sur un tableau algébrique. Le lanceur refuse le nouvel entraînement en l’absence du reçu. Les dix diapositives ont été rendues et inspectées. Aucun score de marché n’a été calculé pendant cette révision.

**Vérification du notebook avec ses sorties intégrées.** Dans une copie sans fichiers de marché, les seize cellules de code ont fonctionné en consultation normale, avec l’attestation de dates absente, puis avec une doublure alimentée par les agrégats historiques. Seules les sorties du parcours de consultation ont été conservées. Les onze graphiques sont intégrés au notebook et ont été inspectés. Le test de seuil ajuste réellement un arbre sur des nombres algébriques. Les 71 tests du dépôt couvrent notamment les nouvelles formules et gardes de développement. Le recalcul financier sur capture originale et l’affichage local des trajectoires n’ont pas été exécutés pour cette révision.

**Vérification du commit `372fe9c`.** L’extraction dense correspond à l’évaluation dont le SHA256 figure dans l’attestation. Les dix-sept cellules du cahier ont été exécutées en copie sans données de marché, avec l’attestation présente puis absente. La lecture des résultats de reproduction a également été exécutée avec une doublure issue de l’évaluation historique. Douze graphiques sont intégrés dans le fichier partagé. Les 75 tests vérifient notamment le raccord des deux grilles et le refus d’ajuster le modèle enrichi lorsque les références dérivent. Les ajustements réels de ce contrôle utilisent des tableaux algébriques. L’extension sur la capture de marché reste conditionnée à l’autorisation couvrant cet usage.

## 18. Suivre une prévision, du fichier à la perte

Cette lecture suit la première origine du pseudo-test, **le lundi 3 janvier 2022**. Les dates et les effectifs viennent de l’[attestation des clés historiques](results/cles_historiques.json). Les exemples numériques annoncés comme algébriques servent à refaire les calculs à la main. Les prix de l’indice et les prévisions individuelles restent dans la capture et les sorties locales autorisées.

### 18.1 Les entrées et les premières décisions

Pour cette étude, la question est l’amplitude des fluctuations à venir sur l’**indice de prix** S&P 500. Le VIX vient des options sur ce même sous-jacent. Appairer SPX et VIX permet de mesurer l’apport d’un indicateur d’options sur l’indice que l’on cherche à prévoir. L’expérience H13 du laboratoire utilisait notamment des actions et des barres OHLC. Transposer ses variables exige de repartir de ce que fournit réellement la nouvelle capture. Ici la clôture SPX fournit des rendements entre clôtures, dont la variation pendant la nuit. Elle ne contient ni plus haut ni plus bas de séance et ne sépare pas les mouvements nocturnes et intrajournaliers.

Le **1ᵉʳ décembre 2016** et le **30 novembre 2026** viennent de la couverture attestée des fichiers. Les dates de début et de fin ne témoignent pas d’une optimisation du score. Les premières séances servent à initialiser les états et les fenêtres. La validation 2019–2021 permet de choisir dans une petite grille avec plusieurs années et des environnements de marché différents. L’évaluation commence ensuite en 2022 et avance avec des réentraînements annuels. Ce choix donne cinq périodes d’évaluation pour un seul indice. Il ne rend ni 2019 ni la coupure annuelle optimales par construction.

| Objet reçu ou préparé | Contrôle d’entrée | Pourquoi ce contrôle intervient ici |
|---|---|---|
| Trois fichiers fournisseur | Empreintes SHA256, puis colonnes attendues et dates uniques dans l’ordre | Une série rediffusée ou révisée peut porter le même nom. L’empreinte identifie la capture. |
| Dates de clôture | Réindexation sur les séances XNYS, absence de trous SPX, pointage des écarts de VIX | Une position dans une fenêtre doit toujours désigner la même séance pour toutes les variables. |
| Valeurs | Prix et VIX connus strictement positifs, valeurs flottantes finies | Le rendement logarithmique exige des prix positifs. Les divisions et le log des variances exigent un dénominateur ou un argument positif. |
| Autorisation et configuration | Reçu local, périmètre d’usage et empreinte de la configuration | Ces preuves interviennent avant l’acquisition et avant la lecture des observations pour apprendre. |

L’horodatage de réception n’est pas contenu dans les dates de séance. Le VIX est donc décalé à la séance précédente. En revanche, la clôture SPX du 3 janvier entre dans les entrées de cette date, sous l’hypothèse explicite qu’on l’a observée. Le calendrier permet d’étudier ces conventions de prévision, sans attester une exécution réelle sur cette clôture.

### 18.2 Remonter une ligne à la main

Prenons trois clôtures **algébriques** 100, 110, 99 pour comprendre le log. Les rendements simples sont +10 % puis −10 %. Leur somme vaut zéro alors que le niveau final est de 99. Le rendement simple composé vaut

$$
(1+0{,}10)(1-0{,}10)-1=-0{,}01.
$$

Le logarithme conserve cette composition sous forme additive.

$$
\log\!\left(\frac{110}{100}\right)
+\log\!\left(\frac{99}{110}\right)
=\log\!\left(\frac{99}{100}\right).
$$

Le code produit ainsi des variations comparables lorsque le niveau de l’indice change sur dix ans. Les variations restent en décimal. Pour la cible, on élève **chaque** rendement au carré, puis on moyenne la fenêtre. Un rendement cumulé nul peut cacher de gros mouvements opposés. Dans un exemple de vingt rendements logarithmiques où deux valent +0,02 et −0,02 et les autres valent zéro, le rendement cumulé est nul et la cible vaut

$$
Y_{20}=\frac{0{,}02^2+(-0{,}02)^2}{20}
=0{,}00004.
$$

Vingt séances donnent une mesure du risque sur environ un mois ouvré. Une journée extrême pèse encore dans le carré, mais la cible regroupe plusieurs journées. Le code vise une **moyenne de carrés quotidiens**. Une somme serait vingt fois plus grande. Dans cet exemple algébrique, l’annualisation en volatilité donne $100\sqrt{252\times0{,}00004}\approx10{,}04$ points. Ni 252 ni 20 ne convertissent exactement trente jours calendaires de VIX en vingt séances américaines.

Pour la vraie origine, les arguments du calcul sont les suivants. Chaque date dans une fenêtre de rendements désigne le **point d’arrivée** d’un rendement. Le premier rendement d’une fenêtre de soixante séances commence avec la clôture précédente, le 7 octobre 2021.

| Colonne | Séances utilisées pour la ligne du 3 janvier 2022 | Opération et rôle dans cette ligne |
|---|---|---|
| `log_rv5` | Rendements du 28 décembre 2021 au 3 janvier 2022 | Moyenne des cinq carrés, puis log. Réagit vite à un gros mouvement récent. |
| `log_rv20` | Rendements du 6 décembre 2021 au 3 janvier 2022 | Moyenne des vingt carrés, puis log. Compare une mémoire du même ordre de grandeur que l’horizon prédit. |
| `log_rv60` | Rendements du 8 octobre 2021 au 3 janvier 2022 | Moyenne des soixante carrés, puis log. Un gros mouvement pèse moins que dans RV5. |
| `downside20` | Même fenêtre de vingt rendements | Somme des seuls carrés des baisses, divisée par la somme de tous les carrés. Sépare la part baissière du niveau déjà mesuré par RV20. |
| `signed5` | Même fenêtre de soixante rendements et état EWMA au 3 janvier | Moyenne signée, poids normalisés et divisés par deux tous les cinq retards. Division finale par la racine d’EWMA. Garde le sens et l’ordre des mouvements. |
| `log_vix_lag1` | Clôture VIX du 31 décembre 2021 | Division des points par 100, carré, division par 252 et log. L’entrée vient du marché des options plutôt que des seuls rendements SPX. |
| `y`, la réponse d’évaluation | Rendements du 4 janvier au 1ᵉʳ février 2022 | Moyenne des vingt carrés. Le code marque le 1ᵉʳ février comme fin de cible. Chaque rendement de cette fenêtre est postérieur à l’origine. |

Sans autorisation d’affichage de la capture, on peut vérifier ces dates, les formules et le parcours de code. Avec l’autorisation requise, la [cellule du notebook](projet.ipynb) recompose les six variables et Y20 à partir de tranches du panneau, puis compare le résultat au calcul vectorisé.

Les fenêtres de 5, 20 et 60 ont des rôles différents, mais elles partagent des observations. Cela borne l’interprétation du coefficient associé à l’une d’elles. Par exemple, un gros carré le 3 janvier augmente les trois moyennes à la fois. Une corrélation élevée avec Y20 n’implique pas que cette colonne apporte une information **en plus des deux autres**. Dans le protocole principal, les groupes sont éprouvés par retrait ou ajout de colonnes à modèle commun. La durée individuelle de chaque fenêtre est un choix fixe, non une découverte sur le pseudo-test.

**Pourquoi les diagnostics du développement précèdent l’apprentissage.** On observe si les carrés de rendements se ressemblent à des retards successifs. Une autocorrélation à cinq séances est la corrélation d’une série avec elle-même décalée de cinq séances. Ljung–Box agrège les autocorrélations des dix premiers retards, avec une correction d’effectif. Si $\widehat\rho_k$ est l’autocorrélation estimée au retard $k$, le code utilise

$$
Q_{\mathrm{LB}}=n(n+2)\sum_{k=1}^{10}\frac{\widehat\rho_k^{\,2}}{n-k}.
$$

ARCH-LM pose une question différente. Il retire la moyenne du développement aux rendements, puis régresse le carré des rendements recentrés $e_t^2=(r_t-\overline r)^2$ sur dix carrés passés. Les dix premiers points servent de retards plutôt que de cibles. Le code forme la statistique à partir des 1 190 réponses restantes.

$$
e_t^2=b_0+\sum_{j=1}^{10}b_je_{t-j}^2+\varepsilon_t,
\qquad
\mathrm{LM}=(1\,200-10)R^2.
$$

Le résultat archivé donne $R^2\simeq0{,}4338$ et $\mathrm{LM}\simeq516{,}26$. Il indique une forte dépendance des carrés dans cette régression auxiliaire sous les hypothèses asymptotiques du test. La dépendance observée motive des modèles de variance dynamique. Elle ne classe pas Ridge, GARCH, forêt ou VIX sur une période future. [Calcul et différences entre les diagnostics](src/course_research/development.py) · [Chiffres archivés](results/historique.json)

### 18.3 Décider quelles lignes peuvent apprendre et comment elles apprennent

La coupure 2022 est le **3 janvier** et la dernière fin de cible admise dans les **1 200 lignes** de son train est le **31 décembre 2021**. Tester seulement « origine avant 2022 » inclurait des origines de décembre dont une partie de Y20 appartient à janvier. La purge compare donc la **fin de cible** à la coupure stricte. Après le gel, les coefficients, les feuilles des arbres et les facteurs de niveau restent fixes pendant le bloc annuel. En revanche, un état de variance peut revenir à jour avec chaque nouveau rendement autorisé. À la coupure suivante, les données devenues mûres peuvent entrer dans l’apprentissage. La première date du pseudo-test n’est pas remise dans le train 2022.

On sélectionne les hyperparamètres en 2019–2021. Une cellule du notebook affiche ces scores de validation et le choix convenu, avant l’ajustement des années 2022–2026. Pour l’apprentissage de Ridge, les colonnes du train sont standardisées une par une. Par exemple, si un log de variance est égal à −8 et que le train lui donne une moyenne de −9 et un écart-type de 0,5, son entrée standardisée est $( -8-(-9))/0{,}5=2$. La ligne du 3 janvier peut recevoir ce calcul. Elle ne participe pas aux statistiques utilisées pour le faire.

- **Ridge direct** apprend le logarithme de la cible. **Ridge hybride** apprend le logarithme du ratio cible/EWMA. La correction est donc relative à un niveau de risque déjà calculé. Dans les deux cas, on limite les grands coefficients par la pénalité de Ridge. La même valeur de pénalité est conservée lorsque le VIX est ajouté. Des coefficients différents peuvent alors s’ajuster aux mêmes lignes, ce qui mesure l’utilité marginale du VIX sous une procédure commune.
- **OLS** apprend le même type de relation linéaire sans contraction Ridge. Ce témoin aide à distinguer le rôle de la pénalité et celui des entrées. Le code optimise une erreur quadratique d’apprentissage sur l’échelle logarithmique. Il classe les prévisions selon une **autre** fonction, la QLIKE, sur l’échelle de Y20. Voir §6.4 et §9.
- **RV20, EWMA et GARCH** utilisent les niveaux et les rendements passés avec des dynamiques différentes. RV20 garde vingt poids identiques. EWMA donne un poids décroissant aux carrés anciens. GARCH estime une réaction au choc et un niveau de long terme, puis moyenne ses vingt prévisions. Le VIX recalibré est un autre témoin fort. Il ajuste un unique multiplicateur sur des cibles mûres, avec l’objectif QLIKE dérivé au §6.3.

**Comment un arbre choisit son seuil.** L’arbre de démonstration reçoit quatre entrées algébriques $x=(0,1,2,3)$ et leurs quatre réponses $z=(0,0{,}2,0{,}8,1)$. Dans une feuille $B$, choisir une constante $c$ revient à minimiser $\sum_{i\in B}(z_i-c)^2$. En annulant la dérivée $2\sum_{i\in B}(c-z_i)$, on obtient la moyenne des réponses de la feuille. Une coupure est donc évaluée après avoir placé chaque branche à sa propre moyenne.

| Seuil testé | Réponses à gauche | Réponses à droite | Somme des carrés résiduels |
|---:|---|---|---:|
| 0,5 | 0 | 0,2 / 0,8 / 1 | 0,3467 |
| 1,5 | 0 / 0,2 | 0,8 / 1 | 0,0400 |
| 2,5 | 0 / 0,2 / 0,8 | 1 | 0,3467 |

Sans division, la prédiction est 0,5 et la perte totale vaut 0,68. La meilleure coupure, à 1,5, réduit cette perte de 0,64. À gauche, la moyenne de 0 et 0,2 est 0,1. À droite, la moyenne de 0,8 et 1 est 0,9. La même logique permet au modèle de découper une seconde variable dans une branche, donc de révéler une interaction. L’exemple isole le choix d’un seuil. Les seuils de marché des arbres historiques ne sont pas conservés dans le fichier d’évaluation agrégé.

**La forêt réelle** répète des divisions de ce type sur 150 échantillons tirés avec remise au sein du train, puis moyenne les sorties logarithmiques. Avec $n$ tirages dans $n$ lignes, le nombre moyen de lignes distinctes d’un bootstrap est $n[1-(1-1/n)^n]$, soit environ 63 % de $n$. Les tirages sont un mécanisme d’estimation de la forêt. Ils ne constituent pas une preuve d’indépendance des labels voisins. Le minimum de 50 observations par feuille a battu 20 en validation. Il empêche les feuilles de se spécialiser sur quelques lignes dont les cibles peuvent se recouvrir.

**Le boosting réel** construit ses divisions à partir de classes de valeurs et apprend des corrections successives aux résidus sur l’échelle logarithmique. Pour une feuille de résidus $e_i$, avec la régularisation L2 de feuille de coefficient 1 et des observations de poids un, la mise à jour constante minimise

$$
\frac12\sum_{i\in B}(e_i-v)^2+\frac12 v^2,
\qquad
v^*=\frac{\sum_{i\in B}e_i}{|B|+1}.
$$

La dérivée vaut $(|B|+1)v-\sum e_i$, d’où le dénominateur. Le pas de 0,05 limite l’amplitude ajoutée à chaque étape. Le code compare au plus trois ou sept feuilles par arbre, retient trois en validation, impose au moins 30 observations par feuille et fixe 120 étapes sans arrêt anticipé. La division de l’exemple pédagogique peut créer des feuilles de deux lignes. Ces feuilles sont admissibles pour la démonstration, tandis que les estimateurs réels suivent leurs seuils minimaux. [Code et réglages](src/volatility_ml/models.py) · [Forêt scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html) · [Boosting scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html)

### 18.4 Passer du résultat d’un modèle à un résultat de l’expérience

Pour un modèle hybride, le prédicteur apprend une correction log $\widehat g(X_t)$. La cellule multiplie $\exp(\widehat g(X_t))$ par EWMA et par le facteur de retransformation de train. Pour comprendre pourquoi le facteur peut changer la prévision, prenons deux résidus log **algébriques**, $\log 2$ et $-\log 2$. Leur moyenne sur l’échelle log vaut zéro. Une fois exponentiés, les deux nombres sont 2 et 0,5. Leur moyenne vaut 1,25. Ce facteur corrige le passage en niveau dans l’apprentissage sans garantir celui des crises futures.

Quand la cible du 3 janvier est mûre, chaque modèle reçoit **le même** $Y_t$ en évaluation. Pour une prévision algébrique à la moitié de la cible, le rapport $Y_t/f_t$ vaut 2 et la perte vaut $1-\log 2\approx0{,}307$. Pour une prévision au double de la cible, elle vaut $\log 2-\tfrac12\approx0{,}193$. QLIKE pénalise davantage cette sous-estimation que cette surestimation du même facteur. La différence de pertes du témoin et du modèle enrichi est calculée sur la même origine. Le nombre d’origines et la grille sont identiques pour les deux. Cette comparaison mesure une erreur statistique sur le risque. Elle ne s’exprime ni en points d’indice ni en profit.

| Question posée | Résultat observé ou état de la preuve |
|---|---|
| Le VIX ajoute-t-il quelque chose aux entrées du Ridge hybride ? | Gain QLIKE d’environ 0,01574 sur 61 origines et 0,01429 sur 1 212 origines. La première grille est principale. |
| Le Ridge direct bat-il le VIX seul recalibré ? | Avantage de 0,00140 sur la grille principale, avec intervalle traversant zéro. Écart de −0,00415 sur la grille quotidienne. Supériorité non établie. |
| La mémoire signée vaut-elle son coût d’interprétation ? | Gain descriptif d’environ 0,01302 sur la grille principale, de 0,00206 en quotidien et signe défavorable lorsqu’on retire 2025 de la première grille. |
| Les variables de signe aident-elles quand VIX est déjà inclus ? | H0+VIX moins H1+VIX en QLIKE vaut +0,00246 sur 61 origines et −0,00626 sur 1 212 origines. La comparaison change à la fois la part baissière et la mémoire signée. Elle compare leur apport conjoint, sans intervalle ni estimation d’un effet individuel. |
| La dernière révision a-t-elle produit un gain sur le marché ? | Elle a rétabli l’accès aux agrégats denses attestés et la comparaison de sensibilité. Elle a corrigé une référence dense manquante dans le lanceur A20. Aucun des scores du lot principal n’a changé. |
| La variable A20 mérite-t-elle une conclusion prédictive ? | La définition et la procédure d’appariement sont documentées au §16.2. Son gain futur reste à mesurer contre le Ridge direct et le VIX recalibré, sous autorisation dédiée. |
| Où est l’alpha ? | L’expérience prévoit le second moment des rendements. Un test d’alpha demanderait des rendements de positions exécutables, une référence de portefeuille, des coûts et un protocole prospectif propre. |

La littérature fournit des hypothèses et des contrepoints utiles. Patton et Sheppard obtiennent des asymétries avec des semivariances construites en intrajournalier. Nous testons une **part** de carrés baissiers sur des clôtures, dont l’apport est légèrement défavorable seul dans le lot principal. Engle et Gallo combinent rendements absolus, amplitudes haut–bas et variance intrajournalière. Cela illustre l’intérêt d’observables complémentaires, mais ni l’intervalle haut–bas ni la variance intrajournalière ne sont identifiables avec nos trois fichiers. Patton explique le rôle des pertes robustes sous des hypothèses sur le proxy de variance. Ce résultat motive QLIKE et les vérifications de sensibilité sans assimiler notre Y20 à une variance latente mesurée sans erreur. [Patton et Sheppard, équation 6 et §III](https://public.econ.duke.edu/~ap172/Patton_Sheppard_REStat_2015.pdf) · [Engle et Gallo](https://web-static.stern.nyu.edu/rengle/EngleGallo.pdf) · [Patton, définition de robustesse et propositions](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf)

### 18.5 Refaire l’expérience avec le notebook et le code Python

Le PDF de cours, p. 17, accepte **un notebook Jupyter ou des scripts Python**, et encourage fortement leur combinaison. La consigne sur GitHub indique les deux formats autorisés. Le [notebook](projet.ipynb) expose le déroulement et montre les tables et graphiques à l’endroit où ils prennent leur sens. Les fichiers `.py` portent les fonctions communes réutilisées par le terminal, le notebook et les tests. Une correction des règles de données, de maturité ou de projection se fait ainsi dans le fichier qui fait autorité pour tous les parcours. [Consignes GitHub, §6](https://github.com/MohamedelfakirX/ai_in_finance_project/blob/master/PROJECT_GUIDELINES.md#6-expected-deliverables)

| Étape du notebook | Appel effectif | Sortie remise à l’étape suivante |
|---|---|---|
| 1. Récupération et contrôle | `historical_prices` dans [run.py](run.py), qui appelle le lecteur [data.py](src/volatility_ml/data.py) | Clôtures SPX/VIX alignées, configuration exacte et audit de capture |
| 2. Transformation et construction | `make_panel` dans [data.py](src/volatility_ml/data.py) | Rendements, EWMA, variables, date de fin de cible, Y20 et masque du support commun |
| 3. Exploration du développement | `development_diagnostics` dans [development.py](src/course_research/development.py) | Distribution, corrélations, autocorrélations et tests du bloc antérieur |
| 6. Découpage et sélection des réglages | `annual_folds` dans [data.py](src/volatility_ml/data.py) et `historical_selection` dans [run.py](run.py) | Coupures, lignes mûres, scores de validation et réglages communs aux variantes |
| 7. Ajustement annuel | `predict_folds` dans [pipeline.py](src/volatility_ml/pipeline.py), estimateurs de [models.py](src/volatility_ml/models.py) et [garch.py](src/volatility_ml/garch.py) | Prévisions positives appariées, indicateur de grille principale, audit de calibration |
| 8. Évaluation et preuve | `historical_evaluation` dans [run.py](run.py) | Métriques, écarts appariés, statut de concordance des résultats et des clés |
| Extension séparée | `amplitude_comparison` dans [run.py](run.py) | Comparaison A20 seulement avec un reçu distinct et des références concordantes |

En **consultation**, les cellules lisent l’évaluation archivée et reproduisent sa présentation. Elles signalent quelle preuve manque si une attestation est indisponible. En **recalcul autorisé**, la première cellule de réglages désigne la capture et son reçu, puis les cellules suivantes effectuent chaque transformation, estimation et contrôle. Un téléchargement éventuel est une option d’acquisition contrôlée, avec les URL institutionnelles du reçu et une nouvelle destination. Des fichiers plus récents ou équivalents en apparence ne remplacent pas la capture attestée. Avec les droits requis, `AFFICHER_VALEURS_LOCALES` montre une ligne complète, les vingt carrés et des trajectoires. Une version destinée à être partagée garde l’affichage agrégé. [Contrat de données et commandes](data/README.md)

### 18.6 Transformer une prévision de risque en hypothèse économique

À la fin du test de prévision, chaque date possède une estimation du risque et, après vingt séances, une valeur réalisée permettant de calculer la QLIKE. La même estimation sert à répondre à une deuxième question, celle de la taille. Si une exposition à 100 % paraît trop risquée pour un budget de 10 %, quelle fraction choisir ? Deux prévisions différentes peuvent donner des poids différents, même si les deux positions restent longues. En cas de hausse, le poids plus élevé amplifie la hausse. En cas de baisse, il amplifie aussi la baisse. La décision porte sur **combien exposer**.

Le test exécuté au [§22](#22-contrôle-empirique-du-budget-de-risque-sur-spx) applique cette règle aux mouvements historiques du SPX et constate l’erreur à la cible. La prévision utilisée le 3 janvier 2022 est la même dans les deux exercices. La fenêtre observée pour le budget commence deux séances plus tard. Le [§20](#20-utilité-économique--de-y20-à-une-exposition-spy-contre-cash) ajoute les étapes nécessaires à une évaluation des rendements nets. L’objectif moyenne–variance et la raison pour laquelle il ne produit pas les poids du devoir sont expliqués au [§21.2](#212-allocation-contrôle-et-optimisation).

### 18.7 Vérification du cahier et limites de la reproduction

Avant l’ajout de l’application portefeuille, les 23 cellules de cette version du carnet avaient été exécutées en consultation, avec puis sans l’attestation de dates. Le chemin de recalcul avait aussi été exécuté de bout en bout avec trois CSV techniques temporaires construits hors dépôt. Les fonctions de lecture, de transformation, de test statistique, de sélection, de calibration GARCH, d’ajustement des modèles ML et de score avaient réellement fonctionné. Seuls les lecteurs des preuves historiques avaient reçu une attestation dédiée à ce cas de test. Ses résultats restent hors du notebook partagé. Le [§23](#23-audit-de-la-version-de-remise) donne le bilan du carnet actuel, avec ses 25 cellules et 14 graphiques, et les conditions de recalcul sur les données de marché.

## 19. Audit final et prochaine décision de recherche

### 19.1 Ce que le projet permet de défendre

| Élément audité | Ce que l’on peut conclure | Limite qui compte pour la suite |
|---|---|---|
| Distribution et disponibilité des données | Le cahier expose les résultats agrégés et permet une reproduction sur la capture exacte. Les dates, les colonnes, l’échelle et les empreintes des trois sources sont documentées. | L’accès de l’enseignant et l’usage de la capture se vérifient séparément. Les dates de séance n’attestent pas l’heure historique de réception. |
| Chronologie et appariement | Avant la sélection, le notebook et le lanceur rapprochent les deux empreintes d’origines et de maturités ainsi que les coupures et effectifs annuels. Avant le score, ils vérifient à nouveau les clés produites et l’égalité de Y20 et EWMA avec le panneau. Le lot A20 utilise le même contrôle. | Les clés publiées attestent les origines évaluées et les fins de cible. Pour l’apprentissage historique, l’attestation donne les coupures, fins maximales de cible et comptes par année. Elle ne contient pas l’empreinte de chaque ligne d’apprentissage. |
| Résultat central | Le VIX améliore le Ridge hybride sur les deux grilles. Le VIX recalibré est un témoin compétitif et le Ridge direct ne le domine pas de manière convaincante. | Les 61 dates espacées restent la grille principale. Les 1 212 origines quotidiennes ont des cibles recouvrantes. Les deux grilles appartiennent à une période déjà examinée. |
| Apport des variables et des modèles | Le signe et la part baissière ont un apport conjoint fragile après VIX. La forêt donne la meilleure erreur absolue annualisée, tandis que le classement QLIKE favorise davantage les références simples. | Changer l’estimateur, la cible et les entrées ensemble empêcherait d’attribuer l’écart. A20 réserve une comparaison à une seule colonne. |
| Utilité pour un portefeuille | L’amélioration porte sur la prévision de l’amplitude. Une règle de risque peut dimensionner une exposition longue sans prévision directionnelle. | Un résultat QLIKE ne donne ni rendement net, ni alpha. Comparer le contrôle de risque au §22 et le protocole de rentabilité au §20. |

Le détail du contrat est une identité de calendrier. L’empreinte combine, dans l’ordre, la date d’origine, la fin de Y20 et l’indicateur de présence dans la grille principale. Le test modifie une maturité en conservant exactement les mêmes effectifs. L’empreinte diverge et le lanceur s’arrête avant l’ajustement. Une seconde vérification déplace un indicateur principal entre deux dates en conservant le compte. L’évaluation s’arrête avant les pertes. Sans l’attestation, la consultation affiche les éléments disponibles et indique l’absence de preuve.

### 19.2 Sources qui peuvent changer une décision

| Lecture | Passage consulté et leçon pour ce devoir |
|---|---|
| [Bekaert, Xu et Ye, article mis en ligne le 16 novembre 2026](https://doi.org/10.1016/j.ijforecast.2026.09.002) et [code des auteurs](https://github.com/tiangeye/VolatilityForecast-IJFreplication) | Résumé, introduction et disponibilité des données de l’éditeur. Leur HAR logarithmique enrichi de variance implicite reste compétitif dans une vaste comparaison de modèles mensuels. Ils utilisent des variances réalisées intrajournalières. Le résultat renforce notre choix d’un témoin simple avec VIX. Leur dépôt fournit des pseudo-données de structure pour les séries restreintes, sans substitut aux observations financières du devoir. |
| [Patton et Zhang, 2026](https://public.econ.duke.edu/~ap172/Patton_Zhang_BespokeRV_2026_JoE.pdf) | Introduction, §2 et résultats hors échantillon. Ils structurent une mesure intrajournalière adaptée à un prédicteur et constatent qu’une construction entièrement flexible prédit mal dans leur échantillon. L’idée transférable est de construire une seule caractéristique ciblée et de la comparer à information commune. Leur résultat ne mesure pas A20. |
| [Ghysels, Santa-Clara et Valkanov](https://rady.ucsd.edu/_files/faculty-research/valkanov/predicting-volatility.pdf) | Résumé, §2.2 et tableau 3. Leur comparaison motive l’examen des amplitudes. L’avantage documenté de la puissance réalisée utilise des rendements à cinq minutes. Notre A20 compare deux moments de rendements quotidiens sur vingt séances. |
| [Christensen, Siggaard et Veliyev](https://arxiv.org/abs/2601.13014) et [Kılıç, révision de septembre 2026](https://www.federalreserve.gov/econres/feds/files/2025061r1pap.pdf) | Tableaux 6–7 du premier et §5.1.1, tableau 2 du second. Les arbres bénéficient d’informations enrichies dans le premier. Le second met en avant la dépendance du meilleur modèle à la cible et à l’horizon, avec ARFIMA au délai de 22 jours pour sa volatilité journalière. Ce sont des raisons de conserver des références explicites, pas de transférer leur classement à Y20. |
| [Patton, QLIKE et proxys](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) et [Diebold et Mariano, comparaison de prévisions](https://www.nber.org/system/files/working_papers/t0169/t0169.pdf) | Définition de robustesse et propositions de Patton, cadre de comparaison du différentiel de perte de Diebold–Mariano. La qualité du proxy et la dépendance temporelle sont deux questions distinctes. Elles motivent la QLIKE, les écarts appariés et le bootstrap par blocs déjà fixé. |
| [Bekaert et Hoerova](https://www.nber.org/papers/w18995) | Résumé et décomposition du VIX. Interpréter une prime de variance demande de distinguer risque sous les prix d’options et espérance physique future à horizon compatible. Soustraire la variance historique au VIX au carré ne suffit pas à identifier cette prime. |
| [Discussion Cross Validated](https://stats.stackexchange.com/questions/443159/what-is-combinatorial-purged-cross-validation-for-time-series-data) et [documentation scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) | La discussion rend visible le problème de recouvrement des labels. La documentation précise qu’un `gap` est une exclusion en nombre de lignes. Ici on vérifie directement la fin de Y20 et les séances attendues, ce qui résiste mieux aux trous qu’un décalage après filtrage. Ce forum sert à identifier un piège de mise en œuvre. |

### 19.3 Une seule comparaison pour A20

Le protocole A20 examine si la concentration des amplitudes ajoute de l’information au **Ridge direct H1+VIX**, avec le **VIX recalibré** comme témoin externe. Le chapitre 16.2 fixe la cible, la période et l’estimateur. Avec les droits requis, la comparaison passe par le seul chemin `--amplitudes`, qui vérifie la capture et les témoins avant les ajustements enrichis. Cette comparaison reste hors des résultats de la remise. Une courbe VIX, un modèle ARFIMA ou une variation du VIX posent d’autres questions. Les explorer sur les mêmes dates après un éventuel résultat faible d’A20 introduirait une nouvelle sélection sur le pseudo-test.

L’ordre de décision est fixé avant le calcul. Un gain moyen principal nul ou négatif écarte l’ajout dans ce lot. Un gain avec intervalle qui traverse zéro ou une inversion au retrait d’une année reste fragile. Un gain positif, stable dans ces diagnostics et compétitif face au VIX recalibré mérite au plus une validation sur des dates nouvelles. Le lot ne permet aucune conclusion de rentabilité. La grille quotidienne, la MAE et la RMSE servent à expliquer une éventuelle divergence.

La révision antérieure au volet économique a passé 78 tests, dont les régressions sur les clés. Ses 23 cellules ont été exécutées dans trois parcours. Le parcours de recalcul sur le jeu technique réussit le contrôle de calendrier et de concordance. Les résultats, données et configurations historiques figurent dans les mêmes archives. Le §20.7 décrit la vérification du notebook enrichi.

## 20. Utilité économique — de Y20 à une exposition SPY contre cash

### 20.1 La question qui change

Pour un gérant, le problème est de savoir si changer de prévision, en gardant la même règle de décision, améliore **l’utilité nette**. Une QLIKE plus faible peut venir de dates où les deux poids seraient pourtant tous deux plafonnés. Un modèle moins bon en moyenne statistique peut aussi alléger une position avant une perte coûteuse. Ces mécanismes demandent des prix d’exécution, des flux de cash et des frais.

| Approche et lectures contrôlées | Ce qu’on peut reprendre avec un seul ETF |
|---|---|
| [Moreira et Muir, §I.B, équations 1–2 et tableau IV](https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf) | Leur règle principale inverse la **variance** passée d’un facteur. Cela s’explique dans le cas moyenne–variance avec rendement attendu constant. Leur facteur d’échelle égalise le risque réalisé ex post. Notre cible de 10 % est fixée avant test et l’inverse de la **volatilité** sert directement à dimensionner le risque. |
| [Harvey et al., pp. 16–17 et Exhibit 5](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) | Sur leurs données américaines, le Sharpe net passe de 0,40 à 0,49 avec une EWMA de demi-vie 20 jours. Les comparaisons égalisent le risque ex post et leurs frais actions sont de 1 pb par notionnel. L’idée transposable est la règle en inverse de volatilité. Les coûts, la période et le rendement excédentaire des instruments diffèrent. |
| [Cederburg et al., §§4–6 et tableaux 1 et 5](https://www.lehigh.edu/~xuy219/research/COWY.pdf) | Les stratégies gérées battent leur équivalent non géré en Sharpe dans 53 cas sur 103. Les combinaisons estimées en temps réel ne confirment pas une domination systématique. Un alpha de régression ex post et une stratégie à paramètres réellement disponibles répondent à deux questions. |
| [Bongaerts, Kang et Van Dijk, équations 2–3 et tableaux 1–3](https://repub.eur.nl/pub/130215/Bongaerts-Kang-van-Dijk-Conditional-volatility-targeting-2020-FAJ.pdf) | Le dimensionnement conditionnel aux régimes extrêmes peut réduire la rotation dans leur estimation. Leurs seuils et leur risque de référence sont récursifs, leurs instruments incluent des futures, et l’effet varie selon les marchés. Ici, les régimes restent des diagnostics du même test. |
| [Fleming, Kirby et Ostdiek, §I.A et §§II–IV](https://www.ruf.rice.edu/~jfleming/pub/jf0102.pdf) | Leur allocation sur trois futures donne un exemple de comparaison à même objectif avec coûts proportionnels. Ici, un ETF et le cash permettent d’isoler l’effet du dimensionnement avec un comparateur fixe. |
| [Markowitz, pp. 77–83](https://www.ressources-actuarielles.net/EXT/ISFA/1226.nsf/0/697ca5ddd6c6615fc125711c003ebf52/%24FILE/Markowitz_1952.pdf) et [Engle et Colacito, introduction et §2](https://www.stern.nyu.edu/rengle/EngleColacito.pdf) | Plusieurs actifs risqués demanderaient des prévisions de covariance et une décision d’allocation identifiée. Avec un seul actif risqué et un cash déterministe sur l’intervalle, la variance devient celle de l’actif multipliée par le carré de son poids. Le minimum de variance libre serait tout en cash. |
| [Maillard, Roncalli et Teïletche, résumé et §2](https://ssrn.com/abstract=1271972) et [Ledoit et Wolf, résumé et introduction](https://arxiv.org/abs/1207.5322) | La contribution d’un actif à la variance est son poids multiplié par son risque marginal. Le cash proche du sans-risque ne peut partager également le risque avec SPY. La régularisation des covariances a un intérêt lorsque la dimension augmente. Elle ne résout aucun défaut du test mono-actif. |
| [Frazzini, Israel et Moskowitz, §II.B et tableau III](https://pages.stern.nyu.edu/~afrazzin/pdf/Trading%20Cost%20of%20Asset%20Pricing%20Anomalies%20-%20Frazzini%2C%20Israel%20and%20Moskowitz.pdf) | Une estimation du coût de capacité requiert des tailles et prix d’ordres, des prix d’arrivée et des exécutions. Nos frais proportionnels sont un scénario borné. À 100 M€, les coûts réels pourraient différer via l’impact et le spread. |
| [Politiques de portefeuille pour futures, prépublication arXiv de juillet 2026](https://arxiv.org/abs/2607.00475) | Le résumé compare des modèles profonds sur seize futures liquides avec des références simples et souligne le rôle de la rotation après coûts. Aucun de ces résultats ne se transpose aux données SPX–SPY du devoir. |

Le [forum Cross Validated](https://stats.stackexchange.com/questions/443159/what-is-combinatorial-purged-cross-validation-for-time-series-data) a servi à confronter le recouvrement et le décalage. Le calendrier du projet se base sur les fins de cible réelles. Un découpage générique avec un nombre de lignes écartées ne remplace pas ce contrôle lorsque des séances manquent.

### 20.2 Périmètre et décisions figées

Le signal porte sur le SPX. Le rendement économique provient de **SPY en USD**, avec une convention de rendement total entre ouvertures et un cash USD commun. Le fonds vise le rendement prix et dividendes de l’indice avant ses frais. Le ratio brut d’un indice de prix ne peut donc pas servir à valoriser un achat de parts. La poche cash utilise un facteur observé ou un proxy déclaré, par exemple un facteur SOFR composé en ACT/360, réconcilié au calendrier monétaire. SOFR représente un taux garanti de financement et ne suppose pas ce que rémunère un courtier. Les frais du fonds incorporés dans la série ETF ne sont pas soustraits de nouveau. [Fiche State Street](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [Méthode NY Fed](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates)

Après la clôture de l’origine, l’entrée simulée est à l’ouverture de la **deuxième** séance suivante. Ce délai réduit la dépendance à un horodatage de réception non observé. Il reste une convention rétrospective. On conserve une détention de vingt séances, de l’ouverture $t+2$ à l’ouverture $t+22$. La cible statistique porte sur les rendements de clôture à clôture de $t+1$ à $t+20$. L’intervalle économique est donc décalé par rapport à Y20 et le rendement ETF n’est jamais utilisé comme cible du modèle SPX. Chaque intervalle n’est détenu qu’une fois. L’ouverture finale liquide SPY contre cash, frais inclus.

Les 61 origines aboutissent à une première entrée le **5 janvier 2022** et à une dernière liquidation le **16 novembre 2026**. Le témoin fixe utilise 252 rendements SPY entre ouvertures qui se terminent au plus tard à l’ouverture de la première origine. Le préfixe requis débute le **4 janvier 2021**. Le témoin calcule un poids une seule fois et le remet à ce niveau aux mêmes dates que les règles dynamiques. Le buy-and-hold achète au début, conserve et liquide à la fin. Les autres règles appliquent le budget annuel de 10 % aux prévisions RV20, EWMA, GARCH, VIX recalibré, Ridge hybride avec et sans VIX et Ridge direct avec VIX. Le contraste principal compare **Ridge direct avec VIX au VIX recalibré**. Le contraste hybride avec et sans VIX isole le changement d’entrée comme dans le lot statistique.

Le budget, le plafond 100 %, le coût de 5 pb par notionnel changé et l’aversion au risque 3 sont des hypothèses fixées avant une lecture des rendements économiques. Les sensibilités changent une hypothèse à la fois. Budgets de 8 % et 12 %, coûts de 0 et 10 pb, plafond de 75 %, aversions 1 et 5, fréquence de dix séances sur les origines quotidiennes attestées et bornes économiques identiques. La comparaison reste longue, financée en cash, avec une seule poche risquée. Aucun coût d’emprunt n’intervient. [Configuration](configs/portfolio.json)

### 20.3 De la prévision au portefeuille autofinancé

Si le modèle prédit une moyenne quotidienne de carrés $\widehat{Y}_t$, l’indicateur de risque annualisé est $\sqrt{252\widehat Y_t}$. Cette racine donne une échelle comparable au budget annuel. Elle ne calcule pas la variance exacte d’un rendement cumulé SPY avec des autocovariances. Avec $0\le w_t\le 1$, la règle calcule

$$
w_t=\min\!\left\{1,\frac{\sigma^\star}{\sqrt{252\,\widehat Y_t}}\right\}.
$$

Quand la prévision double sur l’échelle de l’écart-type, le poids non plafonné est divisé par deux. Si le risque prévu tombe sous la cible, le plafond empêche l’usage de levier. Entre deux ordres, la poche SPY et le cash croissent séparément, ce qui fait dériver le poids.

Au moment de la transaction, $V^-$ est la richesse avant frais, $A^-$ la poche SPY et $\kappa$ le coût par unité négociée. Le signe $s$ est celui de l’écart entre le montant cible avant frais et la poche existante. Pour atteindre le poids **après** paiement des frais, l’équation se résout ainsi.

$$
\begin{aligned}
s&=\operatorname{sign}(wV^- - A^-),\\[3pt]
\Delta&=\frac{wV^- - A^-}{1+s\kappa w},\\[3pt]
V^+&=V^--\kappa|\Delta|,\\[3pt]
A^+&=wV^+,\qquad C^+=(1-w)V^+.
\end{aligned}
$$

Le terme $\Delta$ est l’achat signé. Il est négatif pour une vente. Le rendement total brut de SPY multiplie $A^+$ et le facteur cash brut multiplie $C^+$. Les frais de la liquidation finale sont portés sur le dernier intervalle. Le rendement net d’une ligne divise la richesse finale par la richesse avant transaction à l’ouverture de cette ligne, puis retire 1.

**Illustration à 100 M€ équivalent à change constant.** Si le poids déjà détenu vaut 40 % et la nouvelle cible 60 %, à 5 pb on obtient un achat de 19 994 002 € environ et **9 997 € de frais**, soit approximativement 1 pb du capital. C’est une substitution algébrique, avec richesse 100 M€ et $\Delta=20\,000\,000/(1+0{,}0005\times0{,}60)$. L’illustration ne suppose ni un coût observé pour une telle taille ni un résultat de change. Les écarts réels en euros exigeraient la convention FX.

### 20.4 Évaluation, robustesse et décision

Le moteur part d’une richesse 1. Il calcule le rendement total, le rendement géométrique annualisé, la volatilité, le Sharpe en excès du cash, le Sortino face à zéro excès, le drawdown sur marques d’ouverture, le ratio Calmar, la VaR et ES historiques à 5 % sur un intervalle, les frais en fraction du capital initial, la rotation annualisée, le nombre de trades et l’exposition moyenne. L’erreur de budget mesure l’écart absolu entre la volatilité annualisée observée et 10 %. Les queues restent empiriques et les frais ne mesurent aucun impact observé.

Pour les rendements nets quotidiens $R_t$, l’équivalent certain **arithmétique** annualisé est

$$
\mathrm{CE}_A(\gamma)=252\!\left(\overline{R}-\frac{\gamma}{2}s_R^2\right).
$$

On multiplie la moyenne et la variance quotidiennes par 252 comme convention descriptive. Une variance de portefeuille annuel avec dépendances temporelles requerrait un calcul différent. Les différences de CE sont exprimées aussi en points de base annuels. Une estimation de la disposition à payer égale à cette différence vaut uniquement sous l’approximation d’un coût fixe qui déplace la moyenne sans modifier le risque. Les différences de richesse nette peuvent être traduites en euros équivalents à change constant.

Les 2 000 tirages de blocs circulaires de vingt séances rééchantillonnent les **mêmes** dates pour les deux stratégies et recalculent leur CE. Ils gardent les rendements nets déjà obtenus et ne créent pas de frais de rééquilibrage aux frontières des blocs recombinés. L’intervalle est descriptif et conditionnel à cet historique déjà inspecté. Les années retirées, les diagnostics haussier/baissier ex post et les régimes définis avant l’origine aident à voir la concentration des résultats. Les régimes ne choisissent pas les dates de l’expérience. Le test appelle une CE favorable et stable contre le VIX recalibré, sans dégradation importante du contrôle de risque ni dépendance à un niveau de coûts particulier, avant d’envisager une validation future.

### 20.5 Audit des entrées avant l’exécution

Le tableau décrit le contrôle du 4 décembre. Le raccordement local et les deux tests de marché ont été terminés le 5 décembre. Leur portée et les limites de diffusion figurent au §25.

| Gravité | Contrôle indépendant | Décision au 4 décembre |
|---|---|---|
| Bloquante pour un score économique | Les dates et l’empreinte des prévisions archivées concordent. Au contrôle du 4 décembre, Tiingo a retourné les 36 séances absentes de la copie locale. Le proxy cash USD a été apparié. | Aucune performance de marché publiée. Les conditions du compte et les droits couvrant ce nouvel usage des prévisions et des prix restent à confirmer. Voir §21.3. |
| Importante pour la mise en œuvre | Les OHLC ajustés des splits, les distributions et le rendement total sont des objets distincts. La dernière souscription a une documentation d’usage interne. Les conditions Tiingo actuelles encadrent rétention, backtests et partage. | Consulter la licence applicable plutôt que réutiliser par défaut ce snapshot. Aucun historique de prix ni trajectoire reconstituable dans ce dépôt public. [Tiingo, §§1.6–1.7](https://www.tiingo.com/tos/) |
| Importante pour l’interprétation | L’heure de réception de la clôture n’est pas observée. Le coût d’ouverture dépendra de la taille et la réalisation du budget n’est pas garantie, même avec une QLIKE meilleure. | Conserver le délai, les coûts en scénarios et les plafonds. Une preuve prospective et un modèle de coût sont nécessaires avant une décision de trading. |

Le notebook et le terminal appellent tous deux le même service dans [run.py](run.py). [portfolio_input.py](src/course_research/portfolio_input.py) contrôle le manifeste, les empreintes, les types et les séances. [portfolio.py](src/course_research/portfolio.py) applique les règles SPY–cash, comptabilise les flux, calcule les métriques et les sensibilités. Le lot multi-actifs réutilise le calendrier et la mesure d’équivalent certain dans son [moteur d’allocation propre](src/course_research/multi_asset.py). Les [tests techniques](tests/test_portfolio.py) vérifient l’autofinancement, la dérive, les coûts, la concordance sur le support et le refus lorsque les entrées sont incomplètes. Les deux backtests ont été exécutés localement le 5 décembre. Le même notebook explique la méthode en consultation et affiche les agrégats calculés en reproduction locale.

### 20.6 Bilan des corrections et lecture pour la gestion

| Question | Avant cette révision | Après cette révision |
|---|---|---|
| Quelles dates peuvent servir à l’apprentissage ? | Les métriques et les prévisions pouvaient être rapprochées en fin de calcul. | Les deux parcours contrôlent les clés, les maturités et les coupures attestées avant les fits, puis les clés et cibles des sorties avant les pertes. Un même nombre de lignes ne suffit plus. |
| Comment mesurer l’apport du VIX ? | Les comparaisons agrégées existaient. | La lecture du notebook relie les pertes au même modèle avec et sans VIX, affiche les deux grilles et distingue le contraste principal des diagnostics sur la mémoire signée et le Ridge direct. Les valeurs historiques sont conservées. |
| La meilleure perte donne-t-elle une meilleure allocation ? | La comparaison s’arrêtait à la qualité de prévision. | Le score économique est défini hors échantillon, net de frais et sur support commun. Le moteur, le calendrier d’exécution et la mesure d’équivalent certain sont vérifiables. Les entrées ont été réunies dans le lot privé du 5 décembre. |

Le VIX apporte de l’information à notre prévision de variance au sens de la QLIKE, dans l’échantillon et contre le Ridge correspondant. Cette perte ne dépend ni du signe du rendement de SPY, ni des frais générés par les variations de poids. Réduire l’exposition avant une période agitée peut éviter des pertes, limiter la participation à un rebond ou accroître la rotation. La covariance entre l’exposition choisie et les futurs rendements, ainsi que l’écart de risque entre les stratégies, deviennent déterminants pour l’équivalent certain. Les backtests locaux mesurent le dimensionnement et la performance nette à frais fixés. Le résultat de prévision et les résultats de gestion répondent à deux questions. L’écart d’équivalent certain face au VIX recalibré est incertain dans les deux lots.

Le registre des extensions conserve la préparation, la clôture du 5 décembre et les droits établis pour chaque usage. [Archives de recherche](CONTINUATION.md)

### 20.7 Réconciliation notebook et commande

Ces constats décrivent le contrôle technique qui a précédé l’exécution du 5 décembre. Le passage des 27 cellules et la reproduction complète de référence sont documentés au §26.1.

| Parcours contrôlé dans une copie propre | Preuve et portée |
|---|---|
| Consultation du notebook | Exécution locale des 24 cellules Python. Le fichier partagé contient 13 sorties graphiques, dont un calendrier. Les fonctions de recalcul sont bloquées par le contrôle pour détecter un appel accidentel. |
| Consultation sans attestation des dates | Le notebook affiche l’indisponibilité des preuves et omet le graphique qui en dépend. Il conserve 12 graphiques, sans entraîner de modèle. |
| Portefeuille dans Jupyter et en ligne de commande | Dans un cas algébrique temporaire, les deux parcours ont utilisé les mêmes fichiers et la même configuration du cas. Les empreintes, les bornes, les effectifs et tous les agrégats JSON ont été comparés à l’identique, sans tolérance, car l’environnement et le moteur sont communs. Les lecteurs des attestations sont doublés. Les contrôles de fichiers, les calculs des allocations et les flux ont réellement fonctionné. Le test du dépôt vérifie aussi que le tableau affiché correspond aux agrégats arrondis par le notebook. |
| Manifeste économique absent | Le lanceur quitte avec le code 2 et sans score. Le notebook partagé explique quels éléments manquent. |

Pour ces tests, les séries algébriques restent dans les répertoires techniques et leurs sorties ne sont jamais intégrées au notebook partagé. Cette étape précédait le backtest de marché exécuté le 5 décembre, dont le résultat figure en §25. Les équations de poids, de coûts et d’équivalent certain ont été composées et inspectées localement, sans serveur.

## 21. Clôture de la remise

### 21.1 Ce que contrôle le pseudo-test

La période couvre cinq années et plusieurs régimes. Avec un horizon de vingt séances, la grille principale laisse **61 décisions espacées**, même si l’historique contient plus de 2 500 clôtures. Sur la sensibilité quotidienne, deux cibles successives partagent dix-neuf des vingt rendements. Même sans ce recouvrement direct sur la grille principale, des années de marché, des régimes persistants et des modèles ajustés sur des historiques communs peuvent corréler les erreurs. Les 1 212 origines quotidiennes ne donnent donc pas 1 212 observations indépendantes. [Diebold et Mariano, introduction et cadre des pertes appariées](https://www.nber.org/papers/t0169)

Le cahier distingue trois opérations. **Sélection** des réglages sur 2019–2021. **Réajustements annuels** de 2022 à 2026 avec les observations dont la cible se termine avant la coupure. **Évaluation** sur les dates suivantes, à configuration fixée pour le calcul historique. Ajuster à nouveau une variable, une fenêtre ou un seuil après lecture d’un test revient à réutiliser ce test pour la sélection. Une confirmation demande des dates encore inutilisées et une décision fixée avant de les regarder. White formule ce problème pour un ensemble de stratégies essayées. L’archive ne constitue pas un registre complet de toutes les idées examinées et nous ne revendiquons pas une correction globale de la sélection. [White, §1 et §4](https://users.ssc.wisc.edu/~behansen/718/White2000.pdf)

Pour la question principale, on compare les deux prévisions **à la même date**. Avec $L$ la QLIKE, $Y_i$ la cible et $\hat Y_{i,0},\hat Y_{i,1}$ les prévisions des deux Ridge hybrides, on calcule

$$
\begin{aligned}
d_i &= L(Y_i,\hat Y_{i,0})-L(Y_i,\hat Y_{i,1}),\\
\bar d &= \frac{1}{61}\sum_{i=1}^{61} d_i.
\end{aligned}
$$

Une moyenne positive signifie que le Ridge enrichi perd moins en moyenne. L’intervalle descriptif à 95 % sur blocs de trois origines est **[+0,00319 ; +0,02837]**, pour un gain moyen **+0,01574**. Il exclut zéro sur cet historique sous cette méthode de rééchantillonnage, avec **24 dates défavorables sur 61**. Le contrôle par blocs de deux et six reste orienté dans le même sens. Pour le Ridge direct contre le VIX recalibré, l’intervalle **[−0,01862 ; +0,02152]** contient zéro. L’intervalle représente l’incertitude d’échantillonnage sous les hypothèses du bootstrap. Il ne chiffre aucune probabilité que la découverte soit due à la chance, et ne corrige ni les décisions prises après inspection ni un changement de régime futur. Les diagnostics secondaires renseignent la robustesse, avec GARCH favorisé en moyenne face à EWMA mais défavorable sur 32 dates. [Preuves des comparaisons appariées](results/historique.json)

### 21.2 Allocation, contrôle et optimisation

**Entraîner le modèle.** Lorsqu’on ajuste Ridge, l’optimisation porte sur les coefficients qui lient les variables à la cible d’apprentissage. Elle produit une prévision de risque. Elle ne choisit aucun titre ni poids d’investissement. [Calcul de la régression](#64-ridge-hybride-et-ridge-directe)

**Fixer le poids.** Le test SPX applique une règle de taille. Si une exposition entière présente une volatilité prévue de 20 %, une demi-exposition en présente 10 % dans le modèle à poids constant. On peut formuler la règle comme le choix de la plus grande exposition autorisée sous un plafond de risque prévu. Sa solution se calcule directement par division et plafonnement. Le code n’a besoin d’aucun solveur à cette étape. Pour transposer ce calcul à SPY–cash, le protocole prend SPX comme proxy de la volatilité de SPY et la volatilité conditionnelle du cash comme négligeable à cet horizon. En portefeuille autofinancé, le poids peut ensuite dériver entre deux ouvertures.

**Optimiser rendement et risque.** Dans le cas simplifié où $\mu_e$ représente le rendement excédentaire attendu annualisé de SPY, $\sigma_A^2$ sa variance annualisée et $\gamma>0$ l’aversion au risque, la maximisation d’une utilité moyenne–variance choisit un poids en tenant compte du rendement attendu.

$$
\begin{aligned}
U(w)&= w\mu_e-\frac{\gamma}{2}w^2\sigma_A^2,\\
U'(w)&=\mu_e-\gamma w\sigma_A^2,\\
w_{\mathrm{MV}}&=\frac{\mu_e}{\gamma\sigma_A^2}.
\end{aligned}
$$

Pour une variance positive, la dérivée seconde est négative. Avec des poids admissibles de 0 à 100 %, on ramène la solution à cet intervalle. Le terme de rendement attendu manque dans notre modèle, ce qui empêche d’utiliser cette formule pour constituer les poids. Minimiser seulement la variance avec un cash supposé sans risque donnerait tout en cash. La règle retenue répond à un autre mandat, conserver une exposition longue aussi grande que le budget de risque prévu le permet. Pour sélectionner plusieurs titres, il faudrait également mesurer comment leurs rendements bougent ensemble, à l’aide d’une matrice de covariance. L’équivalent certain du protocole SPY–cash serait un **critère d’évaluation ex post** des règles déjà fixées. [Harvey et al., pp. 16–17](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) · [Cederburg et al., §§4–6](https://www.lehigh.edu/~xuy219/research/COWY.pdf)

L’ouverture dans une série quotidienne est un **prix de référence**. Un ordre réel dépend de l’enchère, de la taille et de la liquidité. Le coût de 5 pb est un scénario, et les scénarios 0 et 10 pb testent cette hypothèse. La cotation de SPY, la valeur liquidative et le rendement de clôture sont trois données différentes. Pour un portefeuille en euros, il faudrait également valoriser le change ou définir sa couverture. [NYSE Arca, Core Open Auction](https://www.nyse.com/trade/trading-information) · [State Street, cotation et distributions de SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [Frazzini, Israel et Moskowitz, §II.B](https://pages.stern.nyu.edu/~afrazzin/pdf/Trading%20Cost%20of%20Asset%20Pricing%20Anomalies%20-%20Frazzini%2C%20Israel%20and%20Moskowitz.pdf)

### 21.3 Pièces contrôlées le 4 décembre 2026

| Pièce | Résultat et décision |
|---|---|
| Trois fichiers originaux SPX/VIX, configuration, pièces historiques | Leurs empreintes concordent. Les trois sources du reçu historique (sélection, évaluation et prévisions par date), les clés des 61 et 1 212 origines et les champs attestés des coupures annuelles concordent. Les métriques des deux grilles sont identiques aux extractions agrégées. Aucun fit ni score financier n’a été rejoué pour ce rapprochement. |
| Tiingo SPY local et API | Les empreintes des prix et distributions concordent avec le catalogue du 27 septembre. Le schéma local porte les cours en USD ajustés des splits et les distributions dans un fichier distinct. La copie locale couvre **1 439 des 1 475 séances requises**, du 4 janvier 2021 au 25 septembre 2026. L’API officielle annonce une dernière date au 3 décembre. La requête du 28 septembre au 16 novembre a retourné **36 des 36 séances manquantes**, sans doublon ni date hors XNYS, avec ouverture, split et distribution de type valide. Le complément a été lu en mémoire pour contrôler sa couverture. Il n’a été ni annexé au snapshot ni utilisé pour calculer des rendements SPY. Les deux dernières fenêtres sont incomplètes dans la copie locale, mais les dates sont disponibles chez le fournisseur. [Schéma Tiingo EOD](https://www.tiingo.com/documentation/end-of-day) |
| Source de remplacement | CRSP décrit un champ d’ouverture quotidienne, ainsi que des données de distributions et de splits. Il reste à établir l’accès de l’établissement, la couverture du titre exact et le champ d’ouverture de la version souscrite, la devise et la convention de réinvestissement. Les pages publiques ne constituent aucun export de marché ni reçu. [Guide CRSP, champ Open Price](https://www.crsp.org/crsp_pdf/crsp-us-stock-indexes-databases-data-descriptions-guide-crspaccess/#page=66) · [Catalogue WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/center-for-research-in-security-prices-crsp/) |
| Cash USD | L’API officielle fournit 1 465 dates communes de taux SOFR et de SOFR Index. Les dates de valeur permettent de construire **1 474 facteurs sur les 1 475 bornes XNYS**. Pour 11 dates où XNYS est ouvert sans fixing, le calcul applique l’intérêt simple au dernier taux du marché monétaire sur le nombre de jours civils écoulés, selon la méthode ACT/360. La différence numérique maximale entre la récurrence reconstruite et le niveau publié est de $9{,}67\times10^{-9}$, sous le seuil technique de $1{,}6\times10^{-8}$ fixé à partir de l’arrondi de l’indice à huit décimales. Le fichier est un proxy de flux réalisé. Aucun taux n’informe le signal ou le poids SPX. [Méthode NY Fed](https://www.newyorkfed.org/markets/opolicy/operating_policy_200212) · [API du NY Fed](https://markets.newyorkfed.org/static/docs/markets-api.html) · [Conditions](https://www.newyorkfed.org/privacy/termsofuse) |
| Usages autorisés | Aucun reçu couvrant la réutilisation des prévisions, l’exécution SPY, le cash USD et les agrégats n’a été trouvé. Les documents du laboratoire mentionnent Starter au moment de la collecte, sans attester la formule actuelle. Les conditions publiques distinguent Starter et Power interne. Les usages de comparaison de systèmes ML et la mise à disposition de leurs sorties à des tiers ont des dispositions supplémentaires. Une clé ou un téléchargement réussi ne tranche pas ce point. [Conditions Tiingo, §§1.6–1.7](https://www.tiingo.com/tos/) |

**Décision SPY–cash.** La couverture amont et le cash sont vérifiés. Le rapprochement des ajustements entre les deux captures SPY et la comparaison de marché attendent la confirmation de la formule et du périmètre d’usage. Le contrôle complémentaire du [budget de risque SPX, §22](#22-contrôle-empirique-du-budget-de-risque-sur-spx) répond à la question de dimensionnement avec les données observées disponibles. Le [contrat des données](data/README.md) décrit le prérequis restant pour la performance nette.

### 21.4 Périmètre académique et reproduction

Le PDF de cours, pages 3 et 5, demande la participation de toute l’équipe et un maximum de dix diapositives en 8 à 10 minutes. La page 17 accepte le notebook ou les scripts, encourage les deux, et demande de partager le fork officiel. Les pages 19 et 20 exigent de citer les ressources et de savoir défendre les choix et le code. L’oral du groupe prévoit 9 min 20 s et le code partagé sert aux deux parcours. Le sujet est la prévision SPX à vingt séances, un sujet propre au groupe, comme le permet la page 21. Les noms et les contributions réelles reviennent au groupe.

Depuis une copie propre, `python run.py` affiche les archives et `python -m pytest -o pythonpath=src -q` vérifie le code. `python presentation/build.py` régénère les dix diapositives depuis les agrégats et l’attestation des clés. Le recalcul SPX/VIX sur le marché reste réservé à la capture d’origine et à l’autorisation décrites au §13. Le [guide de remise](CONTRIBUTING.md) explique la publication sur le fork et le partage manuel du lien.

### 21.5 Jusqu’où peut-on aller avec le SPX observé ?

La capture contient les clôtures de l’indice de prix du 1er décembre 2016 au 30 novembre 2026. Elle permet de mesurer le risque des **mouvements de l’indice**. Son cours n’est pas celui d’une part d’ETF et il exclut les dividendes. Évaluer une richesse nette demande un instrument et un prix d’exécution, puis les flux effectivement retenus par la règle. [FRED SP500, notes de série](https://fred.stlouisfed.org/series/SP500) · [State Street, NAV et prix des parts](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)

On peut donner au résultat existant une interprétation exacte en **unités de budget de risque**, sous une hypothèse simple. On considère une exposition théorique proportionnelle à l’indice, constante pendant la fenêtre de Y20, et le risque des variations d’indice multipliées par cette exposition. Sans plafond et pour une cible de volatilité annualisée $\sigma^\star$, la taille théorique vaut $a_i=\sigma^\star/\sqrt{252\hat Y_i}$. Le ratio de la variance réalisée de cette exposition théorique à la cible se simplifie.

$$
\begin{aligned}
V_i^{\mathrm{exposition}} &= 252\,a_i^2\,Y_i,\\
\frac{V_i^{\mathrm{exposition}}}{(\sigma^\star)^2}
&= \frac{252}{(\sigma^\star)^2}
    \frac{(\sigma^\star)^2}{252\,\hat Y_i}Y_i
 = \frac{Y_i}{\hat Y_i}.
\end{aligned}
$$

La QLIKE est $\rho_i-\log(\rho_i)-1$ pour ce ratio $\rho_i$. Ainsi, les résultats réels sur SPX de **0,231940 sans VIX et 0,216199 avec VIX** mesurent aussi, dans ce cas théorique, l’écart du risque réalisé à sa cible sous cette perte. L’intervalle du §21.1 s’applique sans nouveau calcul, car chaque perte est la même. En comparaison, le VIX recalibré reste proche du Ridge direct, avec **0,203359 contre 0,201961**. Cette lecture réutilise uniquement les agrégats publiés. Elle ne donne ni volatilité réalisée d’un portefeuille capé, ni taux de dépassement, ni richesse ou frais. Quand la position est plafonnée, dérive et commence à la seconde ouverture, l’identité ne s’applique plus. [Agrégats des 61 origines observées](results/historique.json)

L’ancien laboratoire a déjà testé une question d’allocation différente. Dans `mix_cost_backtest`, le portefeuille multi-actifs rééquilibré à six dates utilise des rendements observés, des frais autofinancés et des covariances EWMA, Ledoit–Wolf et mixtes. Le mélange a produit davantage de valeur finale sur la fenêtre étudiée à 5 pb, tandis qu’EWMA a donné un risque inférieur et que les deux règles apprises ont repris l’EWMA. C’est la leçon transposable au devoir. Mieux prévoir, réduire la variance et augmenter la richesse sont trois critères à mesurer séparément. Le lot multi-actifs ne réutilise ni les prévisions SPX du cours ni sa cible Y20. Pour étendre le modèle univarié à plusieurs poches risquées, des variances par actif et une structure de corrélations identifiée seraient nécessaires, car $w^\top\Sigma w$ contient aussi les contributions croisées.

### 21.6 Décision de recherche pour un gérant

| Usage envisagé | Jugement |
|---|---|
| Variance conditionnelle et budget de risque | **Application retenue.** Une seule prévision SPX suffit à définir une exposition longue à SPY, sous l’hypothèse de suivi de l’indice. Tenir la règle fixe permet d’isoler l’effet du choix de prévision. Le témoin fixe contrôle l’intérêt du redimensionnement, l’EWMA et le GARCH celui d’un modèle dynamique, et le VIX recalibré l’apport du Ridge direct face à une référence proche. |
| Ciblage en inverse de la variance | Il demande une justification sur le rendement excédentaire, l’aversion au risque ou le risque de référence. Ici, l’inverse de la volatilité correspond directement au budget de l’écart-type. Les résultats Moreira–Muir donnent une motivation au pilotage du risque, avec une autre règle et une normalisation du risque ex post. Voir §20.1. |
| Covariances, variance minimale et sélection de titres | La volatilité SPX fournit au plus le risque d’une poche ou d’un facteur. Le modèle DCC d’Engle combine $D_t$, les écarts-types par actif, et $R_t$, les corrélations conditionnelles. Il estime les variances univariées et la corrélation à partir de résidus standardisés. L’alignement des horizons et la semi-définie positivité de $R_t$ seraient deux contrôles indispensables. La régularisation étudiée par Ledoit et Wolf répond à l’erreur d’estimation d’une covariance déjà définie. Ces méthodes n’identifient ni les covariances manquantes ni l’espérance de rendement des actions du devoir. [Engle, 2002, §§II–III](https://faculty.washington.edu/ezivot/econ589/EngleDCCJBES.pdf) · [Ledoit et Wolf, 2004](https://ledoit.net/honey_abstract.htm) |

Un gérant peut retenir le VIX comme information de risque et garder le **VIX recalibré** comme référence. Le Ridge hybride avec VIX améliore la QLIKE moyenne de **0,08201 par rapport à EWMA** sur 61 origines, tandis que GARCH l’améliore de **0,08492**. Cette comparaison de risque plaide pour mesurer l’utilité marginale du modèle avant d’accepter ses coûts de mise en œuvre. Un effet économique reste indéterminé face à EWMA, GARCH ou au VIX recalibré. La stabilité des résultats sur les 61 dates et la grille quotidienne reste une preuve rétrospective. Une confirmation demanderait un nouveau calendrier avec des règles décidées avant l’observation des résultats.

Les contrôles ont vérifié les coupures, les cibles mûres, l’alignement par date, les coûts autofinancés et les égalités entre calculs sur le jeu technique. Les risques résiduels sont les révisions fournisseur, l’heure historique de réception inconnue, la dépendance temporelle, la sélection sur dates inspectées, la qualité du suivi SPX–SPY et l’écart entre ouverture de référence et prix exécuté. La confrontation réelle au benchmark, l’incertitude du gain économique, le drawdown, la rotation et les coûts observables restent à mesurer. Le calcul du portefeuille et ses scénarios sont décrits au §20, la raison de non-exécution au §21.3 et les tests historiques du code au §20.7.

## 22. Contrôle empirique du budget de risque sur SPX

### 22.1 Protocole fixé avant lecture des résultats

Le laboratoire QPM a montré qu'une meilleure gestion des contraintes pouvait réduire les dépassements de limites tout en augmentant les frais et en diminuant le capital final. Nous mesurons ici un résultat intermédiaire qui a un sens propre pour le gérant. **Avec une cible de 10 %, quelle prévision rapproche davantage le risque observé du budget ?** Ce lot repose sur les sorties historiques de nos modèles et les variances Y20 déjà calculées. Il lit ces agrégats locaux et leurs clés. Il ne consulte aucun cours source, ne réentraîne aucun modèle et ne publie aucune valeur par séance. Le SPX est un indice de prix. L'exposition calculée représente le risque d'une poche indicielle à poids constant. [Harvey et al., dimensionnement par la volatilité](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) · [Cederburg et al., §§4–6](https://www.lehigh.edu/~xuy219/research/COWY.pdf)

Le test reprend les **61 dates de prévision** et applique à chaque modèle les mêmes paramètres de la configuration d’allocation. L’exemple ci-dessous reprend la première décision réelle. Les jours sont des séances de marché. [Configuration](configs/portfolio.json) · [Calendrier attesté des prévisions](results/cles_historiques.json)

| Moment | Date pour la première décision | Fonction dans le calcul |
|---|---|---|
| Fin des labels admis à l’apprentissage annuel | **31 décembre 2021** au plus tard | Une ligne de train ne peut être retenue que si ses vingt rendements futurs sont déjà observés avant la première séance de 2022. |
| Information et décision, clôture de la séance d’origine | **3 janvier 2022** | Le modèle lit ses variables connues à cette date, dont le VIX de la séance précédente pour les variantes qui l’utilisent. Sa prévision fixe le poids pour le bloc décalé. |
| Fenêtre de la **prévision** Y20 | Du rendement du **4 janvier** à celui du **1ᵉʳ février 2022** | Après le 1ᵉʳ février, le Y20 de l’origine devient observable. Il sert à la QLIKE. |
| Fenêtre du **test de budget** | De la clôture du **5 janvier** à celle du **3 février 2022** | Le premier rendement mesuré est celui du 6 janvier. Les vingt carrés de cette fenêtre proviennent de la ligne du 5 janvier, sur la grille quotidienne. Le poids reste celui décidé le 3 janvier. |

Ce décalage évite de donner au test une entrée à la clôture utilisée pour former le signal. Le code attend bien deux séances complètes dans le calendrier des bornes. Il n’atteste aucun prix d’exécution. Les blocs de risque sont disjoints et une date ou une maturité manquante bloque le calcul. Le futur protocole économique SPY utilise des **ouvertures** pour valoriser les transactions.

**Pourquoi diviser la cible par la volatilité prévue ?** Appelons $\widehat Y_t$ la prévision de moyenne quotidienne de carrés et $\widehat\sigma_t$ son équivalent annuel en décimal. Multiplier chaque rendement par un poids constant $w$ multiplie son carré par $w^2$. Après la moyenne, l’annualisation et la racine, le risque prévu de l’exposition devient $w\widehat\sigma_t$. Pour viser 10 % avec une poche longue sans levier, on résout directement

$$
\begin{aligned}
\widehat\sigma_t &= \sqrt{252\,\widehat Y_t},\\[4pt]
w_t\widehat\sigma_t &\le 0{,}10,
\qquad 0\le w_t\le1,\\[4pt]
w_t &= \min\!\left(1,\frac{0{,}10}{\widehat\sigma_t}\right).
\end{aligned}
$$

Le plafond est utile si le modèle prévoit moins de 10 %. Avec 8 % prévus, la division propose 125 % d’exposition. Le code plafonne à 100 % et le risque prévu de l’exposition reste à 8 %. Le budget sert de cible et le plafond exclut le levier.

**Comment juger ce poids ?** On attend la fin du bloc. On utilise le Y20 réalisé à partir de la clôture décalée, noté $Y_{20,t+2}$. La racine annualisée, multipliée par le poids, donne le risque de l’exposition. Le facteur 100 exprime le résultat sur une échelle en points de pourcentage.

$$
\begin{aligned}
A_{t,+2} &= 100\,w_t\sqrt{252\,Y_{20,t+2}},\\[4pt]
e_t &= \left| A_{t,+2} - 10 \right|.
\end{aligned}
$$

**Calcul à la main avec des pourcentages illustratifs.** Sur un même bloc où l’indice affiche 15 % de risque observé, voici ce que donneraient deux tailles. Ces valeurs servent à lire les unités et ne proviennent d’aucune ligne de marché.

| Étape | Prévision A | Prévision B |
|---|---:|---:|
| Volatilité annualisée prévue | 20 % | 12,5 % |
| Poids décidé à l’origine en divisant 10 % par la prévision | 50 % | 80 % |
| Risque constaté du bloc en multipliant 15 % par ce poids | 7,5 % | 12 % |
| Distance à la cible de 10 % | 2,5 points | 2 points |
| Dépassement du budget | Aucun | 2 points |

Dans cet exemple, B obtient la plus petite erreur absolue et dépasse le budget. A respecte le budget au sens du plafond observé et reste plus loin de la cible. C’est pourquoi le code compte aussi les dépassements, leur ampleur moyenne, l’écart signé, l’exposition moyenne et la fréquence du plafond. Une exposition constante de 100 % à l’indice sert de repère.

Le contraste principal soustrait l'erreur absolue du **Ridge direct avec VIX** à celle du **VIX recalibré**, date par date. Un écart positif favorise le Ridge. Le bootstrap circulaire apparié reprend les conventions historiques de trois origines par bloc, 4 000 tirages et la graine 20261201. Il donne un intervalle descriptif à 95 %. L'interprétation exige un gain moyen positif, un intervalle au-dessus de zéro et un signe conservé quand on retire une année. Les comparaisons entre Ridge hybrides avec et sans VIX et entre le Ridge direct et EWMA sont secondaires. Leurs moyennes n'autorisent aucune sélection de modèle. GARCH et RV20 restent des repères simples. Les mêmes données ont déjà servi à la recherche. Une éventuelle amélioration reste exploratoire.

### 22.2 Résultats sur des mouvements SPX observés

Les signaux vont du 3 janvier 2022 au 15 octobre 2026. La première mesure débute à la clôture du 5 janvier 2022 et la dernière se termine à celle du 16 novembre 2026. L'erreur absolue moyenne mesure la précision du budget bloc par bloc. L'amplitude quadratique est la racine de la moyenne des carrés des amplitudes de chaque bloc. Le dépassement compte les blocs dont l'amplitude excède 10 %. Toutes ces mesures utilisent les mêmes 61 blocs.

| Prévision utilisée pour dimensionner le risque | Erreur absolue moyenne, points | Amplitude quadratique annualisée, % | Dépassements sur 61 | Exposition moyenne |
|---|---:|---:|---:|---:|
| RV20 historique | 2,917 | 11,148 | 29 | 72,38 % |
| EWMA brute | 2,992 | 11,051 | 30 | 71,00 % |
| GARCH(1,1) | 2,646 | 10,120 | 24 | 65,05 % |
| VIX recalibré seul | 2,659 | 8,934 | 14 | 58,27 % |
| Ridge hybride sans VIX | 2,782 | 9,054 | 16 | 58,28 % |
| Ridge hybride avec VIX | 2,707 | 9,082 | 15 | 58,82 % |
| Ridge direct avec VIX | 2,646 | 8,953 | 14 | 58,58 % |
| Indice à 100 %, repère sans cible | 6,084 | 17,179 | 51 | 100,00 % |

Le **gain principal** est la différence entre les erreurs moyennes du VIX recalibré et du Ridge direct. Les valeurs archivées donnent

$$
\underbrace{2{,}658885568}_{\text{VIX recalibré}}
-\underbrace{2{,}645651494}_{\text{Ridge direct}}
\simeq 0{,}013234\ \text{point de volatilité}.
$$

Cette réduction d’erreur est faible, avec un intervalle descriptif de **[−0,140104 à +0,165344] point**. Sur les mêmes 61 blocs, la distance à la cible diminue 33 fois et augmente 28 fois. Les deux méthodes dépassent chacune la cible 14 fois. L’écart moyen au-dessus du seuil, en comptant zéro pour les autres blocs, vaut 0,578 point pour le Ridge et 0,567 pour le VIX recalibré. Le classement en erreur absolue et le classement en ampleur des dépassements peuvent donc différer. Le gain mesure une distance en points de volatilité et ne se convertit pas en rendement gagné.

| Année de décision | Effectif | Gain dans l'année, points | Gain en retirant l'année, points |
|---|---:|---:|---:|
| 2022 | 13 | −0,075167 | +0,037176 |
| 2023 | 13 | −0,030676 | +0,025127 |
| 2024 | 12 | +0,053303 | +0,003421 |
| 2025 | 13 | +0,113546 | −0,013934 |
| 2026 | 10 | +0,006751 | +0,014505 |

Retirer 2025 inverse l'écart moyen. Le critère principal ne justifie donc pas le remplacement du VIX recalibré. En secondaire, l'ajout du VIX au Ridge hybride gagne **0,075487 point** et le Ridge direct gagne **0,346685 point** face à EWMA. Face à EWMA, le Ridge direct se dégrade sur 32 dates et s'améliore sur 29. Le gain moyen, plus élevé que face au VIX recalibré, tient à la taille des écarts. Il ne prouve pas une contribution du ML isolée du VIX. GARCH est pratiquement à égalité avec le Ridge direct en erreur absolue. Il se situe plus près de 10 % en amplitude quadratique, avec une exposition moyenne plus élevée et davantage de dépassements. Les deux objectifs du gérant, limiter les dépassements et se rapprocher du budget moyen, peuvent donc donner deux lectures différentes. [Résultats agrégés du lot](results/budget_risque_spx.json)

**Portée.** Cette expérience a réellement calculé un poids par modèle et par décision et mesuré l'amplitude qui en découle sur l'indice observé. La poche à risque linéaire, le délai et la comparaison appariée rendent la question identifiable. Les mesures ne valorisent aucun cash, aucun dividende et aucun coût. Le lot SPY–cash distinct mesure l’utilité nette, la richesse et l’effet des frais à partir des prix du fonds. L'échange de référence de l'ETF figure dans sa documentation. Une autre source étudiée, **HF Data Library**, autorise la recherche académique mais couvre IEX seul, à partir de mars 2022. Elle ne contient ni le préfixe de 2021 ni toutes les premières décisions et ses barres ne sont pas l'enchère Arca. Elle ne satisfait pas le lot SPY préfixé. [Conditions HF Data Library, §§3, 5 et 6](https://hfdatalibrary.com/pages/terms) · [IEX, champ du flux historique](https://www.iex.io/legal/hist-data-terms)

### 22.3 Reproduction et contrôle indépendant

| Fonction | Ce qu’elle lit et produit |
|---|---|
| `portfolio_schedule`, dans [portfolio.py](src/course_research/portfolio.py) | Raccorde chaque origine et sa maturité au calendrier de marché. Décale les bornes de deux séances, sans raccourcir les fenêtres si une date manque. |
| `target_weights`, dans le même fichier | Calcule la racine annualisée de chaque prévision et la fraction exposée, bornée entre 0 et 100 %. Elle ne lit aucun résultat futur pour attribuer les poids. |
| `compare_risk_budget`, dans [risk_budget.py](src/course_research/risk_budget.py) | Prend les poids à la date du signal et les variances réalisées aux bornes décalées. Calcule les erreurs, les dépassements et les différences appariées. |
| `portfolio_comparison`, dans [portfolio.py](src/course_research/portfolio.py) | Moteur séparé du protocole SPY–cash. Valorise les deux poches, calcule les coûts et compare leur performance nette lorsque les entrées de marché sont admissibles. |

Le protocole et le code ont été committés avant observation des résultats (`7b2d828`). Le lanceur vérifie l'empreinte du fichier interne `predictions_local.csv` et les clés de la grille attestée. `risk_budget.py` réemploie le calendrier et la même fonction de poids que le moteur d'allocation. Le lecteur public du notebook utilise uniquement le JSON agrégé. Une seconde lecture locale, via `csv.DictReader` et des calculs scalaires, a vérifié indépendamment les bornes, les moyennes d'erreur, amplitudes quadratiques, expositions, dépassements et écarts par année. Tolérance absolue de $10^{-12}$ pour les agrégats issus des mêmes opérations, zéro tolérance sur les dates et décomptes. Les nouveaux tests couvrent un calcul manuel avec plafond, un trou et une mauvaise maturité dans la grille décalée, et un fichier d'origine altéré.

```bash
python run.py --budget-spx /chemin/local/predictions_local.csv
```

Le fichier daté reste local. La commande et le notebook exécutent le même service. En reproduction, le notebook cherche `multi_asset_20261205/predictions_local.csv` dans `DOSSIER_REPRODUCTION`. Le calcul du budget lit les prévisions historiques exactes. Sans ce fichier, le notebook affiche les agrégats et les graphiques de référence. [Pipeline](run.py) · [Calcul du budget](src/course_research/risk_budget.py) · [Tests](tests/test_risk_budget.py)

## 23. Audit de la version de remise

Cet audit précède les deux backtests locaux du 5 décembre. Les chiffres ci-dessous décrivent ce jalon. Pour l’état final et les contrôles récents, voir les [preuves de reproduction et l’audit](#26-audit-scientifique-du-5-décembre-2026).

| Point vérifié | Conclusion |
|---|---|
| Résultats de prévision | Les empreintes des trois captures, de la configuration, de la sélection, de l'évaluation et des prévisions datées concordent avec leurs preuves d'origine. Les 61 origines principales, les 1 212 origines quotidiennes et les champs attestés des cinq coupures annuelles concordent. Les métriques des deux grilles correspondent aux exportations. La reproduction Conda/OpenBLAS est attestée par l'archive précédente. [Preuve de reproduction](results/reproduction_historique.json) |
| Expériences de développement | Les résultats H13 et H4 corrigé se raccordent aux deux sources archivées, avec les échecs et les différences de période. H4 a été corrigé pour retirer une sélection anticipée d'hyperparamètre et reste derrière son propre Ridge corrigé. Les 37 origines de ces essais sont celles du développement. |
| Budget SPX | Le second contrôle scalaire concorde pour les bornes, l'erreur moyenne, l'amplitude quadratique, les expositions et les dépassements des huit règles. La consultation contrôle désormais les empreintes d'entrée, les décomptes et l'égalité du contraste à la différence des erreurs par modèle et à la moyenne annuelle pondérée. Un résultat modifié ou rattaché à une autre configuration est refusé pour ces critères par le lecteur commun du terminal, du notebook et du PDF. [Résultat agrégé](results/budget_risque_spx.json) |
| Code et accès aux données | Les 87 tests s'exécutent sur une copie sans captures de marché. En l'absence de reçu, le lanceur explique pourquoi la reproduction s'arrête avant l'entraînement. Le noyau du diagnostic SPX et le code d'entraînement historique sont inchangés. `threadpoolctl`, utilisé directement pour borner les threads numériques, figure dans les dépendances à la version testée. [Tests](tests) · [Dépendances](requirements.txt) |
| Restitution | Lors de cet audit, le notebook déroulait 25 cellules Python et 14 graphiques en consultation. Depuis, une seule cellule a été ajoutée pour exécuter facultativement l'extension multi-actifs. Sans attestation des dates, le cahier omet les diagnostics qui l'exigent. Avec l'archive attestée des prévisions, il retrouve les mêmes agrégats du budget SPX que la commande. Le support contient dix pages. L'oral est prévu pour 9 min 20 s avec les quatre membres. [Notebook](projet.ipynb) · [Oral](presentation/ORAL_ET_QUESTIONS.md) |
| Études qui n'ont pas de résultat de marché | A20, courbe du VIX, apprentissage direct sous QLIKE et performance nette SPY–cash à cette date. Le chapitre 25 documente le lot économique exécuté ensuite. [État actualisé des études](CONTINUATION.md) |

Ce jalon comportait deux résultats exécutés, la prévision appariée de la variance et le contrôle du budget de risque sur SPX. Le droit de reproduire l'expérience à partir de la capture d'origine et le droit d'évaluer puis de partager un portefeuille utilisant Tiingo sont deux conditions distinctes. Les chiffres conservés restent exploratoires sur un historique déjà examiné. Le groupe complète ses contributions et effectue la remise depuis le fork selon les [consignes](CONTRIBUTING.md).

## 24. Raccorder un portefeuille actions, obligations et or

### 24.1 Quels actifs ont été examinés ?

Le 4 décembre 2026, nous avons contrôlé **15 séries** dans le catalogue historique du laboratoire. Pour chacune, l’empreinte des prix concorde, la clé de date est unique et les **mêmes 1 440 séances sur 1 476** sont présentes. La période utile débute le 31 décembre 2020, première clôture du préfixe de covariance, et se termine le 16 novembre 2026, date de liquidation. Les fichiers locaux se terminent tous le 25 septembre 2026. Ce classement repose sur les expositions et la couverture documentaire. Aucun rendement n’a servi à sélectionner les actifs.

| Poches | Séries examinées | Rôle dans la décision |
|---|---|---|
| Actions américaines | **SPY**, VTI, QQQ, IWM | SPY permet de rattacher les prévisions SPX du cours à un fonds. VTI change l’univers actions, QQQ ajoute un biais Nasdaq et IWM isole les petites capitalisations. Les retenir ici demanderait de préciser le risque propre à une seconde poche actions. |
| Actions internationales | EFA, VXUS, EEM | Piste d’élargissement géographique. Choisir **VXUS** comme candidat à étudier en premier dans un mandat mondial distinct. Il regroupe des actions hors États-Unis. Sa cotation en USD conserve un risque économique de change via les titres sous-jacents. [Vanguard, VXUS](https://investor.vanguard.com/investment-products/etfs/profile/vxus) |
| Obligations | **BND**, SHY, TLT, LQD, HYG | BND fournit une poche diversifiée. SHY et TLT isolent surtout le choix de duration, LQD et HYG le choix de crédit. Un seul fonds suffit pour le premier contraste sur le risque actions. |
| Actifs réels cotés et secteurs | **GLD**, XLRE, XLE | GLD donne une exposition à l’or. XLRE et XLE détiennent des actions de sociétés de leurs secteurs. Une poche immobilière ou énergétique introduirait donc un autre risque actions. [State Street, gamme sectorielle](https://www.ssga.com/us/en/institutional/capabilities/equities/sector-investing/sector-and-industry-etfs) |

Le premier test conserve **SPY–BND–GLD** et le repère fixe **60/30/10**. Cette taille permet de changer uniquement la prévision SPX dans les deux règles et d’interpréter un changement de poids. Le choix du trio ne prétend pas désigner un portefeuille universel.

### 24.2 Le raccordement des 36 séances avant exécution

| Vérification du 4 décembre | Résultat |
|---|---|
| Calendrier des trois fonds | L’API EOD renvoie **36 dates sur 36 par fonds** du 28 septembre au 16 novembre, sans trou, doublon ni date hors calendrier. Les champs ouverture, clôture, split et distribution sont présents et numériquement admissibles sur ce complément. La réponse a été contrôlée en mémoire. |
| Chevauchement du 1ᵉʳ au 25 septembre | **18 séances communes par fonds.** Ouvertures et clôtures concordantes à la tolérance absolue de 0,00000001 USD par part. Aucun split dans la fenêtre contrôlée du 1ᵉʳ septembre au 16 novembre. [Documentation Tiingo EOD](https://www.tiingo.com/documentation/end-of-day) |
| Distribution BND du 1ᵉʳ septembre | Seul écart de distribution sur le chevauchement. Le registre public Vanguard concorde avec la capture locale à la précision contrôlée. L’EOD Tiingo renvoie le même montant arrondi à quatre décimales. Les deux distributions BND suivantes dans le complément, les **1ᵉʳ octobre** et **2 novembre**, concordent avec Vanguard. Le registre distinct Tiingo des distributions renvoie HTTP 403 avec l’accès testé. La réconciliation retient la précision de l’émetteur pour ce cas en préservant la capture historique. [Registre public Vanguard BND](https://investor.vanguard.com/irr/funds/profile/BND.json) · [Documentation distributions Tiingo](https://www.tiingo.com/documentation/corporate-actions/dividends) |
| Usage des données et publication | Le compte répond sur l’API EOD. Cela vérifie l’accès aux champs. Les §§1.6–1.7 des conditions distinguent l’accès aux données, le backtest interne d’un modèle prédictif et le partage avec des tiers. Le projet reste sans justificatif couvrant l’usage des prévisions archivées et des données des trois fonds pour cette comparaison, puis le partage des agrégats. Aucun panel permanent n’a été assemblé. La voie institutionnelle CRSP/WRDS reste à confirmer auprès de l’établissement. [Tiingo, §§1.6–1.7](https://www.tiingo.com/tos/) · [Catalogue CRSP sur WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/center-for-research-in-security-prices-crsp/) |

**Clôture du 5 décembre.** L’assemblage local a raccordé les 61 blocs. Les trois exports contiennent chacun 1 476 séances. Le seul écart sur le chevauchement est l’arrondi BND déjà expliqué. Le moteur a exécuté le backtest de marché avec les prévisions attestées. Les pièces et les résultats sont conservés dans le dossier local du groupe.

### 24.3 Suivre la première décision du 3 janvier 2022

| Étape | Date et opération prévue | Preuve disponible |
|---|---|---|
| Initialiser le risque commun | Les 252 rendements de 2021 commencent avec la clôture du 31 décembre 2020. La moyenne de leurs produits donne une matrice initiale. | Calendrier et clés. |
| Choisir les poids après la clôture du **3 janvier** | Mettre à jour cette matrice avec le rendement du jour. Garder les mêmes corrélations et les mêmes volatilités BND et GLD dans les deux règles. Dans la poche SPY, prendre soit le risque issu du VIX recalibré, soit celui issu du Ridge direct avec VIX. | Prévisions SPX et origines attestées. Affectation au portefeuille définie par le protocole. |
| Rééquilibrer à l’ouverture du **5 janvier** | Appliquer les trois poids cibles établis à l’origine et calculer les achats et ventes à partir des positions détenues. Le capital paie les frais de 5 points de base du notionnel échangé. | Dates et frais contrôlés. Le notebook détaille les poids dans le parcours local autorisé. |
| Mesurer le premier bloc jusqu’à l’ouverture du **3 février** | Valoriser les parts sur vingt intervalles et rapprocher les distributions, la dérive des poids et les frais. Le bloc suivant démarre à la même ouverture. | Bornes vérifiées. Le notebook affiche le rendement net du bloc dans le parcours local autorisé. |

Soient $R_t$ la matrice de corrélation commune, $D_t$ la diagonale des volatilités prévues quotidiennes et $w$ le vecteur des trois poids. La matrice $\Sigma_t$ contient des variances et des covariances quotidiennes en rendement décimal au carré. Le portefeuille cherche les poids admissibles qui donnent la plus petite variance prévue.

$$
\begin{aligned}
\Sigma_t &= D_t R_t D_t,\\[4pt]
w_t^\star &= \underset{w\in\mathcal W}{\operatorname{arg\,min}}
\; w^\top\Sigma_t w .
\end{aligned}
$$

L’ensemble $\mathcal W$ impose que le capital soit entièrement investi, avec 30–70 % pour SPY, 20–60 % pour BND et 5–20 % pour GLD. Changer la volatilité SPY peut modifier ses deux covariances avec les autres poches, même si les corrélations restent identiques. Une borne active peut aussi maintenir les mêmes poids dans les deux variantes. Cette distinction motive le contrôle des poids avant la comparaison des résultats.

La comptabilité du portefeuille reprend le principe du backtest R-006. Il prélève les frais sur le capital, négocie à partir des poids détenus après leur dérive et rapproche la richesse finale des rendements de marché et des frais payés. Ses deux règles apprises aboutissaient aux mêmes décisions que l’EWMA. L’adaptation exécutée ajoute une liquidation terminale et des rendements d’ouverture à ouverture pour les trois fonds. Le [protocole multi-actifs](CONTINUATION.md#extension-multi-actifs--prompt-de-continuation) fixe ces choix, la comparaison principale et l’incertitude avant tout score. [Rapprochement de R-006](#215-jusquoù-peut-on-aller-avec-le-spx-observé-)

### 24.4 Comment les fichiers deviennent un portefeuille

1. **Lire et ajuster.** Chaque CSV fournit l'ouverture, la clôture, le dividende par part et le facteur de split. Un split de deux pour un crée deux parts pour une. Les prix et dividendes antérieurs sont donc divisés par deux pour être exprimés dans la même unité de part. Le code multiplie tous les facteurs strictement futurs pour effectuer cette conversion sur chaque date. Il vérifie d'abord les empreintes et le calendrier.
2. **Mesurer le risque.** Le rapport entre la clôture plus la distribution de la date et la clôture précédente donne un facteur total. Le logarithme de ce facteur alimente l'EWMA des produits de rendements. À l'origine, la racine de la prévision SPX remplace seulement l'échelle de SPY dans la matrice de risque.
3. **Calculer les poids.** Avec trois poids dont la somme vaut un, il reste deux degrés de liberté. Le programme teste d'abord le minimum du problème sans les bornes individuelles. Puis, sur chaque bord possible d'un poids, il exprime un des deux poids restants en fonction de l'autre. La variance devient un polynôme du second degré en une variable. La racine de sa dérivée, ramenée à l'intervalle admissible, donne le minimum sur ce bord. Comme la matrice est définie positive, le plus petit de ces candidats donne le minimum global. Un contrôle indépendant avec SLSQP vérifie cette construction en petite dimension.
4. **Suivre le capital.** L'ordre utilise les positions détenues et paie les frais avant d'atteindre les poids cibles. Entre deux ouvertures, un achat avant la date ex-dividende reçoit la distribution rattachée à l'ouverture suivante. Le facteur total de l'intervalle divise le prix de cette ouverture plus la distribution par le prix d'ouverture de départ. Le réinvestissement est conventionnel à cette ouverture et les mouvements de trésorerie à la date de paiement ne sont pas modélisés. Les frais de rééquilibrage et de liquidation sont pris dans le capital. Le code contrôle que le produit des facteurs nets retrouve chaque valeur de richesse.

| Fichier | Rôle |
|---|---|
| [Configuration](configs/multi_asset.json) | Univers, calendrier et hypothèses fixés avant le calcul des résultats. |
| [Lecture des entrées](src/course_research/multi_asset_input.py) | Contrat, empreintes et calendrier. Les trois exports EOD deviennent un panneau commun de cours et distributions dans la même base de parts. |
| [Allocation et comptabilité](src/course_research/multi_asset.py) | Covariances causales, optimisation, dérive des poids, frais autofinancés et résultats appariés. |
| [Lanceur Python](run.py) et [notebook](projet.ipynb) | Deux points d'entrée au même service. Le notebook présente les résultats, avec une date détaillée si l'affichage local est autorisé. |
| [Tests](tests/test_multi_asset.py) | Optimisation comparée à une résolution indépendante, split et distribution, coûts vérifiés à la main, refus d'un trou ou d'une empreinte altérée, accord du service appelé par le notebook et du lanceur sur un panneau technique complet de 61 blocs. |

```bash
python run.py --multi-actifs /chemin/vers/reproduction/multi_asset_20261205/manifest.json
```

Le notebook exécute le même calcul quand `DOSSIER_REPRODUCTION` contient `multi_asset_20261205/manifest.json`. En consultation, les modèles historiques gardent leurs résultats archivés et l’extension indique son état. [Format des exports et du manifeste](data/README.md#4-portefeuille-actions-obligations-et-or)

## 25. Résultats des deux backtests de marché

### 25.1 Trois usages d’une prévision, trois conclusions possibles

Sur l’indice SPX, le budget de risque mesure l’erreur d’amplitude d’une exposition à poids constant. Sur le portefeuille **SPY–cash**, on convertit le risque prévu en une fraction de capital exposée à un fonds négociable. Sur **SPY–BND–GLD**, on transforme ce même risque en une entrée de la matrice de covariance avant de résoudre un problème d’allocation. Changer la prévision modifie une entrée dans les trois cas. Les bornes des portefeuilles peuvent empêcher tout changement de poids, et les frais peuvent réduire la valeur d’un changement effectivement exécuté.

Les deux backtests ont couvert 61 décisions et 1 220 intervalles entre ouvertures, du 5 janvier 2022 au 16 novembre 2026. Chacune des comparaisons conserve ses dates, ses contraintes et ses frais de 5 points de base du montant négocié. Le proxy cash est établi avec les taux de référence de la Fed de New York. Les ouvertures et distributions des ETF viennent des captures Tiingo, avec le rapprochement BND auprès de Vanguard décrit en §24.2. [Tiingo EOD](https://www.tiingo.com/documentation/end-of-day) · [Vanguard BND](https://investor.vanguard.com/irr/funds/profile/BND.json) · [SOFR, Fed de New York](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates)

### 25.2 Comment décider si une meilleure prévision a une valeur économique

Soit $\widehat Y_t$ une variance quotidienne prévue, en rendement décimal au carré, et $\sigma^*$ la cible de volatilité annuelle, égale à 0,10. Pour SPY–cash, multiplier la variance par 252 puis prendre la racine ramène les deux nombres à la même unité. Si le risque croît proportionnellement à l’exposition et si la poche cash sert de référence, l’exposition théorique vaut le ratio suivant.

$$
\begin{aligned}
\widehat\sigma_{t,\mathrm{ann}} &= \sqrt{252\widehat Y_t},\\[3pt]
w_t &= \min\!\left\{1,\max\!\left\{0,
        \frac{\sigma^*}{\widehat\sigma_{t,\mathrm{ann}}}\right\}\right\}.
\end{aligned}
$$

Le portefeuille de trois ETF part d’une matrice de corrélation commune. Si $\rho_{ij,t}$ relie deux actifs et $\sigma_{i,t}$ et $\sigma_{j,t}$ sont leurs volatilités quotidiennes, leur covariance vaut $\rho_{ij,t}\sigma_{i,t}\sigma_{j,t}$. Remplacer le risque de SPY affecte donc sa variance et ses deux covariances. L’optimiseur minimise la variance totale sous les bornes du §24.3. Les deux stratégies partagent le même capital initial, puis paient les frais avec ce capital à l’achat, au rééquilibrage et à la liquidation.

Pour chaque stratégie, soit $\bar r_{\mathrm{net}}$ la moyenne des rendements nets quotidiens et $s^2_{\mathrm{net}}$ leur variance d’échantillon avec dénominateur $n-1$. L’équivalent certain annualisé, en rendement décimal, est

$$
\operatorname{CE}_{\mathrm{ann}} =
252\left(\bar r_{\mathrm{net}} - \frac{\gamma}{2}s^2_{\mathrm{net}}\right),
\qquad \gamma=3 .
$$

Le contraste multiplie la différence de CE entre Ridge direct et VIX recalibré par 10 000 pour l’exprimer en points de base annuels. Ce critère tient compte du risque et des coûts. Le rendement cumulé et le drawdown répondent chacun à une autre question. Les blocs rééchantillonnent les mêmes dates pour les deux portefeuilles. Les conclusions sont descriptives sur une période déjà étudiée. La valeur de cette étude réside dans le contrôle de toute la chaîne, du risque estimé jusqu’au rendement net.

### 25.3 Retrouver les calculs dans le notebook et le code Python

| Étape | Code qui exécute le calcul | Ce qu’on peut lire dans le notebook |
|---|---|---|
| Captures et variables | [Définition des données](src/volatility_ml/data.py) | Couverture, fenêtres, ligne du 3 janvier 2022, maturité de Y20 |
| Exploration sur développement | [Diagnostics](src/course_research/development.py) | Histogramme, quantiles, autocorrélations, tests et corrélations des entrées |
| Estimation et évaluation | [Modèles](src/volatility_ml/models.py), [GARCH](src/volatility_ml/garch.py) et [pipeline](src/volatility_ml/pipeline.py) | Réglages, paramètres annuels, pertes appariées, écarts par année et régime |
| Budget SPX | [Budget de risque](src/course_research/risk_budget.py) | Amplitude constatée, erreur à la cible et dépassements |
| Reconstruction du flux SPY–cash | [Captures SPY et Fed de New York](src/course_research/spy_cash_capture.py) | Rapprochement exact depuis les réponses originales et traitement des jours sans fixing |
| Portefeuilles | [SPY–cash](src/course_research/portfolio.py) et [SPY–BND–GLD](src/course_research/multi_asset.py) | Première décision, covariance et poids locaux, frais, équivalent certain et incertitude |
| Reproduction | [Lanceur](run.py) et [preuve de remise](results/reproduction_remise.json) | Même expérience et mêmes services, avec une restitution adaptée |

Les deux comparaisons économiques sont terminées. Les résultats détaillés figurent dans le dossier local du groupe. Le dépôt public permet de lire la méthode et les résultats SPX. Le recalcul complet a été vérifié en Python et dans le notebook sur les captures exactes. Seuls les temps d’ajustement, mesurés à chaque exécution, diffèrent entre les deux parcours. Le dossier exact des captures est nécessaire pour refaire ce contrôle. [Parcours et conditions de reproduction](data/README.md#reproduire-la-remise-en-une-fois)

## 26. Audit scientifique du 5 décembre 2026

### 26.1 Ce que le projet a réellement exécuté

Le tag `remise/finale-2026-12-05` désigne `c5735b5`. Au départ de l’audit, ce commit était celui de la branche locale et de `main` sur GitHub, avec un arbre de travail propre. Le laboratoire de référence est resté en lecture seule. La partie d’apprentissage, les statistiques archivées, les configurations et les moteurs de portefeuille de la remise gardent leurs versions d’origine.

| Niveau de preuve | Expérience ou méthode | Décision |
|---|---|---|
| Marché exécuté, reproductible | Prévisions SPX, 15 méthodes, 61 dates espacées, 1 212 quotidiennes. Ridge hybride avec et sans VIX comme contraste principal. Budget de risque sur 61 blocs. | Conserver les preuves, les cinq coupures et les résultats de la remise. [Historique](results/historique.json) · [Clés](results/cles_historiques.json) |
| Marché exécuté localement | SPY–cash et SPY–BND–GLD, mêmes 61 décisions, 1 220 intervalles nets dans chaque test. | Conserver les deux tests et la référence VIX recalibré. Les agrégats locaux couvrent rendement, volatilité, Sharpe net du cash pour SPY–cash, drawdown, rotation, frais et équivalent certain selon le moteur pertinent. [Méthode](#25-résultats-des-deux-backtests-de-marché) |
| Marché exploratoire hors remise | XGBoost avec VIX à réglage fixe, et Ridge avec une pente VIX qui change à la médiane. | XGBoost ne gagne pas face au boosting scikit-learn dans cette exécution. La pente variable aide légèrement le Ridge hybride. Les deux restent derrière le VIX recalibré sur les deux grilles. Aucune ablation XGBoost sans VIX dans cette archive. |
| Marché exécuté dans le laboratoire | H3 Ridge/EWMA sur un panel, H4 combinaison et H5 objectif QLIKE. H11 initial s’est arrêté avant le score, H11-C a été évalué séparément. H13 utilise du boosting histogramme et une mémoire signée. R-006 valorise les allocations après coûts. | H5 est un contre-exemple à une amélioration automatique par QLIKE. H11-C et H13 soutiennent des pistes avec réserves. Les panels, dates et variables diffèrent de SPX. Les résultats restent attachés à leurs archives. [Rapports du laboratoire](https://github.com/RynSi/quant-portfolio-management/tree/82f0a3eb51545f09531cef76f33497e63a068c08/research/volatilite) |
| Implémenté, contrôles techniques | A20, courbe implicite, estimateur direct QLIKE. Le nouveau module raccorde HAR, l’ablation XGBoost, les fenêtres, Ridge–GARCH et le Ridge QLIKE au calendrier du devoir. | Les contrôles algébriques portent sur le code et l’appariement. Les nouveaux ajustements de marché restent en attente d’un droit applicable aux captures. [Protocole](results/protocole.json) |
| Proposé | Courbe implicite élargie, ARFIMA, EGARCH, nouveau régime de Markov ou nouvelle confirmation prospective. | Le benchmark HAR et les tests à une différence répondent aux questions immédiates avec moins d’hypothèses. H10 dans le laboratoire donnait déjà un contrôle GJR défavorable. |
| Absence constatée dans les sources examinées | HAR 1/5/22, XGBoost sans VIX et ancrage GARCH préquentiel dans la remise historique. | Le code HGB du laboratoire utilise scikit-learn. Le greffon de marché XGBoost identifié est l’essai séparé avec VIX ci-dessus. |
| Redondant pour ce devoir | Réimplémenter EWMA, GARCH, le VIX recalibré ou les moteurs économiques. Ajouter d’autres familles d’arbres ou de réseaux à données identiques. | Réutiliser les producteurs dont les prévisions sont attestées. Garder l’oral sur la question du VIX et son usage dans une décision de risque. |

**Contrôles de la remise.** Une copie propre du tag a reproduit la commande complète dans Conda/OpenBLAS. Le CSV des prévisions et le flux SPY–cash retrouvent leurs empreintes exactes. Les 61 et 1 212 clés, les maturités et la sélection concordent. Les agrégats, y compris les deux résultats économiques, égalent la précédente exécution complète du notebook, hors secondes de chronométrage. La preuve historique compare en plus le résultat multi-actifs de référence à ses tolérances, relative de $10^{-8}$ et absolue de $10^{-12}$, avec $10^{-14}$ pour MAE et RMSE sur l’échelle quotidienne. Les 95 anciens tests ont réussi. Avant et après réorganisation, la consultation dans un noyau neuf a déroulé 27 cellules Python avec 14 graphiques. Le contrôle final a empêché par doublure toute lecture de la capture ou tout fit de marché. Le support de dix diapositives a été rendu et inspecté, et les trois nouveaux blocs mathématiques ont été inspectés dans une vue MathML hors ligne. [Preuve du lot de remise](results/reproduction_remise.json)

### 26.2 Ce que la capture permet de tester

La capture originale aligne 2 512 clôtures XNYS du **1er décembre 2016 au 30 novembre 2026**. SP500 chez FRED est l’**indice de prix** S&P 500 en points, à la clôture américaine. Les dividendes en sont exclus. L’origine précédente du VIX est utilisée en points de vol annualisés. Les deux diffusions Cboe et VIXCLS ont 2 512 clôtures communes et une différence maximale de zéro sur la capture. Ce contrôle porte sur les valeurs archivées. L’heure de réception historique reste inconnue. Les trois empreintes sont celles du reçu de remise. [FRED SP500](https://fred.stlouisfed.org/series/SP500) · [Historique Cboe](https://www.cboe.com/tradable_products/vix/vix_historical_data/) · [Preuve de capture](results/reproduction_remise.json)

Le catalogue local Tiingo contient **48 actions et ETF**. Il documente notamment SPY en USD, avec cours, splits et distributions. Le plus ancien SPY du catalogue remonte au 29 janvier 1993. Aucun SPX, SP500 ni VIX n’est catalogué. La longueur de SPY n’allonge donc pas l’historique de l’indice dans ce devoir. **CRSP** documente le champ du niveau composite S&P 500 et les rendements de prix dans son produit quotidien. **Cboe DataShop** documente SPX et VIX dans son flux d’indices. Ces fiches établissent des voies d’accès. Aucun export institutionnel de ce niveau et du VIX, ni preuve de chevauchement chiffré, n’a été retrouvé. [Catalogue CRSP](https://www.crsp.org/research__trashed/crsp-historical-indexes/) · [Flux Cboe](https://datashop.cboe.com/main-channel-end-of-day-summary) · [Périmètre EOD Tiingo](https://www.tiingo.com/documentation/end-of-day)

L’historique de la méthodologie VIX fondée sur les options SPX remonte à 1990, avec des valeurs rétropolées avant l’adoption de cette méthodologie en 2003. Le VXO utilisait des options S&P 100 et mesure un autre objet. L’introduction des options hebdomadaires en 2014 change aussi le calcul du VIX. Un historique plus long doit identifier cette rupture et le statut des données reconstruites. Avant toute comparaison, vérifier SPX prix en points, le calendrier XNYS, les absences, les dates de marché, les champs et unités du VIX et l’accord sur le chevauchement. Utiliser une même source sur toutes les longueurs permet de séparer la provenance du choix de fenêtre. [Note Cboe, historique du VIX et tableau 1](https://cdn.cboe.com/resources/education/research_publications/VIXInterpolationWhitepaper.pdf)

**Droits vérifiés.** Les termes FRED §II visent l’usage de contenu FRED pour entraîner des modèles, même en contexte éducatif. La série SP500 a en outre un avis de reproduction S&P DJI. La licence Cboe encadre la réutilisation et la publication de ses matériaux. Le reçu local conservé concerne la reproduction historique, et ne documente aucun consentement du fournisseur pour les nouveaux fits. Les prix et prévisions par date restent locaux. Pour le cash, les conditions de la Fed de New York autorisent la redistribution avec attribution. Seules les deux réponses brutes SOFR et SOFR Index admissibles accompagnent cette révision. [FRED §II](https://fred.stlouisfed.org/legal/terms/) · [S&P DJI](https://www.spglobal.com/spdji/en/about-us/data-index-licensing/) · [Cboe §2](https://www.cboe.com/terms) · [Tiingo §§1.6–1.7](https://www.tiingo.com/tos/) · [Captures SOFR et attribution](data/README.md#captures-publiques-du-cash-usd)

| Fenêtre | Première coupure complète du devoir | Comparaison commune |
|---|---|---|
| Croissante | 3 janvier 2022 | Première origine utilisable le 1er mars 2017 pour les variables communes. |
| 3 ans glissants | 3 janvier 2022 | Sur 2023–2026, mêmes origines que la fenêtre de cinq ans. |
| 5 ans glissants | 3 janvier 2023 | Au 3 janvier 2022, il manquerait des lignes au début du train, avant la disponibilité des variables à 60 séances. |
| 10 ans glissants | Aucune | Même à la coupure de janvier 2026, le début demandé précède la capture. |

![Admissibilité calendaire des fenêtres de trois, cinq et dix ans et de la fenêtre croissante](results/figures/fenetres_spx_admissibilite.png)

Le graphique représente la couverture et le préfixe requis, sans score de prévision. On compte les années de calendrier à rebours depuis chaque coupure. La sélection des fenêtres retient **12 origines de validation mûres en 2023**, puis **35 origines principales et 711 quotidiennes d’évaluation sur 2024–2026**. L’origine du 29 décembre 2023 a une cible qui mûrit le 30 janvier 2024. Cette cible arrive après la première coupure du 2 janvier et a été exclue de la sélection. Ces années ont déjà été étudiées. Le Ridge direct et le VIX recalibré examinent respectivement des pentes et un facteur de niveau. Le Ridge garde une pénalité constante sur la moyenne des erreurs, $100/1200$, en prenant 1 200 lignes comme référence du premier ajustement historique. Davantage d’observations peut réduire l’erreur d’estimation et donner plus de poids à une ancienne dynamique. Le test modifie la taille et la composition du train à fréquence annuelle constante. [Contrôle de la purge](#27-contrôles-finaux-et-portée-de-la-remise)

### 26.3 La cible et l’inférence à défendre

Soit $S_t$ le niveau de SPX à la clôture de la séance $t$. Le rendement logarithmique $r_t$ est sans unité et s’additionne sur des intervalles successifs. Le modèle apprend la moyenne future de **vingt carrés de rendements clôture à clôture**, en décimal au carré par séance.

$$
\begin{aligned}
r_t &= \log\!\left(\frac{S_t}{S_{t-1}}\right),\\[4pt]
Y_{20,t} &= \frac{1}{20}\sum_{h=1}^{20} r_{t+h}^{\,2},\\[4pt]
\sigma_{20,t} &= \sqrt{252\,Y_{20,t}} .
\end{aligned}
$$

Le carré donne le même poids au signe opposé et accentue les grands mouvements. Les variances conditionnelles entrent sous forme additive dans ce second moment moyen. Pour chaque horizon, $\mathbb E_t[r^2] = \operatorname{Var}_t(r) + (\mathbb E_t[r])^2$. GARCH approxime ici la moyenne du rendement quotidien par zéro. La cible historique observe le second moment empirique sans centrer les vingt rendements. Elle agrège toutes les séances futures. Elle est différente de la volatilité d’une seule journée à $t+20$ et d’une somme de carrés de rendements à cinq minutes. Le facteur 252 annualise un niveau de risque journalier par convention. La variance du rendement cumulé contient aussi les covariances entre séances.

La racine est concave. Si $Y_{20,t}$ est aléatoire sous l’information $\mathcal F_t$, Jensen donne

$$
\mathbb E_t\!\left[\sqrt{252\,Y_{20,t}}\right]
\leq \sqrt{252\,\mathbb E_t[Y_{20,t}]} .
$$

Le membre de droite transforme une **prévision de second moment** en unité de volatilité et en taille de position. Il ne faut pas lire le résultat comme une prévision directe de la moyenne des volatilités futures. L’optimisation de variance du portefeuille emploie, elle, directement les variances et les covariances.

**Pertes et dépendance.** La comparaison principale garde l’intervalle par blocs de trois origines sur la grille de 61. La sensibilité quotidienne réutilise les dates et les prévisions déjà archivées. Pour le seul contraste VIX du Ridge hybride, une lecture descriptive de type Diebold–Mariano estime la variance de la moyenne de $d_t=L_{\mathrm{sans\ VIX},t}-L_{\mathrm{avec\ VIX},t}$ au moyen d’une somme d’autocovariances de Bartlett. Avec $n=1\,212$, $K=19$ retards et $\widehat\gamma_k=n^{-1}\sum_{t=k+1}^{n}(d_t-\bar d)(d_{t-k}-\bar d)$, elle calcule

$$
\widehat{\mathrm{Var}}(\bar d)
=\frac{1}{n}\left[
\widehat\gamma_0+2\sum_{k=1}^{19}\left(1-\frac{k}{20}\right)\widehat\gamma_k
\right].
$$

Dix-neuf est le nombre maximal de retards avec recouvrement direct des cibles quotidiennes. La persistance des chocs et les ajustements annuels peuvent créer une dépendance au-delà de ces retards. Cette sensibilité utilise les pertes appariées archivées du contraste principal. Elle ne sert ni à multiplier les tests ni à déclarer une confirmation sur des dates déjà consultées. Les comparaisons entre candidats sont exploratoires. Une confirmation doit figer un seul contraste avant de consulter des dates neuves. Une famille de contrastes confirmatoires demanderait un contrôle de multiplicité, par exemple Holm. [Diebold et Mariano, article original](https://doi.org/10.1080/07350015.1995.10524599) · [Forme QLIKE et limites des proxys](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf)

**Ce que mesure un diagnostic de stress.** La règle de stress utilise le 75ᵉ percentile de l’EWMA du train, connu à l’origine du calcul. On examine la moyenne et l’écart-type en points de volatilité annualisée, le ratio des moyennes de variance, puis la contribution des sous-estimations à la QLIKE, sur la grille principale et par régime. Un complément regarde la variation de la prévision aux franchissements de la coupure EWMA au sein de la même année. Le VIX retardé peut déjà avoir incorporé une partie du changement avant un franchissement EWMA. Une faible réaction le jour du seuil ne suffit donc pas à établir un retard. Les coefficients standardisés des Ridge décrivent des effets conditionnels au modèle. Les fenêtres sont corrélées, ce qui limite l’interprétation individuelle des coefficients. Les ablations à information et modèles appariés suffisent ici. En permutant les dates, on pourrait créer des suites artificielles et briser les relations entre variables. Aucune permutation ni attribution causale n’est nécessaire.

### 26.4 Comparaisons prêtes à lancer sous autorisation

| Étude | Variable effectivement modifiée | Méthode d’estimation et coût |
|---|---|---|
| HAR 1/5/22 | Un benchmark direct avec trois moyennes historiques de carrés quotidiens. Le VIX retardé est l’unique ajout de la seconde variante. | OLS sur le log de Y20, plus retransformation du devoir. Pour un carré nul, appliquer aux seuls prédicteurs HAR un plancher de $10^{-12}$ en rendement au carré avant le log. Le plancher évite le log de zéro, sans supprimer une séance ni modifier la cible. Compter les rendements nuls dans les origines communes. Dix fits. [Corsi, pp. 189–193](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf) |
| Ablation XGBoost | Même H1, puis H1 plus VIX. Un seul estimateur et un seul jeu de réglages par comparaison. | XGBoost 2.1.1 en CPU, 120 arbres, pas de 0,05, L2 égale à 1. Comparer 3 et 7 feuilles sur la validation 2019–2021 sans VIX. Seize fits XGBoost au total. Le mode groupé réutilise HAR sur les clés exactes. |
| Ablation Ridge direct | Même train et même log de Y20, une variante H1 et une variante H1 plus VIX. | Cinq ajustements prix seuls pour les cinq coupures historiques si le témoin direct avec VIX est réutilisable. Chaque variante estime son propre facteur de retransformation. |
| Ridge–GARCH | Passer de l’EWMA à l’ancre GARCH moyenne sur vingt pas. Garder les variables, la pénalisation et la retransformation. | Quatre calibrations GARCH préquentielles 2018–2021 à l’aide du filtre existant, cinq blocs suivants repris de l’archive. Après un premier préfixe de 252 rendements, seules les ancres calculées avec le passé de leur propre origine sont admises. Vingt-cinq fits Ridge sur support commun, dont le témoin direct. |
| Ridge sous QLIKE | Changer l’objectif d’ajustement des pentes pour le Ridge hybride avec VIX et ancre EWMA. | Standardisation et support identiques. La pénalité sur la moyenne vaut $100/n$ à chaque ajustement. Cinq fits, et contrôle du gradient existant. L’intercept est profilé analytiquement comme au §16.1. |
| Longueur du train | Fenêtres croissante, trois ans et cinq ans pour le Ridge direct et le niveau du VIX recalibré. | Vingt-quatre ajustements scalaires ou linéaires sur 2023–2026. La sélection se fait sur 2023. L’évaluation rétrospective se fait ensuite sur 2024–2026. |

**Pourquoi ces réglages XGBoost.** Les arbres apprennent une correction du log de Y20 relativement à l’EWMA, comme le boosting historique. À chaque ajout, la perte quadratique sur l’échelle logarithmique donne un gradient proportionnel au résidu et une Hessienne unitaire par ligne. Le minimum de 30 unités de Hessienne impose donc, ici, au moins 30 lignes par feuille. Les seuils sont recherchés parmi au plus 255 classes par variable continue. L’algorithme agrandit d’abord la feuille dont la scission réduit le plus l’objectif régularisé, jusqu’au maximum de 3 ou 7 feuilles. La pénalité L2 réduit la valeur attribuée à chaque feuille. Le pas de 0,05 limite l’effet de chaque arbre, avec 120 itérations figées et sans sous-échantillonnage. Ce petit écart de capacité suffit à poser la question du VIX sans rechercher le meilleur réglage sur le test. Le protocole sélectionne le nombre de feuilles sur les variables de prix seules et le garde ensuite pour les deux variantes.

**Pourquoi l’EWMA comme ancre initiale.** Elle a un coefficient fixé et son état se met à jour au fil des séances. Elle ne demande pas de réestimer des paramètres GARCH pour chaque prévision historique en apprentissage. Rien ne garantit qu’elle soit meilleure. Pour tester GARCH, le code estime les paramètres chaque année avec les rendements qui précèdent la coupure, puis met à jour l’état quotidien avec les rendements observés. Il prend ensuite la moyenne des vingt variances conditionnelles futures du §6.2. Pour apprendre la correction à la coupure suivante, il utilise cette ancre archivée à chaque date et les seules cibles mûres. Il applique le même filtre de disponibilité aux cinq Ridge comparés. En début d’échantillon, toutes les variantes Ridge perdent les mêmes lignes faute d’ancre GARCH suffisamment ancienne. Les références EWMA, GARCH et VIX recalibré conservent leurs prévisions évaluées sur les mêmes dates.

**Pourquoi deux pertes.** L’erreur quadratique sur $z_t=\log(Y_{20,t}/b_t)$ apprend une correction relative, tandis que QLIKE évalue la variance positive en niveau. Avec une forme apprise $g$ et un résidu $\varepsilon=\log(Y_{20}/b)-g(X)$, la retransformation exacte conditionnelle contient $\mathbb E[\exp(\varepsilon)\mid X]$. Le devoir emploie sa moyenne empirique globale, estimée sur le train. Elle est pertinente comme calibration globale, et minimise exactement la QLIKE du train à prévision de forme fixée. Elle ne suit pas une dispersion conditionnelle qui change avec $X$. L’autre estimateur optimise également les pentes sous QLIKE. La pénalité $100/n$ rapproche les objectifs parce qu’autour d’une erreur logarithmique nulle QLIKE est une demi-erreur quadratique au deuxième ordre. [Dérivation et noyau](#161-une-comparaison-contrôlée-de-lobjectif-dapprentissage)

Le succès d’une variante contre le VIX recalibré s’examine d’abord en QLIKE sur les deux grilles, par année et avec son intervalle apparié. Le premier contrôle utile, HAR avec et sans VIX, fournit une référence interprétable sans modèle complexe supplémentaire. Un seul test économique, SPY–cash et règle de taille existante, est justifié à condition qu’un candidat à support complet améliore le témoin VIX sur les deux grilles, sur au moins quatre années sur cinq et avec un intervalle principal à borne basse positive. Ces critères servent à décider d’une étude exploratoire, jamais à certifier un gain de portefeuille. Si plusieurs candidats satisfont ces critères, la priorité va à HAR avec VIX, puis au Ridge–GARCH avec VIX, au Ridge QLIKE, puis à XGBoost avec VIX. La fenêtre évaluée sur 2024–2026 a un support différent des 61 blocs. Aucun nouveau candidat ne dispose d’un résultat de marché admissible dans la présente révision.

```bash
python run.py --etude-modeles har --donnees /chemin/reproduction --autorisation /chemin/recu_etude.json
```

Le lanceur vérifie le reçu d’usage distinct et les empreintes des trois captures, des prévisions datées et des clés avant les ajustements. Remplacer `har` par `fenetres`, `direct`, `xgboost`, `garch` ou `qlike` pour la question correspondante. Le mode XGBoost requiert XGBoost 2.1.1 dans l’environnement de cette étude. Les tests exécutent les estimateurs OLS, Ridge, QLIKE et XGBoost sur des valeurs techniques. Le raccordement préquentiel emploie une doublure de la calibration avec le vrai filtre GARCH. La reproduction de la remise vérifie séparément le solveur historique sur marché. Les nouvelles comparaisons attendent leurs entrées de marché. [Module d’étude](src/course_research/model_studies.py) · [Protocole technique](results/protocole.json) · [Contrôles synthétiques](tests/test_contract.py) · [Contrôle de la portée du reçu](tests/test_original_data.py)

### 26.5 Lectures qui justifient le protocole

| Article et passages vérifiés | Données, cible et comparaison | Leçon pour cette étude |
|---|---|---|
| Corsi (2009), §3, tableau 5, note 16 | USD/CHF et futures S&P 500 et T-Bond, mesures réalisées intrajournalières. Évaluation quotidienne, hebdomadaire et bihebdomadaire agrégée, AR contre HAR et ARFIMA, HAR réestimé chaque jour sur 1 000 observations. Le paramètre de mémoire d’ARFIMA utilise l’échantillon complet dans cette comparaison. | HAR bat les AR courts et se rapproche d’ARFIMA. Trois fréquences suffisent pour un témoin lisible. Nos carrés de clôture et notre Y20 sont une autre mesure. [Article, DOI 10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001) |
| Christensen, Siggaard et Veliyev (2023), §§3, 5, tableaux 6–7 et annexe A.4 | 29 titres du DJIA entre 2001 et 2017, RV quotidienne sur rendements à cinq minutes. À un mois, moyenne de 22 RV. Découpage 70/10/20, schémas fixe ou roulant selon l’estimateur, HAR et algorithmes régularisés, arbres et réseaux. | L’information enrichie améliore certains modèles. Dans le tableau mensuel, la forêt à entrées HAR est proche du HAR, puis son écart s’améliore avec des entrées enrichies. Cela justifie d’isoler l’information VIX de l’algorithme. [Version auteur](https://arxiv.org/html/2601.13014v1) · [Version publiée](https://doi.org/10.1093/jjfinec/nbac020) |
| Branco, Rubesam et Zevallos (2024), résumé éditeur et manuscrit auteur | Dix indices entre 2000 et 2021. Prévisions de RV quotidienne, hebdomadaire et mensuelle à partir d’historiques de RV, rendements et variables macroéconomiques. Comparaison linéaires, non-linéaires et HAR avec évaluations hors échantillon. | L’amélioration par information supplémentaire et la sous-estimation en forte volatilité sont des leçons utiles. La domination statistique générale des modèles non linéaires n’est pas observée. La documentation retenue ici ne certifie pas tous les réglages de l’article final. [Article](https://doi.org/10.1016/j.jempfin.2024.101524) · [Manuscrit auteur](https://ssrn.com/abstract=4445161) |
| Kılıç (2025, révision de septembre 2026), §§3.3, 4 et 5 | SPX 1996–2025 sur cinq minutes et 40 actions dans l’extension. Cible $100\sqrt{RV_{t+h}}$ pour une seule séance, aux délais 1, 5 et 22. Prévisions récursives à partir de 2006, fenêtres croissante et dix ans, cibles purgées. HAR, ARFIMA, régimes, XGBoost et réseaux. | L’ordre des modèles change avec le délai, avec ARFIMA souvent en tête à 22 jours. Notre moyenne des vingt prochaines séances demande un résultat propre. La purge par maturité et le diagnostic des fenêtres sont transférables. [Révision FEDS](https://doi.org/10.17016/FEDS.2025.061r1) |
| Bekaert, Xu et Ye (2026), introduction, section de validation et disponibilité | Mois de variance réalisée à partir de données haute fréquence. États-Unis, Allemagne et Japon en 1992–2019, puis sept pays et zone euro sur le support commun 2000–2019. 320 spécifications initiales, validation chronologique et fenêtres roulantes en robustesse. | Leur HAR logarithmique avec information implicite figure parmi les modèles compétitifs. Il justifie le témoin HAR avec VIX et une comparaison à information commune. Leurs données restreintes et leur horizon mensuel ne sont pas ceux du devoir. [Article en ligne du 16 novembre](https://doi.org/10.1016/j.ijforecast.2026.09.002) |
| Puke et Schweikert (2026), §§2.1, 3.3, tableau 2 | 28 actions Dow Jones, RV à cinq ou une minute. Prévisions hors échantillon 2012–2023 à un jour, une semaine ou un mois, fenêtres de 250 à 2 000 jours. HAR et SHAR ajustés sous QLIKE et sous MSE. | Le tableau donne 491 gains sur 504 cas pour HAR à cinq minutes sous QLIKE. Les cas partagent leurs données. Le résultat motive un seul test d’objectif sur notre Ridge. H5 fournit un contrepoint empirique. [Article](https://doi.org/10.1002/for.70114) |
| Patton (2011), équations 5–6, propositions 3–4 | Travail sur le classement de prévisions de variance à partir de proxys bruités. Cas empiriques et conditions sur le biais conditionnel du proxy. La théorie concerne la perte, indépendamment de notre chronologie d’apprentissage. | QLIKE cible la moyenne conditionnelle du proxy et possède une propriété de classement sous hypothèses. Elle motive la métrique principale. [Article auteur](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) |
| Diebold et Mariano (1995), introduction et variance de long terme | Méthode générale sur deux séries de prévisions appariées, avec pertes possiblement asymétriques et erreurs dépendantes. Horizon, cible et validation sont ceux de la comparaison étudiée. | Comparer les pertes date par date et tenir compte de leurs covariances. Garder une seule sensibilité HAC, avec le bootstrap historique pour l’oral. [Article](https://doi.org/10.1080/07350015.1995.10524599) |
| Guyon et Lekeufack (2023), résumé, résultats sur la mémoire et support auteur | Chemins de rendements d’indices et cibles de volatilité implicite d’une part, de volatilité réalisée journalière future d’autre part. Régressions sur mémoires signées et quadratiques, puis un modèle dynamique pour smiles SPX/VIX. | Les contributions du chemin motivent les colonnes d’amplitude et de signe. La volatilité implicite courante expliquée et le risque futur prédit sont deux exercices distincts. Aucune réplication du modèle dynamique. [Article](https://doi.org/10.1080/14697688.2023.2221281) · [Support de l’auteur](https://cdar.econ.berkeley.edu/sites/default/files/risk_lekeufack.pdf) |
| Moreira et Muir (2017), §I.B, équations 1–2 et tableau IV | Rendements mensuels de facteurs. Poids basé sur l’inverse de la variance réalisée du mois passé. Analyse Sharpe, utilité et sensibilité aux coûts. | Justifie un test de taille à risque variable. Notre règle utilise l’inverse de la **volatilité prévue**, des bornes sans levier et SPY. C’est une adaptation du principe. [Article](https://doi.org/10.1111/jofi.12513) |
| Harvey et al. (2018), méthodologie et performance | Plus de 60 actifs avec données journalières remontant, pour certains, à 1926. Exposition pilotée par une estimation de volatilité à mémoire passée, comparaison à une exposition fixe. Sharpe surtout aidé pour actions et crédit, extrêmes réduits plus largement. | Vérifier le budget de risque, les frais et la rotation, puis examiner le Sharpe. Leurs résultats d’univers, de levier et de rééquilibrage diffèrent du SPY–cash du cours. [Article](https://doi.org/10.3905/jpm.2018.45.1.014) · [Texte des auteurs](https://www.man.com/insights/the-impact-of-volatility-targeting) |
| Cederburg et al. (2020), §§3–4, tableaux 1 et 5 | 103 stratégies, rendements excédentaires mensuels, comparaison des stratégies gérées et d’origine. Exemple de préfixe de 120 mois puis réestimation croissante en temps réel. | Les gains de Sharpe et d’équivalent certain ne sont pas systématiques en implémentation réelle. Expliquer les résultats défavorables de notre période unique et conserver le VIX recalibré comme témoin. [Article](https://doi.org/10.1016/j.jfineco.2020.04.015) |

## 27. Contrôles finaux et portée de la remise

### Mesurer l’objet prédit

Sur une fenêtre de vingt rendements, notons $\bar r_t$ sa moyenne et $s_{20,t}^{\,2}$ sa variance centrée avec dénominateur 20. Développer chaque carré centré fait apparaître la relation suivante.

$$
\begin{aligned}
s_{20,t}^{\,2}
&= \frac{1}{20}\sum_{h=1}^{20}\bigl(r_{t+h}-\bar r_t\bigr)^2 \\
&= Y_{20,t}-\bar r_t^{\,2},\\[4pt]
Y_{20,t}
&= \frac{19}{20}\,s_{19,t}^{\,2}+\bar r_t^{\,2}.
\end{aligned}
$$

La dernière ligne utilise la variance $s_{19,t}^{\,2}$ à dénominateur 19. L’unité de ces quantités est le rendement décimal au carré par séance. Le développement local sur 1 200 origines mûres avant janvier 2022 a comparé les deux lectures annualisées. La différence est positive au dénominateur 20 et peut compter pendant une suite de mouvements de même sens. Les sorties agrégées de ce diagnostic local sont conservées dans le dossier du lot. La cible historique Y20 est inchangée. Ajuster le même Ridge quadratique sur le log de la racine annualisée de Y20 ferait une transformation affine de l’ajustement. Une comparaison supplémentaire demanderait de préciser l’objet estimé et la retransformation.

### Lire les trois contrastes

| Question | Ce que les preuves permettent de dire |
|---|---|
| Le VIX aide-t-il le même modèle ? | Le Ridge hybride gagne 0,015741 en QLIKE sur 61 origines, dont 37 favorables. L’intervalle descriptif par blocs va de 0,00319 à 0,02837. Le gain moyen quotidien a le même signe et le diagnostic HAC local à 19 retards comprend de justesse zéro. |
| Le ML améliore-t-il le VIX recalibré ? | Le Ridge direct gagne 0,001398 en QLIKE sur 61 dates puis perd 0,004149 sur la grille quotidienne. Les résultats appariés et le comportement en stress justifient le VIX recalibré comme témoin. |
| La prévision améliore-t-elle une décision ? | Le contrôle SPX compare des écarts au budget de 10 %. Le gain du Ridge vaut environ 0,013 point et son intervalle inclut zéro. Les deux backtests locaux ont été reproduits séparément et leurs sorties retrouvent celles du notebook archivé. Leurs conclusions restent exploratoires et leurs données d’exécution sont locales. |

Le ratio de moyennes prévu sur réalisé dépend du support. Certains Ridge prévoient en moyenne environ 25 % de variance en plus sur la grille principale. Ce ratio n’est ni un écart de 25 points de volatilité ni une preuve de biais à toutes les origines. Les pertes de stress et la dispersion donnent des informations complémentaires, notamment pour la forêt et le boosting. [Agrégats appariés](results/historique.json) · [Grille quotidienne](results/grille_dense_historique.json) · [Budget de risque](results/budget_risque_spx.json)

### Clôture de la finalisation

La purge des fenêtres a été vérifiée indépendamment dans les clés du CSV attesté. En technique, le code refuse une maturité égale ou postérieure à la première coupure avant de sélectionner la fenêtre. La capture actuelle permet trois ans et cinq ans sur le support commun à partir de 2023. Les accès existants ont refusé les requêtes d’indices chez Massive. Le symbole SPX chez Tiingo correspond à Spenda Limited, tandis que SPY est identifiant de l’ETF et VIX est absent. Aucun export institutionnel de l’indice de prix étendu ni accord documenté pour de nouveaux fits sur les captures d’origine n’a été trouvé. Les six comparaisons de marché supplémentaires sont donc ouvertes avec zéro nouveau fit. La remise reprend les résultats historiques. [Clôture par expérience](results/etudes_finales.json) · [Inventaire et accès](data/README.md)

Les contrôles indépendants ont reconstruit Y20 du 3 janvier 2022 à partir des vingt rendements qui suivent l’origine, confirmé la maturité au 1er février et retrouvé la QLIKE moyenne du Ridge avec VIX à partir de ses prévisions attestées. Le flux SPY–cash a été reconstruit à l’octet près. Dans un clone propre de GitHub, le lanceur et le notebook final ont chacun reproduit intégralement l’expérience historique sur les captures locales d’origine, avec Conda et OpenBLAS à un thread. Ils ont retrouvé les 61 origines espacées, les 1 212 origines quotidiennes, les mêmes prévisions à l’octet près et les mêmes sorties, hors durées. Les 104 tests ont réussi. Les 15 graphiques du mode consultation ont été régénérés à l’identique et le recalcul local a produit 16 graphiques. [Audit final](results/verification_finale.json) · [Preuve historique](results/reproduction_remise.json)

| Élément | Fichier producteur ou preuve |
|---|---|
| Clôtures, cible, origines et coupures | [data.py](src/volatility_ml/data.py) et [clés attestées](results/cles_historiques.json) |
| Modèles, ancrages et pertes | [models.py](src/volatility_ml/models.py), [garch.py](src/volatility_ml/garch.py) et [pipeline.py](src/volatility_ml/pipeline.py) |
| Fenêtres, ablations, HAR, calibration et diagnostics | [model_studies.py](src/course_research/model_studies.py), [qlike_ridge.py](src/course_research/qlike_ridge.py), [development.py](src/course_research/development.py) et [preuves](src/course_research/evidence.py) |
| Allocation, taux et exécution | [risk_budget.py](src/course_research/risk_budget.py), [portfolio.py](src/course_research/portfolio.py), [multi_asset.py](src/course_research/multi_asset.py) et [spy_cash_capture.py](src/course_research/spy_cash_capture.py) |
| Restitution | [run.py](run.py), [notebook](projet.ipynb) et [build des slides](presentation/build.py) |

Le protocole historique sous Apple Silicon est documenté avec OpenBLAS. Pour l’étude XGBoost, utiliser un environnement compatible avec XGBoost 2.1.1 et vérifier ce module séparément. XGBoost reste optionnel pour la consultation et la reproduction historique. [Environnement historique](environment.yml) · [Dépendances communes](requirements.txt)
