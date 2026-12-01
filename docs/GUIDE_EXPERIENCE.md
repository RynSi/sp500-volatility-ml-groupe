# Comprendre et défendre l’expérience de prévision du risque S&P 500

Guide pédagogique du 1 décembre 2026. Les nombres proviennent des résultats locaux archivés ; la rédaction de ce guide n’a effectué aucun nouveau calcul, entraînement ou test. Le guide distingue le protocole principal, son extension de développement et les corrections documentées par l’audit scientifique.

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

Par exemple, passer de 100 à 101 donne un rendement simple de 1 %, et un rendement logarithmique de log(1,01), légèrement inférieur à 0,01. Les logarithmes permettent d’additionner les rendements de plusieurs périodes pour retrouver le logarithme du rapport des prix. Le modèle ne confond cependant pas le carré de cette somme avec la somme des carrés.

La cible est :

$$
Y_t=\frac1{20}\sum_{h=1}^{20}r_{t+h}^{,2}.
$$

Le rendement de t n’entre pas dans cette cible. Le premier est celui entre C_t et C_(t+1) ; le dernier est celui entre C_(t+19) et C_(t+20). Il faut donc **vingt et une clôtures** pour construire vingt rendements. La date de maturité du label est la vingtième séance après l’origine.

Ce n’est pas une variance empirique centrée. En notant la moyenne des vingt rendements r̄, on obtient :

$$
\frac1{20}\sum_{h=1}^{20}r_{t+h}^{,2}
=\frac1{20}\sum_{h=1}^{20}(r_{t+h}-\bar r)^2+\bar r^{,2}.
$$

Pour le démontrer, développer le carré de r−r̄, puis utiliser la somme des écarts à la moyenne, qui vaut zéro. La cible contient donc aussi le carré de la moyenne réalisée. Au niveau conditionnel, le même principe donne E[r²|information] = Var(r|information) + E[r|information]².

La présentation en points de volatilité annualisée est :

$$
\sigma_t^{ann}=100\sqrt{252Y_t}.
$$

Le facteur 252 est une convention de séances par année. Cette transformation sert à lire l’ordre de grandeur ; elle ne transforme pas Y_t en volatilité latente exactement observée. La variance du rendement cumulé sur vingt séances ferait intervenir les covariances entre rendements, si elles ne sont pas nulles.

**Lien avec le code.** [data.py](../src/volatility_ml/data.py), fonction `make_panel`, calcule les rendements, les variables, `label_end` et `y`. La moyenne mobile de carrés décalée de vingt lignes correspond à la formule strictement future sur le calendrier conservé.

## 3. Données observées et transformations construites

Les détails de provenance sont dans [data/README.md](../data/README.md). L’audit d’entrée du résultat principal constate **2 512 séances**, du **1 décembre 2016 au 30 novembre 2026**.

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

**Code.** [download_data.py](../scripts/download_data.py) acquiert une capture sans écraser un dossier existant. [data.py](../src/volatility_ml/data.py), fonctions `read_series` et `load`, vérifie les dates, les séances et le rapprochement VIX. Les sources et limites ne disparaissent pas lorsque ces contrôles passent.

## 4. Pourquoi ces variables explicatives ?

Une **feature** est une colonne d’entrée ; un modèle est la règle qui apprend à combiner ces colonnes. Une variable économiquement plausible peut être redondante ou trop bruitée pour améliorer un score futur. Chaque ajout est donc confronté à une variante qui conserve les autres éléments du protocole.

### 4.1 Amplitudes historiques à cinq, vingt et soixante séances

Pour m dans {5,20,60} :

$$
RV_{m,t}=\frac1m\sum_{k=0}^{m-1}r_{t-k}^{,2},
\qquad x_{m,t}=\log RV_{m,t}.
$$

Le log de RV5 décrit une intensité récente, sensible à un changement rapide. RV20 représente un niveau d’environ un mois et fournit aussi une prévision naïve séparée en niveau. RV60 aide à distinguer un choc bref d’un régime élevé persistant. Le logarithme réduit les différences d’échelle entre épisodes et permet des corrections multiplicatives ; ce choix ne garantit pas la normalité des erreurs.

