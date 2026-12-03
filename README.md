# gestion-notes

Petit outil en Python qui calcule les moyennes, les mentions et le classement d'une promotion à partir d'un fichier CSV.

**Site du projet : <https://keyce-b3-groupe8.github.io/gestion-notes/>** ·
[Dernière version](https://github.com/keyce-b3-groupe8/gestion-notes/releases/latest) ·
[Wiki](https://github.com/keyce-b3-groupe8/gestion-notes/wiki)

C'est le dépôt de départ du TP final du cours « Versionning avec Git et GitHub » (Bachelor 3, KEYCE). Le code est volontairement simple : ce qui compte dans ce TP, c'est la façon dont votre équipe le fait évoluer avec Git et GitHub.

## Installation

Prérequis : Python 3.10 ou plus récent et Git.

### Windows

```powershell
git clone https://github.com/keyce-b3-groupe8/gestion-notes.git
cd gestion-notes
py -m venv .venv
.venv\Scripts\Activate.ps1        # PowerShell ; avec Git Bash : source .venv/Scripts/activate
pip install -e ".[dev]"
```

Si PowerShell refuse le script d'activation :
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Linux

```bash
sudo apt install python3-venv      # Debian / Ubuntu, si nécessaire
git clone https://github.com/keyce-b3-groupe8/gestion-notes.git
cd gestion-notes
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### macOS

```bash
brew install python                # si Python 3.10+ n'est pas installé
git clone https://github.com/keyce-b3-groupe8/gestion-notes.git
cd gestion-notes
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Contributeurs : activez ensuite les hooks partagés avec `git config core.hooksPath .githooks`
(voir [CONTRIBUTING.md](CONTRIBUTING.md)).

## Utilisation

```bash
python -m gestion_notes donnees/exemple.csv
python -m gestion_notes donnees/exemple.csv --tri nom
python -m gestion_notes donnees/exemple.csv --export classement.csv --json classement.json
```

| Option | Effet |
|---|---|
| `--tri moyenne` / `--tri nom` | ordre d'affichage (par défaut : moyenne) |
| `--export FICHIER` | exporte le classement en CSV |
| `--json FICHIER` | exporte le classement en JSON |

Exemple de sortie :

```text
  1  Carine        17.00  Très bien   Admis
  2  Emmanuel      15.00  Bien        Admis
  3  Abena         13.00  Assez bien  Admis
  4  Bella         13.00  Assez bien  Admis
  5  Fanta         11.00  Passable    Admis
  6  Daouda         9.33  Ajourné     Ajourné

Moyenne de la promotion :  13.05
Médiane                 :  13.00
Écart                   :   7.67
Taux de réussite        :    83%
```

Un étudiant sans aucune note n'est pas classé : un avertissement s'affiche à la place.

## Tests

```bash
pytest
ruff check .
```

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `gestion_notes/` | le code (notes, classement, statistiques, lecture et export CSV) |
| `tests/` | les tests pytest |
| `donnees/` | un fichier de notes d'exemple |
| `site/` | le modèle de la page GitHub Pages du projet |
| `outils/` | création des labels, milestones et issues ; génération du site |

## Pour l'équipe

1. Complétez `EQUIPE.md`.
2. Créez les labels, milestones et issues : `python outils/initialiser_github.py --repo <organisation>/<depot>`.
3. Lisez l'énoncé du TP : les règles de branches, de commits et de revue y sont décrites.
