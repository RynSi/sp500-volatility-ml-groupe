# Comprendre et défendre l’expérience de prévision du risque S&P 500

Version consolidée du 2 décembre 2026. Les résultats financiers publiés ici viennent de la même capture de marché que le projet initial. La courbe implicite à plusieurs maturités reste un protocole de recherche préparé.

## 1. La question financière exacte

**Après observation de la clôture du S&P 500, peut-on mieux prévoir l’amplitude moyenne de ses mouvements pendant les vingt séances suivantes que par une mesure historique simple ?**

Trois questions se succèdent. La persistance des fluctuations justifie-t-elle une référence EWMA ou une dynamique GARCH ? Des variables historiques et une régression améliorent-elles cette référence ? Une information issue des options, le VIX, ajoute-t-elle quelque chose au même modèle historique ? Le contraste principal annoncé avant les scores répond à cette dernière question : comparer deux Ridge hybrides qui ne diffèrent que par la présence du VIX.

Prévoir une forte amplitude ne prévoit pas une baisse. Une hausse de 3 % et une baisse de 3 % ont toutes deux une amplitude importante. Une erreur de prévision du risque n’est pas une perte monétaire de trading. Le projet mesure des prévisions ; il ne possède ni règle d’investissement évaluée, ni coûts de transaction, ni rendement net.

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

Pour les comparaisons numériques, le contrôle fixe une tolérance relative de $10^{-8}$ et absolue de $10^{-12}$, ramenée à $10^{-14}$ pour MAE et RMSE sur l’échelle de variance quotidienne. Ces seuils sont bien inférieurs à la précision des résultats présentés et laissent une marge aux arrondis flottants. Les preuves historiques sous Conda/OpenBLAS étaient plus fortes et donnaient des octets identiques sur les prévisions et la sélection. Le lanceur actuel signale les divergences au lieu d’en déduire une reproduction. Sa ligne de commande retourne un code de sortie non nul si le calcul est terminé mais que la concordance reste incomplète. Quand l’attestation de clés manque, il indique que les clés restent sans preuve. Le contrôle actuel compare clés, maturités et résultats agrégés appariés. Il ne certifie pas chaque valeur individuelle de prévision.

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

**Comparaison de marché à réserver.** Avec des droits établis, comparer deux modèles avec les mêmes variables historiques, le même VIX retardé comme ancrage, les mêmes lignes mûres et la même pénalité sur la moyenne d’apprentissage. Seule la perte qui estime les pentes change. Garder VIX recalibré seul comme référence externe. Les périodes déjà étudiées ne peuvent fournir qu’un diagnostic exploratoire. Les résultats disponibles justifient de garder ce noyau hors du protocole principal avant toute évaluation propre.

### 16.2 La répartition des mouvements sur vingt séances

**Question.** À amplitude quadratique passée donnée, un mois où quelques séances concentrent les mouvements annonce-t-il le même risque qu’un mois où les mouvements sont répartis ? Les fenêtres de 5, 20 et 60 séances captent déjà des différences de récence. La part baissière distingue le signe et la mémoire signée pondère la trajectoire. Il reste à tester si la répartition des valeurs absolues à l’intérieur de la fenêtre apporte quelque chose après ces contrôles.

**État des travaux.** La recherche dans les modules, configurations et rapports du devoir et du laboratoire a retrouvé les amplitudes au carré, les mémoires de signe, la part baissière, des diagnostics latents et des références à la quarticité. Elle n’a pas identifié cette comparaison de deux Ridge directs sur SPX avec le ratio ci-dessous. Le constat porte sur les fichiers inspectés.

| Lecture | Données, cible et témoin | Conséquence pour cette comparaison |
|---|---|---|
| [Ghysels, Santa-Clara et Valkanov, §§1.1, 1.3, 2.2 et tableau 3](https://rady.ucsd.edu/_files/faculty-research/valkanov/predicting-volatility.pdf) | Indice Dow Jones et actions américaines. Prédicteurs aux fréquences quotidienne et cinq minutes. Prévision de volatilité sur une à quatre semaines, comparaison en MSE face à un modèle ARFI de référence. | Les auteurs trouvent une information utile dans les valeurs absolues. Nous construisons un rapport entre moments sur des clôtures quotidiennes. L’article ne mesure pas ce rapport. |
| [Christensen, Siggaard et Veliyev, §§3, 5 et tableaux 6–7](https://arxiv.org/html/2601.13014v1) | Constituants du DJIA et variances journalières calculées avec des rendements à cinq minutes. L’horizon mensuel vise la moyenne de 22 variances. Les tableaux comparent les MSE relatives dans deux ensembles d’entrées. | L’intérêt des arbres change lorsque les variables changent. Ici, on maintient l’algorithme pour isoler l’apport de la variable. |
| [Kilic, révision 2026, §§3.1–3.3](https://www.federalreserve.gov/econres/feds/files/2025061r1pap.pdf) | SPX et 40 actions. Volatilité quotidienne issue de données à cinq minutes. La cible à délai 22 est la volatilité d’une seule journée. Les témoins comprennent HAR et ARFIMA. | Y20 moyenne vingt séances clôture à clôture. Les classements empiriques de l’article ne répondent pas à la question du devoir. |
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

**Vérification de la dernière révision.** L’extraction dense correspond à l’évaluation dont le SHA256 figure dans l’attestation. Les dix-sept cellules du cahier ont été exécutées en copie sans données de marché, avec l’attestation présente puis absente. La lecture des résultats de reproduction a également été exécutée avec une doublure issue de l’évaluation historique. Douze graphiques sont intégrés dans le fichier partagé. Les 75 tests vérifient notamment le raccord des deux grilles et le refus d’ajuster le modèle enrichi lorsque les références dérivent. Les ajustements réels de ce contrôle utilisent des tableaux algébriques. L’extension sur la capture de marché reste conditionnée à l’autorisation couvrant cet usage.