Les trois fenêtres se recouvrent : elles ne constituent pas trois sources indépendantes. Cette redondance motive une comparaison entre OLS et Ridge. Ajouter toutes les différences entre ces mêmes colonnes ne créerait pas automatiquement de nouvelle information.

Le projet nomme **H0** ce paquet de trois log-amplitudes. Il reprend l’idée de mémoires multiples associée au HAR de Corsi, mais ne calcule pas la variance réalisée intrajournalière du papier original. Ici, RV est une notation de moyennes de carrés quotidiens ; le projet est une adaptation de l’idée multi-échelle.

### 4.2 Fraction de l’énergie provenant des baisses : downside20

$$
D_t=\frac{\sum_{k=0}^{19}r_{t-k}^{,2}\mathbf1_{\{r_{t-k}<0\}}}
{\sum_{k=0}^{19}r_{t-k}^{,2}}.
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

Le [dictionnaire](../research/FEATURE_DICTIONARY.md) et le [registre des hypothèses](../research/FEATURE_RESEARCH_REGISTRY.md) détaillent aussi les alternatives réservées : OHLC, maturités implicites, PCA et modèles plus complexes. Elles ne sont pas considérées comme exécutées.

## 5. Hypothèses : ce que le modèle suppose réellement

Les références EWMA et GARCH supposent une moyenne conditionnelle des rendements nulle pour interpréter le second moment comme variance. Cette hypothèse est une approximation de modèle, pas l’affirmation que chaque échantillon de rendements a une moyenne exactement nulle.

Les régressions supposent qu’une relation estimée dans le passé reste assez utile pendant l’année suivante. La réestimation annuelle permet une évolution des coefficients ; elle ne garantit pas l’absence de rupture pendant l’année. Le smearing global suppose qu’une correction résiduelle commune constitue une approximation raisonnable du passage log→niveau.

Les diagnostics de développement du fichier [export de l’audit dans resultats_groupe.json](resultats_groupe.json) ne permettent pas d’affirmer que les rendements sont indépendants : Ljung–Box à dix retards rejette l’absence de corrélation sur les rendements et leurs carrés selon son approximation classique ; ARCH-LM relève une dynamique des carrés après retrait d’une moyenne constante. Le développement comprend 1 200 lignes, un skew de −1,1402 et un excès de kurtosis de 21,5066. Ces observations motivent la prudence sur les queues et les approximations asymptotiques. Une p-valeur stockée à 0,0 pour les carrés signifie ici une limite de représentation numérique, pas une probabilité mathématiquement nulle.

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

**Estimation effective.** Le code [garch.py](../src/volatility_ml/garch.py) minimise une quasi-log-vraisemblance gaussienne négative, à une constante près :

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

C’est une moyenne des ratios, généralement différente de mean(Y)/mean(f). Le code [models.py](../src/volatility_ml/models.py), fonction `fit_multiplier`, applique cette formule à EWMA et VIX. Le facteur est renouvelé chaque année sur le passé mûr. Être optimal sur ce passé n’assure pas une amélioration future : EWMA recalibrée fournit ici un contre-exemple.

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

Les constructeurs et le retour en niveau sont dans [models.py](../src/volatility_ml/models.py). Les grilles, le retard VIX et les constantes se trouvent dans [experiment.json](../configs/experiment.json).

## 7. Un exemple synthétique calculable à la main

Les nombres de cette section sont **inventés pour enseigner**, et ne représentent pas une date réelle. Ils ne servent ni à choisir un modèle ni à compléter les résultats.

### 7.1 Construire une cible et une variable historique

Imaginons vingt rendements futurs : dix égaux à +0,01 et dix à −0,02. Alors :

$$
Y=\frac{10(0{,}01)^2+10(-0{,}02)^2}{20}
=\frac{0{,}001+0{,}004}{20}=0{,}00025.
$$

L’échelle annualisée vaut 100√(252×0,00025), soit environ 25,10 points de volatilité. Cette cible sera inconnue à l’origine ; on la reconstruit uniquement après les vingt séances.

