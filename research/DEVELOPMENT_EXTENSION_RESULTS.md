# Extension de développement · transfert concret de H13 et H4

Sur les 37 origines 2019–2021, la correction Ridge par mémoires d'amplitude et de signe améliore la QLIKE moyenne de la référence VIX recalibrée de **0,102928**. Elle la dégrade en 2021. La prochaine expérience qui évaluerait l'hypothèse devrait donc utiliser une autre période et un témoin VIX déjà calibré. Ce développement ne sélectionne aucun nouveau finaliste du course run.

| Année | V0 : VIX recalibré | VA : + amplitudes H13 | VAS : + signes H13 | Gain V0 − VAS |
|---|---:|---:|---:|---:|
| 2019 | 0,447323 | 0,431968 | 0,372772 | +0,074551 |
| 2020 | 1,489221 | 1,391143 | 1,264745 | +0,224477 |
| 2021 | 0,572914 | **0,524222** | 0,580098 | −0,007184 |
| Toutes les origines | 0,850733 | 0,796402 | 0,747805 | +0,102928 |

La part « amplitudes » du contraste moyen est +0,054331. La part « signes ajoutés après les amplitudes » est +0,048597. En 2021, les signes coûtent 0,055877 face à VA. Sur cette période descriptive, les amplitudes ont un gain de même signe chaque année mais la quantité de données interdit une décision d'adoption. Un gain observé sur une année de stress peut disparaître quand l'état du marché change. Les 37 premières dates d'évaluation vont du 2/01/2019 au 9/11/2021, et le maximum des fins de labels est le 8/12/2021. Effectifs du train apparié : 251, 503, 756. Comparer les moyennes avec le test 2022–2026 serait trompeur, puisque le corpus et les chocs changent.

### La référence combinée H4 transposée

La moyenne en variance, à poids fixes d'un tiers, vaut **0,881113** dans l'archive initiale. EWMA brute vaut 1,073216, Ridge H1 0,933022 et GARCH 0,899819. Le réglage alpha=100 de ce Ridge venait de la validation complète 2019–2021. Les coefficients sont ajustés sur le passé, mais le choix de la pénalité utilise une partie des pertes à venir pour certaines dates. Ce résultat H4 décrit la période de sélection.

L'audit distinct fixe la pénalité moyenne à 1 avant les trois ajustements Ridge annuels. Sur les mêmes 37 dates et avec les mêmes prévisions EWMA/GARCH archivées, le mélange corrigé obtient **0,853642**, son Ridge corrigé **0,807081** et GARCH **0,899819**. GARCH reste meilleur que le mélange en 2019. Le mélange est également derrière V0 en moyenne. La moyenne peut amortir des erreurs d'experts, et elle peut diluer un expert meilleur. Les preuves conservent les deux variantes. [Contrôles et résultats](../docs/RESULTATS_ET_CONTROLES.md)

### Reconstitution et traçabilité

1. Charger la clôture de mise à jour SPX et le VIX de la séance précédente. Fabriquer r, EWMA, la cible et sa date de fin avant les jointures. Le lecteur vérifie les CSV puis borne les observations utilisées par le lot avancé à 2021.
2. La convolution dans `h13_memory.py` donne un poids maximal au rendement le plus récent et n'autorise une valeur qu'après avoir accumulé 252 rendements valides. Une chute change le signe de la moyenne signée. Le carré de cette chute augmente l'énergie positive. Les deux observables ne codent pas la même information. Le noyau a été extrait du snapshot de H13 dans le laboratoire indiqué par l’audit local et porte son empreinte dans le fichier. Les tests comparent la convolution à une somme pondérée explicite, puis vérifient la propagation d'un trou et l'absence d'effet d'une mutation future.
3. Pour chaque début d'année, V0 garde la forme VIX. VA et VAS estiment le logarithme du rapport cible/VIX à partir des entrées admissibles, avec mise à l'échelle sur le train. La pénalité alpha de scikit-learn est le nombre de lignes mûres, équivalant à une pénalité de 1 dans la forme moyenne de H13. Un facteur de niveau calculé à partir du train annule la dérivée de QLIKE selon une multiplication commune. Ce facteur n'établit pas une calibration conditionnelle pour chaque régime. Une colonne constante revient au même témoin à l'arrondi près, ce qui a été testé.
4. Évaluer les trois prévisions sur les mêmes origines et la même cible. La fonction H4 ne fait qu'une moyenne en niveau de trois prévisions positives. Six ajustements expliquent la paire VA/VAS annuelle et six autres le témoin combiné. Aucun fit déjà réalisé en 2022–2026 n’a été relancé par cet appel.
5. Le [protocole](DEVELOPMENT_EXTENSION_PROTOCOL.md) a été écrit avant de lire les nouveaux scores. La preuve locale est `results/development_extension/summary.json` avec empreinte et résultats. Le notebook 04 joint les graphiques, les fonctions et une lecture des cas défavorables. Les valeurs sont une analyse de développement, non un résultat confirmé.

**Décision.** Le mélange de mémoires répond à une question distincte et a un signal de développement. Garder la version simple pour l'oral principal. Réserver la comparaison H13 adaptée à un futur protocole à information datée. Ne pas ajouter courbe, réseau ou grille sur ces mêmes trois années pour faire disparaître 2021.
