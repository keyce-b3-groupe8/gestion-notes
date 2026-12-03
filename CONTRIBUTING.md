# Contribuer à gestion-notes

Ce guide décrit comment l'équipe travaille sur le dépôt. Il s'applique à tout le monde, sans exception.

## 1. Préparer son poste

```bash
git clone https://github.com/keyce-b3-groupe8/gestion-notes.git
cd gestion-notes
git config user.name  "Prénom Nom"
git config user.email "adresse-liee-au-compte@github"   # sinon le commit ne compte pour personne
python -m venv .venv
source .venv/bin/activate          # Windows (Git Bash) : source .venv/Scripts/activate
pip install -e ".[dev]"
```

Si deux personnes travaillent sur la même machine, la seconde ajoute à la fin du message :
`Co-authored-by: Prénom Nom <email>`.

## 2. Branches (GitFlow)

| Branche | Créée depuis | Fusionnée dans | Usage |
|---|---|---|---|
| `main` | — | — | versions publiées uniquement, protégée |
| `develop` | `main` | — | intégration, protégée |
| `feature/<n°>-<sujet>` | `develop` | `develop` | une fonctionnalité = une issue |
| `fix/<n°>-<sujet>` | `develop` | `develop` | un bug trouvé avant publication |
| `release/<x.y.z>` | `develop` | `main` puis `develop` | préparation d'une version |
| `hotfix/<x.y.z>` | `main` | `main` puis `develop` | bug en production |

Règles :

- personne ne pousse directement sur `main` ni sur `develop` : tout passe par une pull request ;
- jamais de `git push --force` sur une branche partagée (`--force-with-lease` seulement sur **sa propre** branche, après un rebase) ;
- aucun secret dans le dépôt, même pour un essai ;
- les fichiers générés (`_site/`, `dist/`, `__pycache__/`) ne sont jamais commités.

## 3. Messages de commit : Conventional Commits

```
<type>(<portée>): <description à l'infinitif ou nominale, sans point final>
```

| Type | Quand l'utiliser |
|---|---|
| `feat` | nouvelle fonctionnalité |
| `fix` | correction de bug |
| `docs` | documentation uniquement |
| `test` | ajout ou correction de tests |
| `refactor` | réécriture sans changement de comportement |
| `style` | mise en forme, sans changement de logique |
| `ci` | workflows GitHub Actions |
| `build` | paquet, dépendances |
| `chore` | organisation du dépôt, outillage |
| `perf`, `revert` | performance, annulation |

La portée s'écrit en minuscules uniquement, sans espace ni accent : `feat(cli): ...` et non `feat(CLI): ...`.
Le hook `commit-msg` et la CI refusent une portée en majuscules.

Exemples : `feat(notes): moyenne pondérée`, `fix(classement): ex aequo par ordre alphabétique`,
`test(cli): avertissement pour un étudiant sans note`.

Un commit = une modification logique. Pas de commit « wip », « correction typo » ou « test » :
on les fusionne avec `git rebase -i develop` avant la revue.

## 4. Déroulé d'une contribution

```bash
git switch develop && git pull
git switch -c feature/3-moyenne-ponderee
# ... commits atomiques ...
git fetch origin
git rebase -i origin/develop          # nettoyer l'historique, résoudre les conflits en local
pytest && ruff check .
git push -u origin feature/3-moyenne-ponderee
gh pr create --base develop --fill    # la description contient « Closes #3 »
```

## 5. Revue de code

- Chaque pull request est relue par **au moins un autre membre** (voir le tableau de relecture dans le wiki).
- Le relecteur lit vraiment le code, lance les tests en local si besoin et laisse au moins un commentaire utile.
- La CI doit être verte avant la fusion. On fusionne avec **« Create a merge commit »** pour garder
  les branches visibles dans `git log --graph`.
- L'auteur supprime sa branche après la fusion.
- Si du code a été écrit avec l'aide d'un outil d'IA, on le signale dans la description de la PR.
  L'auteur doit pouvoir expliquer chaque ligne.

## 6. Hooks partagés (obligatoire)

Le dossier `.githooks/` est versionné. Chaque membre l'active **une fois** après le clonage :

```bash
git config core.hooksPath .githooks
```

| Hook | Ce qu'il refuse |
|---|---|
| `commit-msg` | un message qui ne suit pas Conventional Commits |
| `pre-commit` | un fichier `.env`, une clé privée, un fichier de plus de 5 Mo |

Le hook `pre-commit` refuse tout fichier `.pem`, `.key`, `.p12`, `.pfx` ou `.ppk`, car ces extensions servent souvent aux clés privées.
Un certificat **public** qui doit être versionné s'enregistre donc avec l'extension `.crt`.

Sous Windows, `.gitattributes` force les fins de ligne Unix sur ces fichiers. Si un hook échoue avec
`bash\r: No such file or directory`, supprimez le dossier `.githooks/` local puis `git checkout -- .githooks`.

Un hook se contourne avec `--no-verify` : c'est pour cela que la CI vérifie à nouveau les messages
de commit de chaque pull request. Ne l'utilisez pas.