Si une **fenêtre passée distincte** contient les mêmes tailles de mouvements, sa part baissière vaut 0,004/(0,004+0,001)=0,8. Ce nombre provient alors du passé, pas de la cible future. Intervertir les deux fenêtres ferait une fuite d’information.

### 7.2 Actualiser EWMA, puis lire QLIKE

Supposons u_(t−1)=0,0001 et r_t=−0,02. L’état après clôture devient :

$$
u_t=0{,}94\times0{,}0001+0{,}06\times0{,}0004
=0{,}000118.
$$

On n’utilise aucun des vingt futurs rendements pour ce calcul. Une fois Y=0,00025 observé, comparons deux prévisions inventées f_A=0,0002 et f_B=0,000125 :

$$
\ell(Y,f_A)=1{,}25-\log(1{,}25)-1\approx0{,}026856,
$$

$$
\ell(Y,f_B)=2-\log2-1\approx0{,}306853.
$$

La prévision B sous-estime davantage et reçoit une perte plus élevée. Les valeurs sont des scores sans dimension, pas des euros perdus.

### 7.3 Voir un Ridge et son smearing sans boîte noire

Prenons deux lignes d’apprentissage, une entrée déjà standardisée x=−1,+1 et une correction cible z=−log2,+log2. Avec α=2 en convention de somme :

$$
J(b)=(-\log2+b)^2+(\log2-b)^2+2b^2.
$$

La constante optimale vaut zéro par symétrie. Dériver donne 8b−4log2=0, donc b=(log2)/2. Sur les deux lignes, les résidus sont −(log2)/2 et +(log2)/2. Ainsi :

$$
S=\frac{2^{-1/2}+2^{1/2}}2=\frac3{2\sqrt2}.
$$

À une origine d’entrée x=+1 et d’état u, la prévision reconstruite est :

$$
f=u\exp(b)S=u\sqrt2\,\frac3{2\sqrt2}=1{,}5u.
$$

La cible d’apprentissage à cette entrée valait 2u. La pénalité a contracté la correction ; le smearing rétablit une échelle moyenne sans annuler cette contraction conditionnelle. Avec n=2 et α=2, la pénalité moyenne est bien 1.

### 7.4 Distinguer premier pas et horizon GARCH

Prenons ω=0,000002, α=0,10, β=0,85, h_t=0,0001 et r_t²=0,0004. Alors :

$$
h_{t+1|t}=0{,}000002+0{,}10\times0{,}0004
+0{,}85\times0{,}0001=0{,}000127.
$$

La persistance vaut 0,95 et h̄=0,000002/(1−0,95)=0,00004. Le deuxième pas vaut 0,000002+0,95×0,000127=0,00012265. Le choc élève le premier pas, puis le modèle prévoit un rapprochement du niveau de fond. La prévision Y20 moyenne ces vingt pas ; elle n’égale pas nécessairement 0,000127.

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

**Code et protocole.** [annual_folds dans data.py](../src/volatility_ml/data.py), [select/predict_folds/summarize dans pipeline.py](../src/volatility_ml/pipeline.py), [méthodologie figée](../research/METHODOLOGY.md).

## 9. Évaluer les prévisions avec des pertes appariées

### 9.1 QLIKE, le critère principal

Pour Y>0 et f>0 :

$$
\ell(Y,f)=Y/f-\log(Y/f)-1.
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

Les valeurs sont lues dans [évaluation agrégée](resultats_groupe.json). Les origines principales vont du **3 janvier 2022 au 15 octobre 2026** ; le diagnostic quotidien s’étend jusqu’au 30 octobre 2026 avec des labels mûrs au plus tard le 30 novembre.

| Prévision | QLIKE ↓ | Erreur absolue annualisée en points ↓ | R² MSE face à EWMA ↑ |
|---|---:|---:|---:|
| RV20 passé | 0,328264 | 4,420811 | 0,090284 |
| EWMA brute | 0,298214 | 4,647843 | 0,000000 |
| EWMA recalibrée | 0,321291 | 7,040572 | −1,306373 |
| GARCH, moyenne de vingt pas | 0,213294 | 4,584442 | −0,600337 |
| VIX retardé brut | 0,219226 | 5,035787 | 0,448546 |
| VIX recalibré | 0,203359 | 4,667055 | 0,473164 |
| Ridge H0 hybride | 0,244705 | 5,204858 | 0,161870 |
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

