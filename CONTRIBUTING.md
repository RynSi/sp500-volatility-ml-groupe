# Travail du groupe et remise

## Obtenir l’accès en écriture au dépôt du groupe

Le dépôt du groupe est public. Le lien suffit pour consulter les fichiers. Le propriétaire invite les personnes qui doivent pouvoir pousser leurs modifications.

1. Connecté au compte propriétaire, ouvrir les [paramètres d’accès du dépôt du groupe](https://github.com/RynSi/sp500-volatility-ml-groupe/settings/access).
2. Dans **Collaborators**, cliquer sur **Add people**, sélectionner le pseudo GitHub du camarade, puis confirmer **Add … to this repository**. Répéter pour chacun des trois comptes.
3. Demander à chacun d’accepter son invitation depuis son compte GitHub. Il peut ensuite ouvrir le [dépôt du groupe](https://github.com/RynSi/sp500-volatility-ml-groupe), consulter les fichiers et pousser ses modifications.

La page **Collaborators** permet de vérifier si chaque invitation est encore en attente. Après acceptation, proposer les modifications sur une branche personnelle en suivant la procédure ci-dessous. [Invitations GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository) · [Droits de lecture et d’écriture](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository)

## Se répartir le travail

Les quatre lots proposés couvrent les données et le calendrier, les variables et la littérature, les modèles et l’évaluation, puis la discussion et la présentation. Le groupe attribue les rôles réels et revoit chaque partie à deux. Chaque membre présente une partie et peut expliquer les unités, les coupures et les conclusions. Renseigner les contributions réelles avant remise.

Créer une branche depuis `main` pour chaque changement et ouvrir une pull request dans le dépôt du groupe. Indiquer l’hypothèse, les tests et la période consultée quand un changement affecte l’expérience. Un changement motivé par des performances déjà consultées reste exploratoire.

## Valider l’export avant le 6 décembre 2026

1. Renseigner les quatre noms et les contributions, confirmer l’inscription du groupe et répéter l’oral. Le PDF de cours, pages 3, 5 et 17, prévoit un groupe de quatre à six, 8 à 10 minutes d’exposé, 3 à 5 minutes de questions et dix diapositives au maximum.
2. Identifier le commit relu par le groupe et le publier sur le [fork demandé par le professeur](https://github.com/RynSi/sp500-volatility-ml). Le commit de travail dans le dépôt du groupe sert de référence de relecture.
3. Vérifier les droits pour la diffusion des résultats dérivés sur le fork public. Les fichiers fournisseur, reçus d’autorisation individuels, clés et résultats par date restent dans l’environnement local. En cas de doute sur la diffusion publique des résultats, obtenir une consigne du professeur sur l’accès privé avant d’exposer les fichiers.
4. Depuis le fork, ouvrir le notebook et le PDF du commit retenu, puis transmettre manuellement le lien de la branche ou du commit au professeur. Le parcours d’archives est celui prévu pour la lecture de la remise. Le recalcul exact exige l’accès aux captures d’origine et la permission correspondante.

### Transférer la remise dans le fork

Vérifier le commit final affiché par le dépôt du groupe avant de transférer. Le fork contenait toujours le projet de départ lors de la vérification. Travailler dans un clone neuf du fork, puis importer les seuls chemins de remise depuis le commit vérifié du groupe. Remplacer `SHA_VERIFIE` par son identifiant complet.

```bash
git clone https://github.com/RynSi/sp500-volatility-ml.git spx-fork-remise
cd spx-fork-remise
git fetch https://github.com/RynSi/sp500-volatility-ml-groupe.git main
git switch -c remise-spx
git restore --source SHA_VERIFIE --staged --worktree -- README.md CONTRIBUTING.md COURS_PROJET.md AGENTS.md CONTINUATION.md projet.ipynb run.py environment.yml requirements.txt .gitignore .gitattributes configs data results src tests presentation
git diff --cached --stat
git diff --cached --check
```

Le groupe vérifie le contenu transféré et renseigne les noms et contributions réels. Il peut ensuite créer le commit et pousser sa branche avec `git push -u origin remise-spx`. Vérifier le notebook et le PDF sur le fork avant de transmettre le lien.
