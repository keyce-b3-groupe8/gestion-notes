## Ce que fait cette pull request

<!-- Une ou deux phrases. -->

Closes #

## Comment tester

```bash
pytest
python -m gestion_notes donnees/exemple.csv
```

## Vérifications

- [ ] La branche part de `develop` (ou de `main` pour un hotfix) et vise la bonne branche
- [ ] Historique nettoyé avec `git rebase -i` (pas de « wip », « typo »…)
- [ ] Messages au format Conventional Commits
- [ ] Tests ajoutés ou mis à jour, `pytest` et `ruff check .` passent en local
- [ ] Aucun secret, aucun fichier généré

## Utilisation d'un outil d'IA

- [ ] Aucun outil d'IA utilisé
- [ ] Un outil d'IA a aidé à écrire : <!-- quoi, avec quel outil --> — je peux expliquer chaque ligne