## 11. Extension H13 : le passé améliore-t-il un modèle déjà ancré sur VIX ?

Le résultat principal ne répond pas à la question réciproque. Ajouter VIX à un modèle historique peut aider sans que l’ajout d’un historique détaillé batte un VIX déjà recalibré. L’extension formule cette réciproque sur le **développement 2019–2021**, après consultation des résultats principaux ; elle ne sert pas à sélectionner un nouveau finaliste.

### 11.1 Reprise du noyau de mémoire, adaptation du problème

Le noyau [h13_memory.py](../src/course_research/h13_memory.py) est extrait de la copie exécutée H13 du laboratoire personnel, avec attribution et empreinte source dans le fichier. Pour H dans {5,60}, il utilise une profondeur **252** et :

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

Les valeurs sont dans [export de développement dans resultats_groupe.json](resultats_groupe.json), avec [protocole](../research/DEVELOPMENT_EXTENSION_PROTOCOL.md) et [compte rendu](../research/DEVELOPMENT_EXTENSION_RESULTS.md). Les opérations financières du lot sont bornées à 2021. Le lecteur lit les fichiers bruts complets et les hache avant de conserver ce passé ; cela ne signifie pas que des observations ultérieures entrent dans les fits ou scores de l’extension.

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

L’audit a réappris uniquement le Ridge H1 sur les mêmes lignes mûres, avec pénalité **moyenne fixe de 1** ; α vaut donc 251, 503 puis 756. Les prévisions EWMA et GARCH ont été reprises de l’extension. Trois fits supplémentaires, documentés dans [export de l’audit dans resultats_groupe.json](resultats_groupe.json), produisent :

| Période | Ridge corrigé | H4 corrigé | Ancien H4 | GARCH repris |
|---|---:|---:|---:|---:|
| 2019 | 0,475153 | 0,403537 | 0,388354 | 0,372104 |
| 2020 | 1,527964 | 1,813973 | 1,901155 | 1,976081 |
| 2021 | 0,347406 | 0,250647 | 0,257960 | 0,251537 |
| 37 origines | 0,807081 | 0,853642 | 0,881113 | 0,899819 |

La correction ne doit pas être jugée à son effet sur le score, mais à l’absence de sélection future de son hyperparamètre. Sa moyenne QLIKE améliore l’ancien H4, mais **H4 corrigé perd contre son Ridge corrigé** : 0,853642 contre 0,807081. Il reste aussi légèrement derrière V0 recalibré, 0,850733, sur les mêmes 37 origines. Il fait mieux que GARCH et EWMA en moyenne, mais pas mieux que tous ses composants. Il n’existe donc aucune raison de promouvoir la combinaison sur cette seule preuve.

La version corrigée est une intervention **postérieure à l’audit**, avec réglage constant et contrôles de maturité ; elle ne devient pas pour autant une expérience prospective préannoncée avant 2019. Elle montre surtout pourquoi une relecture doit vérifier hyperparamètres, entrées et période de sélection, au-delà de la seule date de fit.

Le H4 historique du laboratoire utilisait EWMA brute, Ridge H3 de base avec cinq entrées et GARCH figé avant 2022 ; le cours utilise un autre Ridge et un GARCH annuel. Le nom commun désigne une transposition de la moyenne, pas les mêmes experts numériques. H4b géométrique/harmonique et H5 à objectif QLIKE direct ne sont pas de nouveaux modèles exécutés dans le présent cours.

## 13. Architecture logicielle et critères de validation

Le code sépare acquisition, construction des quantités, estimation et évaluation pour rendre les décisions contrôlables. Les notebooks lisent et expliquent ce travail ; ils ne définissent pas une autre expérience concurrente.

