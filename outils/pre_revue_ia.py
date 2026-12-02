"""Pré-revue d'une pull request par un modèle d'IA (GitHub Models).

Lancé par le workflow .github/workflows/pre-revue-ia.yml à chaque pull request.
Le script lit le diff, demande un avis au modèle et publie (ou met à jour)
un seul commentaire sur la pull request.

Variables d'environnement : GITHUB_TOKEN, GITHUB_REPOSITORY, PR_NUMBER,
MODELE (facultatif, par défaut openai/gpt-4o-mini).

L'avis est indicatif : il ne remplace pas la relecture d'un membre de l'équipe
et le script ne fait jamais échouer la CI.
"""
import json
import os
import sys
import urllib.error
import urllib.request

API_GITHUB = "https://api.github.com"
API_MODELES = "https://models.github.ai/inference/chat/completions"
MARQUEUR = "<!-- pre-revue-ia -->"
TAILLE_MAX_DIFF = 20_000

CONSIGNES = """Tu es relecteur de code pour un petit projet Python d'étudiants (gestion-notes).
Relis le diff d'une pull request et réponds en français, en Markdown, en 15 lignes maximum.
Structure ta réponse en trois parties :
1. **Résumé** : ce que fait la pull request, en une phrase.
2. **Points à vérifier** : bugs possibles, cas limites oubliés, tests manquants.
3. **Règles du dépôt** : messages Conventional Commits, pas de secret, pas de fichier généré.
Ne réécris pas le code. Si tout semble correct, dis-le simplement. N'invente rien :
si une information manque dans le diff, signale-le au lieu de supposer."""


def tronquer(diff, taille_max=TAILLE_MAX_DIFF):
    """Coupe un diff trop long pour rester dans la limite du modèle."""
    if len(diff) <= taille_max:
        return diff
    return diff[:taille_max] + f"\n\n[diff tronqué : {len(diff) - taille_max} caractères omis]"


def construire_commentaire(avis, modele):
    """Texte du commentaire publié sur la pull request."""
    return (
        f"{MARQUEUR}\n## 🤖 Pré-revue automatique\n\n{avis}\n\n---\n"
        f"_Avis généré par `{modele}` via GitHub Models. Indicatif : "
        "la relecture d'un membre de l'équipe reste obligatoire._"
    )


def requete(url, jeton, methode="GET", donnees=None, accept="application/vnd.github+json"):
    corps = json.dumps(donnees).encode() if donnees is not None else None
    req = urllib.request.Request(url, data=corps, method=methode)
    req.add_header("Authorization", f"Bearer {jeton}")
    req.add_header("Accept", accept)
    if corps is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as rep:
            texte = rep.read().decode()
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"{methode} {url} : HTTP {e.code} {detail}") from e
    if not texte and methode != "PATCH":
        raise RuntimeError(f"{methode} {url} : réponse vide (HTTP {rep.status})")
    return texte


def demander_avis(diff, jeton, modele):
    reponse = requete(API_MODELES, jeton, "POST", {
        "model": modele,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": CONSIGNES},
            {"role": "user", "content": f"Diff de la pull request :\n\n{diff}"},
        ],
    })
    return json.loads(reponse)["choices"][0]["message"]["content"].strip()


def publier(depot, numero, texte, jeton):
    """Met à jour le commentaire précédent s'il existe, sinon en crée un."""
    url = f"{API_GITHUB}/repos/{depot}/issues/{numero}/comments"
    commentaires = json.loads(requete(f"{url}?per_page=100", jeton))
    for c in commentaires:
        if MARQUEUR in (c.get("body") or ""):
            requete(c["url"], jeton, "PATCH", {"body": texte})
            return
    requete(url, jeton, "POST", {"body": texte})


def main():
    jeton = os.environ["GITHUB_TOKEN"]
    depot = os.environ["GITHUB_REPOSITORY"]
    numero = os.environ["PR_NUMBER"]
    modele = os.environ.get("MODELE") or "openai/gpt-4o-mini"
    try:
        diff = requete(f"{API_GITHUB}/repos/{depot}/pulls/{numero}", jeton,
                       accept="application/vnd.github.diff")
        avis = demander_avis(tronquer(diff), jeton, modele)
        publier(depot, numero, construire_commentaire(avis, modele), jeton)
    except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as e:
        # L'IA est un bonus : une panne ne doit jamais bloquer une pull request.
        print(f"::warning::pré-revue IA indisponible : {e}", file=sys.stderr)
        return
    print("Pré-revue publiée.")


if __name__ == "__main__":
    main()
