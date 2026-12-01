# Résultats et contrôles du projet de cours

La [visite notebook](../notebooks/00_visite_du_projet.ipynb) lit le [reçu agrégé](resultats_groupe.json). Le [guide](GUIDE_EXPERIENCE.md) montre comment chaque mesure est produite.

## Développement, diagnostic de la série

Les tests portent sur 1 200 dates du 1er mars 2017 au 2 décembre 2021. La dernière cible finit le 31 décembre 2021. Un retour petit aujourd’hui peut être suivi d’un retour grand demain, mais la succession des carrés présente ici une dépendance nette.

| Calcul | Résultat | Lecture |
|---|---:|---|
| Ljung–Box des rendements, 10 retards | 351,9069 | L’hypothèse classique d’autocorrélations toutes nulles est mise en défaut sur ces données. |
| Ljung–Box des carrés, 10 retards | 1 669,8251 | Signal de dépendance de l’amplitude. La p-valeur enregistrée à zéro correspond à un sous-flux numérique. |
| ARCH-LM sur rendements centrés, 10 retards | 516,2642 sur 1 190 lignes | Les carrés passés sont informatifs dans la régression auxiliaire. |
| Asymétrie et excès de kurtosis | −1,1402 et 21,5066 | Les queues sont lourdes sur cette période. La normale est un repère fragile pour les grandes variations. |

Ces p-valeurs utilisent des approximations asymptotiques classiques. La crise de 2020 et l’hétéroscédasticité affectent leur interprétation. Le graphique de rang des variables est descriptif. L’incrément prédictif d’une variable se mesure sur la comparaison imbriquée et appariée, avec des dates futures pour chaque fit. [Graphiques de développement](FIGURES.md)

## Contrastes appariés

Un écart positif est favorable au second modèle. Les intervalles à 95 % ont une portée descriptive sur le pseudo-test. Les trois tailles de blocs ne sont pas trois expériences indépendantes.

| Référence − challenger | Gain moyen de QLIKE | Dates favorables | Bloc 2 | Bloc 3 | Bloc 6 |
|---|---:|---:|---|---|---|
| EWMA − GARCH | +0,084919 | 29/61 | [0,00817 ; 0,17516] | [0,01214 ; 0,16803] | [0,01314 ; 0,15918] |
| H1 hybride − H1 hybride avec VIX | +0,015741 | 37/61 | [0,00300 ; 0,02885] | [0,00319 ; 0,02837] | [0,00526 ; 0,02519] |
| VIX recalibré − Ridge direct avec VIX | +0,001398 | 30/61 | [−0,01727 ; 0,02189] | [−0,01862 ; 0,02152] | [−0,01612 ; 0,01973] |

La ligne H1 hybride avec VIX reprend le **contraste principal préfixé**. Le bloc 3 appartient au protocole initial. Les autres blocs et les deux autres lignes approfondissent l’analyse après le premier résultat. En 2023, GARCH perd 0,051943 en QLIKE face à EWMA. Ridge direct perd face au VIX recalibré en 2022, 2023 et 2026. Son rang de premier en moyenne reste insuffisant pour lui attribuer une meilleure performance prédictive généralisable. Les 1 212 origines quotidiennes ont des cibles fortement chevauchantes.

## Rectification H4

Le réglage du Ridge de la combinaison initiale, alpha égal à 100, a été sélectionné sur les années mêmes utilisées pour publier la comparaison de développement. La correction fixe à 1 le coefficient de pénalité dans la perte **moyenne**. Avec la convention scikit-learn qui somme les carrés résiduels, cela donne alpha égal au nombre d’observations mûres. Les trois ajustements utilisent 251, 503 et 756 lignes, sur les mêmes coupures annuelles qu’auparavant.

La QLIKE du mélange à poids fixes passe de 0,881113 (comparaison descriptive initiale) à 0,853642. Le Ridge corrigé atteint 0,807081, contre 0,899819 pour GARCH. La hiérarchie annonce une absence d’avantage établi du mélange, même s’il améliore son propre score descriptif en moyenne. Les signaux V0/VA/VAS de H13 restent distincts et les chiffres du pseudo-test principal sont préservés. [Détail des deux variantes](../research/DEVELOPMENT_EXTENSION_RESULTS.md)

## Traçabilité

`scripts/audit_scientifique.py` génère les diagnostics, intervalles et trois Ridge corrigés à partir des entrées vérifiées. `tests/test_workflow.py` contrôle notamment les calculs des diagnostics sur des petits exemples indépendants et l’acquisition atomique des trois fichiers. `scripts/build_group_artifacts.py` produit les illustrations originales et l’export de résultats agrégés. Les empreintes de l’audit et des sources sont dans [resultats_groupe.json](resultats_groupe.json). La [procédure de reproduction](REPRODUCTION.md) décrit le cas limite GARCH et le parcours vérifié.