| Composante | Entrées → sorties | Dépendances et validation utile |
|---|---|---|
| [Acquisition](../scripts/download_data.py) | URL publiques → capture locale complète et reçu | Schémas attendus, taille bornée, publication de dossier complet, refus d’écrasement |
| [Données](../src/volatility_ml/data.py) | CSV/configuration → calendrier, variables, Y20 et fins de labels | Pas de date comprimée, vingt rendements futurs exacts, retard VIX, support commun |
| [Modèles](../src/volatility_ml/models.py) | Train mûr/variables → estimateur, scaler, smearing et prévisions | Paramètres appris sur train ; QLIKE sur niveaux positifs et tableaux appariés |
| [GARCH](../src/volatility_ml/garch.py) | Rendements passés → paramètres, états et chemin futur moyen | Faisabilité, statut d’optimiseur, unités, causalité de la récurrence |
| [Orchestration principale](../src/volatility_ml/pipeline.py) | Configuration/panel/sélection → prévisions et résumé | Grilles gelées, purge annuelle, support commun, clés uniques, refus de réévaluation dans le même dossier |
| [Noyau H13](../src/course_research/h13_memory.py) | Rendements sur calendrier → moments exponentiels | Chauffe252, ordre des poids, changement de signe, propagation des trous |
| [Extension](../src/course_research/extension.py) | Panel enrichi/train → V0/VA/VAS et moyenne H4 | Pénalité moyenne fixe, même ancre et mêmes dates, moyenne de variances positives |
| [Lanceur extension](../scripts/run_development_extension.py) | Passé borné à 2021 → résumé de développement | 37 origines attendues, labels mûrs, archive distincte |
| [Audit scientifique](../scripts/audit_scientifique.py) | Archives et code gelés → diagnostics, contrastes et H4 corrigé | Empreintes concordantes, appariement avec l’archive, trois fits correctifs documentés |

### Ce que les tests vérifient, et ce qu’ils ne prouvent pas

Les fonctions de [test_contract.py](../tests/test_contract.py) sont lues comme des contrats précis :

- `test_target_exact_twenty_and_label_end` compare Y à un calcul explicite sur vingt rendements, contrôle la fin de label et l’absence de cible aux vingt dernières origines.
- `test_ewma_exact_and_shifted_vix` contrôle les premières mises à jour EWMA, le retard VIX, les bornes de downside et l’ordre des poids de signed5.
- `test_future_mutation_features_and_admissible_prediction` modifie des prix futurs et des VIX non encore disponibles ; les variables et une prévision admissible antérieures doivent rester identiques.
- `test_calendar_gap_does_not_compress` garde le calendrier lors d’un VIX absent et refuse une clôture SPX manquante.
- `test_read_source_rejects_duplicate_and_unordered` contrôle le rejet des dates incohérentes.
- `test_annual_purge_fixed_grid_and_validation_end` vérifie maturité, grille fixe et frontière de validation.
- `test_train_only_scaler_and_smearing` compare les statistiques apprises aux seules lignes de train.
- `test_garch_horizon_and_vectorization` confronte une récurrence simple au calcul vectorisé et vérifie l’absence d’effet d’un rendement ultérieur sur un état antérieur.
- `test_qlike_exact_positive_and_multiplier` contrôle la perte et le facteur analytique sur de petits nombres connus.

Dans [test_extension.py](../tests/test_extension.py), les tests comparent le noyau H13 à une somme pondérée explicite, contrôlent chauffe, signe, carré, trou et mutation future. Le test de colonne constante vérifie qu’une correction sans information supplémentaire retrouve le témoin de niveau, à l’arrondi près ; le mélange H4 est confronté à une moyenne manuelle.

Cette rédaction n’a pas relancé ces tests. Leur existence et leur contenu ne sont ni une preuve de convergence globale GARCH, ni un certificat de bonne généralisation statistique, ni une rentabilité. L’erreur d’hyperparamètre H4 rappelle qu’un ensemble de tests de causalité locale peut laisser passer une dépendance future au niveau du choix de méthode.

## 14. Limites, biais et prochaines améliorations défendables

**Proxy et horizon.** Vingt carrés de rendements clôture-clôture forment une mesure bruitée de l’intensité future. Les observations intrajournalières apporteraient une autre précision mais demanderaient un nouveau contrat et ne pourraient pas être substituées silencieusement à Y20. VIX et Y20 diffèrent aussi de mesure, de calendrier et de prime de risque.

