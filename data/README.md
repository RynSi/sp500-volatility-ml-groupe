# Captures des données

La [section 13 du cours](../COURS_PROJET.md#13-actif-données-permissions-et-reproduction) explique les séries, leurs droits et le reçu de reproduction.

- `data/raw/` accueille les trois fichiers de la capture d’origine. Le notebook cherche également la capture du dossier de travail voisin et vérifie chaque SHA256.
- `data/licencie/` contient les permissions et fichiers institutionnels locaux si disponibles. Ce répertoire et `data/raw/` sont exclus de Git.
- [L’archive agrégée](../results/historique.json) conserve les empreintes des trois sources et les résultats de cette capture.

## Obtenir l’autorisation de recalcul

La reproduction exacte demande deux choses. Il faut une permission écrite couvrant l’usage des trois fichiers dans le projet ML pour les personnes concernées, puis une copie qui concorde octet pour octet avec les empreintes. L’exécution par le professeur et la redistribution publique sont deux périmètres à vérifier séparément.

1. Demander à la bibliothèque ou au service de données quelles licences couvrent le S&P 500 de prix, le VIX et le fichier de contrôle VIXCLS pour cet usage. Le catalogue public WRDS référence `cboe_all`, avec une couverture annoncée jusqu’au 30 novembre 2026 lors de la consultation du 2 décembre. Cette fiche établit une piste d’accès, pas la souscription de l’université ni la présence des trois fichiers exacts. [Catalogue WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/cboe-chicago-board-options-exchange/)
2. Conserver la référence écrite dans un reçu local avec `scope`, `permission_reference` et les trois `sha256` décrits dans le cours. Pour un portail avec authentification, utiliser un export local autorisé. L’acquisition optionnelle du script exige des URL HTTPS institutionnelles stables sans redirection, paramètres d’URL ni identifiants.
3. Lancer d’abord `python run.py --donnees data/raw` pour contrôler les empreintes. Un fichier équivalent dont l’empreinte diffère relève d’un nouveau lot. Les résultats d’origine restent accessibles par le parcours archive.

Le parcours `--amplitudes` utilise une capture locale et un reçu dont le champ `scope` vaut `spx_amplitude_shape_educational_ml`. La référence écrite indiquée doit couvrir cette nouvelle comparaison. Un reçu limité à la reproduction historique couvre un autre usage. Le lanceur vérifie les empreintes et le contenu du reçu. Le détenteur des droits établit la portée de l’autorisation. [Protocole et commande](../COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances)

## Entrées du lot économique SPY–cash

Le lot utilise les prévisions SPX du fichier d’évaluation par date dont l’empreinte est attestée. Il ne refait aucun fit. Le fichier d’exécution SPY–cash provient d’un flux autorisé distinct, en USD, sur le calendrier XNYS. La première ouverture simulée est le 5 janvier 2022 et la dernière liquidation le 16 novembre 2026. Pour calibrer le témoin fixe, il faut la continuité à partir du 4 janvier 2021.

Le CSV d’exécution doit avoir exactement quatre colonnes dans cet ordre. Chaque ligne représente une séance.

| Colonne | Convention |
|---|---|
| `session` | Date de séance XNYS, ISO AAAA-MM-JJ, unique et croissante |
| `open_usd` | Prix de marché SPY à l’ouverture, positif, source indiquée |
| `spy_gross` | Facteur de rendement total entre cette ouverture et la suivante. Splits et distributions traités une seule fois, selon la convention de réinvestissement documentée. |
| `cash_gross` | Facteur de cash en USD pour le même intervalle, calendrier monétaire rapproché et jours non ouvrés traités. |

La dernière ligne fournit un cours d’ouverture. Ses deux facteurs ne sont pas utilisés. Les chemins relatifs sont résolus depuis le manifeste. Le fichier privé de prévisions contient `origin`, `label_end`, `main`, `stress` et les sept colonnes attestées du modèle. La preuve d’identité porte sur l’archive complète, avec 61 dates principales et 1 212 quotidiennes. L’index XNYS est reconstruit avant contrôle de couverture. Le moteur n’impute ni prix ni rendement cash.

Le manifeste local contient `scope` égal à `spx_forecast_spy_cash_economic_research`, `config_sha256` égal à l’empreinte de `configs/portfolio.json`, `execution_contract` égal à `SPY_USD_open_to_open_total_return_and_USD_cash_gross` et `cash_definition` décrivant le taux, son calendrier et sa convention de calcul. L’objet `rights` donne les références écrites pour `forecasts`, `spy_execution`, `cash` et `derived_aggregates`. Les deux entrées `forecasts` et `execution` ont chacune `path`, `sha256` et `source`. Le code vérifie ce rattachement. Le détenteur des droits détermine l’autorisation réelle. Éviter de copier le reçu, les prix et les trajectoires dans Git.

```bash
python run.py --portefeuille data/licencie/portfolio.json
```

Le parcours fait le même calcul dans le notebook via `MANIFESTE_PORTEFEUILLE`. Il reste inactif en consultation. Le 4 décembre 2026, les 36 ouvertures absentes du SPY local ont été vérifiées en mémoire chez Tiingo. Le cash USD a été apparié via le SOFR Index et le SOFR sur les dates de valeur, avec la convention ACT/360 pour les jours entre fixings. Les sources et le contrôle de l’arrondi sont détaillés dans le [cours §21.3](../COURS_PROJET.md#213-pièces-contrôlées-le-4-décembre-2026). Le manifeste financier complet reste absent faute de preuve sur le périmètre de la licence. Une fois les droits confirmés, reconstruire le flux SPY sur le calendrier complet en réconciliant les ajustements et distributions.
