# Captures des données

La [section 13 du cours](../COURS_PROJET.md#13-actif-données-permissions-et-reproduction) explique les séries, leurs droits et le reçu de reproduction.

- `data/raw/` accueille les trois fichiers de la capture d’origine. Le notebook cherche également la capture du dossier de travail voisin et vérifie chaque SHA256.
- `data/licencie/` contient les permissions et fichiers institutionnels locaux si disponibles. Ce répertoire et `data/raw/` sont exclus de Git.
- [L’archive agrégée](../results/historique.json) conserve les empreintes des trois sources et les résultats de cette capture.

## Reproduire la remise en une fois

Les données de marché restent dans un dossier local dont l’utilisation est couverte par les droits du lecteur. Les chemins des manifests sont relatifs. Ce dossier peut être déplacé sans modifier la configuration scientifique.

```text
reproduction/
├── autorisation.json
├── raw/
│   ├── SP500.csv
│   ├── VIX_History.csv
│   └── VIXCLS_crosscheck.csv
├── multi_asset_20261205/
│   ├── manifest.json
│   ├── predictions_local.csv
│   ├── SPY.csv
│   ├── BND.csv
│   └── GLD.csv
└── spy_cash_20261205/
    ├── manifest.json
    ├── execution.csv
    ├── nyfed_sofr.json
    ├── nyfed_sofrai.json
    └── source_receipt.json
```

Sur Apple Silicon, utiliser la recette [Conda historique](../environment.yml) avant de sélectionner ce noyau dans Jupyter.

```bash
conda env create -f environment.yml
conda activate sp500-volatilite
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
```

Le notebook accepte le chemin de `reproduction/` dans `DOSSIER_REPRODUCTION`. Depuis la racine du projet, le terminal accepte le même chemin.

```bash
python run.py --tout /chemin/vers/reproduction
```

Le calcul reconstruit le flux SPY–cash à partir des ouvertures, distributions et deux réponses SOFR archivées. Il contrôle ses octets contre `execution.csv`. Il refait ensuite les variables, les diagnostics, la validation et les prévisions SPX. Le CSV recalculé doit retrouver l’empreinte attestée avant le calcul des portefeuilles. [Conventions SPY–cash](#entrées-du-lot-économique-spycash) · [Conventions des trois ETF](#4-portefeuille-actions-obligations-et-or) · [Preuve de reproduction](../results/reproduction_remise.json)

### Captures publiques du cash USD

Les deux réponses officielles de la Fed de New York récupérées le **5 décembre 2026** peuvent être redistribuées sous ses conditions d’attribution. Chaque réponse porte sur 1 465 dates de valeur du **4 janvier 2021 au 16 novembre 2026**, en USD. Une date de valeur identifie le jour auquel le taux s’applique. Le calcul du portefeuille utilise ces données pour valoriser la poche cash entre ouvertures. [Documentation de l’API officielle](https://markets.newyorkfed.org/static/docs/markets-api.html)

| Fichier exact utilisé | Champ exploité et unité | SHA256 |
|---|---|---|
| [Secured Overnight Financing Rate](nyfed_sofr.json) | `percentRate`, taux annualisé en pourcentage, convention ACT/360 | `e9bdbd3278826806d552432c3372d4b2fe40d3ee08dd8a9416411925543a8286` |
| [SOFR Averages and Index](nyfed_sofrai.json) | `index`, niveau cumulé sans unité | `2896ddce9712b62543a0d8555da6b277575fb650935501f6e27ace40f5b8354b` |

Si une de ces copies manque dans `reproduction/spy_cash_20261205/`, le code prend le fichier GitHub du même nom et vérifie la même empreinte. Les deux fichiers sont les réponses brutes de l’[endpoint SOFR](https://markets.newyorkfed.org/api/rates/secured/sofr/search.json?startDate=2021-01-04&endDate=2026-11-16) et de l’[endpoint SOFR Averages and Index](https://markets.newyorkfed.org/api/rates/secured/sofrai/search.json?startDate=2021-01-04&endDate=2026-11-16). Le flux mixte `execution.csv` combine ces taux avec les prix SPY. Il reste dans le dossier local.

> © 2026 Federal Reserve Bank of New York. Les données SOFR et SOFR Index sont soumises aux conditions affichées sur newyorkfed.org. La Fed de New York décline la responsabilité de leur publication par le projet RynSi/sp500-volatility-ml-groupe, n’approuve ni ne parraine cette republication et décline toute responsabilité concernant leur utilisation.

La redistribution conserve les conditions de la Fed de New York. Elles précisent que les données utilisées pour calculer le SOFR proviennent sous licence de DTCC Solutions LLC, qui décline la responsabilité du contenu avec ses affiliés et fournisseurs. [Conditions de la Fed de New York, « Permissible Use » et « Reference Rates »](https://www.newyorkfed.org/privacy/termsofuse.html)

## Obtenir l’autorisation de recalcul

La reproduction exacte demande deux choses. Il faut une permission écrite couvrant l’usage des trois fichiers dans le projet ML pour les personnes concernées, puis une copie qui concorde octet pour octet avec les empreintes. L’exécution par le professeur et la redistribution publique sont deux périmètres à vérifier séparément.

1. Demander à la bibliothèque ou au service de données quelles licences couvrent le S&P 500 de prix, le VIX et le fichier de contrôle VIXCLS pour cet usage. Le catalogue public WRDS référence `cboe_all`, avec une couverture annoncée jusqu’au 30 novembre 2026 lors de la consultation du 2 décembre. Cette fiche établit une piste d’accès, pas la souscription de l’université ni la présence des trois fichiers exacts. [Catalogue WRDS](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/cboe-chicago-board-options-exchange/)
2. Conserver la référence écrite dans un reçu local avec `scope`, `permission_reference` et les trois `sha256` décrits dans le cours. Pour un portail avec authentification, utiliser un export local autorisé. L’acquisition optionnelle du script exige des URL HTTPS institutionnelles stables sans redirection, paramètres d’URL ni identifiants.
3. Lancer d’abord `python run.py --donnees data/raw` pour contrôler les empreintes. Un fichier équivalent dont l’empreinte diffère relève d’un nouveau lot. Les résultats d’origine restent accessibles par le parcours archive.

Le parcours `--amplitudes` utilise une capture locale et un reçu dont le champ `scope` vaut `spx_amplitude_shape_educational_ml`. La référence écrite indiquée doit couvrir cette nouvelle comparaison. Un reçu limité à la reproduction historique couvre un autre usage. Le lanceur vérifie les empreintes et le contenu du reçu. Le détenteur des droits établit la portée de l’autorisation. [Protocole et commande](../COURS_PROJET.md#162-la-répartition-des-mouvements-sur-vingt-séances)

Les nouvelles études de modèles utilisent le même dossier de reproduction avec un reçu distinct, dont la portée est `spx_supplementary_educational_ml`. La référence doit établir le droit d’entraîner les variantes sur ces captures. Une licence institutionnelle sur une série d’octets différents peut servir à une nouvelle expérience. Son identité, sa couverture, ses séances et la concordance sur le chevauchement doivent être établies avant de couvrir un historique différent. [Audit des sources](../COURS_PROJET.md#262-ce-que-la-capture-permet-de-tester)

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

Le parcours fait le même calcul dans le notebook via `MANIFESTE_PORTEFEUILLE`. Le 4 décembre 2026, les 36 ouvertures absentes du SPY local ont été vérifiées en mémoire chez Tiingo. Le cash USD a été apparié via le SOFR Index et le SOFR sur les dates de valeur, avec la convention ACT/360 pour les jours entre fixings. Le lot complet a été exécuté localement le 5 décembre sur 61 décisions. [Contrôles des sources et de l’arrondi](../COURS_PROJET.md#213-pièces-contrôlées-le-4-décembre-2026) · [Clôture et reproduction](../COURS_PROJET.md#25-résultats-des-deux-backtests-de-marché)

## 4. Portefeuille actions, obligations et or

Préparer **trois exports CSV bruts** de SPY, BND et GLD, avec les 1 476 séances XNYS du 31 décembre 2020 au 16 novembre 2026 inclus. Les colonnes nécessaires sont `date`, `open`, `close`, `divCash` et `splitFactor`. Les prix sont en USD, le dividende par part est rattaché à la date ex-dividende et le facteur vaut 1 les jours sans split. Les colonnes déjà ajustées sont ignorées. Le module interprète `date` comme une clé de séance. Il aligne lui-même prix et distributions dans la base de parts de fin de capture, contrôle les trois calendriers et conserve la précision Vanguard du 1ᵉʳ septembre 2026 pour BND. Aucune construction manuelle de rendements n'est nécessaire. [Conventions Tiingo EOD](https://www.tiingo.com/documentation/end-of-day) · [Registre Vanguard BND](https://investor.vanguard.com/irr/funds/profile/BND.json)

Le manifeste JSON local se compose des champs suivants.

| Champ | Valeur ou rôle |
|---|---|
| `scope` | `spx_forecasts_spy_bnd_gld_educational_portfolio` |
| `price_contract` | `USD_raw_EOD_open_close_divCash_splitFactor` |
| `config_sha256` | Empreinte de [multi_asset.json](../configs/multi_asset.json) |
| `forecasts` | `path`, `sha256` et `source` du fichier privé de prévisions historiques attesté |
| `prices` | Un objet par symbole `SPY`, `BND`, `GLD`, contenant `path`, `sha256` et `source` de son export brut |
| `rights` | Références documentées pour `forecasts`, `market_data` et `derived_aggregates` |

Les chemins relatifs sont résolus depuis le dossier du manifeste. À partir de ces fichiers, le programme reconstruit les rendements, les covariances, les poids et la richesse après frais. Le fichier privé de prévisions SPX est le même que pour le budget SPX. Les sorties financières par date et les droits restent locaux.

```bash
python run.py --multi-actifs data/licencie/multi_asset.json
```

Le notebook utilise le même service. En première cellule, renseigner `MANIFESTE_MULTI_ACTIFS`, puis exécuter toutes les cellules. Avec les droits requis, `AFFICHER_VALEURS_LOCALES` montre les deux matrices et les poids de la première décision, ses frais et son rendement net. Avec un chemin vide, le notebook déroule directement l'expérience SPX et ses résultats d'archives. [Lecture d'une date et preuve des entrées](../COURS_PROJET.md#24-raccorder-un-portefeuille-actions-obligations-et-or)