**Taille et dépendance.** Une décennie quotidienne donne beaucoup moins de fenêtres indépendantes à vingt séances ; 61 origines principales restent un petit échantillon. Les trains se recouvrent et la volatilité persiste. Les résultats annuels, médianes et tailles de blocs sont des diagnostics utiles sans supprimer ces limites.

**Sélection et recherche.** La validation contient 2020 et des dates déjà étudiées. Les grilles limitées évitent un vaste balayage, mais ne corrigent pas toute adaptation des hypothèses. Le Ridge choisi est à la borne haute de sa grille ; élargir cette grille après lecture du pseudo-test ne fournirait pas une confirmation. La correction H4 reste identifiée comme correction post-hoc.

**Historique d’indice.** Utiliser un indice évite de reconstruire naïvement ses rendements avec les seules entreprises encore présentes aujourd’hui ; cela ne reconstruit ni l’univers point-in-time d’un stock-picking, ni une performance investissable nette. Les conclusions du panel personnel à survivance potentielle ne sont pas importées comme preuves sur SPX.

**Disponibilité et révisions.** L’égalité entre Cboe et FRED rapproche une même mesure ; elle n’est pas une source indépendante d’information économique. Les fichiers finaux ne prouvent pas ce qu’un agent réel avait reçu à chaque ancienne heure. Une stratégie exécutable demanderait une convention de publication, un instrument, des prix réalisables, un taux de financement et des coûts.

**Modèle et stabilité.** Le smearing global et les coefficients annuels peuvent être trop rigides en rupture de régime. Augmenter la capacité ne résout ce problème que si une amélioration hors échantillon distincte le démontre. Les arbres du cours ne gagnent pas la QLIKE moyenne de référence par le simple fait d’être non linéaires.

La prochaine confirmation utile demanderait une période réellement nouvelle et un témoin simple fort, dont VIX déjà calibré. Si la question devient « que faire de ce risque prévu ? », il faut ouvrir un protocole de décision distinct : même règle d’exposition, mêmes coûts et même cible économique pour les prévisions comparées. Le document [ALPHA_RESEARCH.md](../research/ALPHA_RESEARCH.md) précise pourquoi prévoir Y20 ne suffit pas à démontrer un alpha de rendement.

## 15. Sources, fichiers et reproduction

### Origine des méthodes et portée des lectures

Les références suivantes identifient les idées utilisées ; le détail des passages effectivement consultés et des accès partiels est conservé dans [LITERATURE_REVIEW.md](../research/LITERATURE_REVIEW.md), [REFERENCES.bib](../research/REFERENCES.bib) et les documents d’audit. La rédaction du présent guide n’a pas effectué une nouvelle lecture intégrale de ces sources.

