# Captures des données

La [section 13 du cours](../COURS_PROJET.md#13-actif-données-permissions-et-reproduction) explique les séries, leurs droits et le reçu de reproduction.

- `data/raw/` accueille les trois fichiers de la capture d’origine. Le notebook cherche également la capture du dossier de travail voisin et vérifie chaque SHA256.
- `data/licencie/` contient les permissions et fichiers institutionnels locaux si disponibles. Ce répertoire et `data/raw/` sont exclus de Git.
- [L’archive agrégée](../results/historique.json) conserve les empreintes des trois sources et les résultats de cette capture.
