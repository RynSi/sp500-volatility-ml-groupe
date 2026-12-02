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