| Source primaire | Rôle dans le projet et limite de transfert |
|---|---|
| [J.P. Morgan/Reuters, RiskMetrics, 1996](https://www.msci.com/documents/10199/5915b101-4206-4ba0-aee2-3449d5c7e95a) | Récurrence EWMA et convention quotidienne ; λ=0,94 n’est pas un optimum universel |
| [Bollerslev, 1986](https://doi.org/10.1016/0304-4076(86)90063-1) | Structure GARCH ; l’estimation et la prévision à vingt séances restent celles du code local |
| [Hoerl et Kennard, 1970](https://doi.org/10.1080/00401706.1970.10488634) | Régression Ridge et compromis biais/instabilité ; aucun gain futur automatique |
| [Duan, 1983](https://doi.org/10.1080/01621459.1983.10478017) | Retransformation par smearing ; facteur global ne garantit pas une calibration conditionnelle |
| [Patton, 2011, copie auteur](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) | Comparaison avec proxy imparfait et pertes adaptées ; hypothèses de robustesse à vérifier |
| [Corsi, 2009](https://doi.org/10.1093/jjfinec/nbp001) | Motivation multi-échelle ; les carrés quotidiens utilisés ici ne reproduisent pas sa RV intrajournalière |
| [Breiman, 2001](https://doi.org/10.1023/A:1010933404324) ; [Friedman, 2001](https://doi.org/10.1214/aos/1013203451) | Forêts et boosting ; les réglages effectifs du cours ne sont pas déduits d’une promesse de domination |
| [Cboe, méthodologie VIX](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf) | Construction et horizon de l’indice implicite ; version courante ne certifie pas les vintages historiques |
| [Patton et Sheppard, 2015](https://public.econ.duke.edu/~ap172/Patton_Sheppard_REStat_2015.pdf) | Motivation signe/amplitude ; ses mesures intrajournalières ne sont pas downside20 quotidien |
| [Guyon et Lekeufack, 2023](https://doi.org/10.1080/14697688.2023.2221281) ; [dépôt des auteurs](https://github.com/Jordylek/VolatilityIsMostlyPathDependent) | Motivation de la mémoire du chemin ; noyaux discrets et cible Y20 constituent une adaptation, pas une réplication du pricing |
| [Ljung–Box, 1978](https://doi.org/10.1093/biomet/65.2.297) ; [Engle, 1982](https://doi.org/10.2307/1912773) | Diagnostics de dépendance et ARCH ; p-valeurs classiques à portée exploratoire |

Le cœur GARCH est repris du travail personnel antérieur de Rayan Setti avec attribution dans son fichier. Le noyau exponentiel H13 est extrait de sa copie exécutée identifiée dans `h13_memory.py`. Les autres modules universitaires réimplémentent ou adaptent les méthodes pour ce contrat de données et ces calendriers ; les scores du laboratoire ne sont pas les scores du cours.

### Les preuves à lire pour retrouver les nombres

- [experiment.json](../configs/experiment.json) : constantes, retard et grilles ; [METHODOLOGY.md](../research/METHODOLOGY.md) : choix avant évaluation principale.
- `results/selection.json` (local) : huit réglages candidats, chacun confronté aux trois années de validation, puis choix gelés et empreintes.
- [évaluation agrégée](resultats_groupe.json) : audit d’entrée, métriques, contrastes, coefficients et contrats annuels du principal ; `results/predictions_local.csv` : lignes de prévision, à conserver localement.
- [DEVELOPMENT_EXTENSION_PROTOCOL.md](../research/DEVELOPMENT_EXTENSION_PROTOCOL.md) et `results/development_extension/summary.json` (local) : question V0/VA/VAS et ancien H4 conservé.
- [EXAMEN_PREDEPOT.md](../research/EXAMEN_PREDEPOT.md), [audit_scientifique.py](../scripts/audit_scientifique.py) et [export de l’audit dans resultats_groupe.json](resultats_groupe.json) : diagnostics, trois comparaisons appariées avec tailles de blocs et H4 corrigé séparé.
- [tests du contrat](../tests/test_contract.py) et [tests de l’extension](../tests/test_extension.py) : propriétés logicielles détaillées ci-dessus.

L’audit archive Python 3.11.16 sur Darwin arm64, NumPy 2.4.6, pandas 3.0.2, SciPy 1.17.1, scikit-learn 1.9.0 et exchange-calendars 4.13.2. Ce sont les versions enregistrées dans la preuve locale, pas une garantie qu’une installation récente reproduira chaque arrondi. Le fichier d’audit conserve aussi les empreintes des configurations, sources, sélection, évaluation et protocole d’audit.

Consulter les archives n’exige aucun nouvel ajustement. Une reproduction au chiffre près demande la même capture fournisseur et les mêmes choix identifiés par empreintes. Le [README](../README.md) et les lanceurs décrivent l’enchaînement dans une copie de travail propre ; les phases déjà achevées ne doivent pas être relancées pour écraser les preuves. Une nouvelle capture ou un protocole modifié doit produire une expérience distincte. Les données fournisseur et prévisions individuelles demeurent locales selon les règles de diffusion du projet.

Le résultat défendable à l’oral est précis : l’information VIX aide le Ridge hybride sur le pseudo-test observé ; GARCH améliore la QLIKE moyenne d’EWMA ; aucun résultat n’établit ici que la méthode ML la plus riche domine le témoin VIX recalibré, ni qu’une amélioration du risque prévu produit un rendement net. L’extension H13 et le H4 corrigé montrent comment approfondir cette question tout en conservant les échecs et les limites de chaque preuve.
