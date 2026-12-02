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
import urllib.error
import urllib.parse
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


def hote_de_confiance(url):
    """Vrai si l'URL appartient à GitHub : on peut y renvoyer le jeton."""
    hote = urllib.parse.urlsplit(url).hostname or ""
    return hote in ("github.com", "github.ai") or hote.endswith((".github.com", ".github.ai"))


class GarderLePost(urllib.request.HTTPRedirectHandler):
    """Suit les redirections sans transformer un POST en GET.

    Par défaut, urllib suit une redirection 301/302/303 en GET et jette le corps
    de la requête : le modèle ne reçoit alors jamais le diff.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        print(f"Redirection HTTP {code} : {req.full_url} -> {newurl}")
        if req.get_method() != "POST":
            return super().redirect_request(req, fp, code, msg, headers, newurl)
        entetes = {
            nom: valeur for nom, valeur in req.header_items()
            if nom.lower() != "authorization" or hote_de_confiance(newurl)
        }
        return urllib.request.Request(newurl, data=req.data, headers=entetes, method="POST")


OUVREUR = urllib.request.build_opener(GarderLePost)


def requete(url, jeton, methode="GET", donnees=None, accept="application/vnd.github+json",
            json_attendu=False):
    """Appelle une API GitHub. Renvoie le texte, ou le JSON décodé si json_attendu."""
    corps = json.dumps(donnees).encode() if donnees is not None else None
    req = urllib.request.Request(url, data=corps, method=methode)
    req.add_header("Authorization", f"Bearer {jeton}")
    req.add_header("Accept", accept)
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if corps is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with OUVREUR.open(req, timeout=60) as rep:
            texte = rep.read().decode()
            statut = rep.status
            url_finale = rep.geturl()
            type_contenu = rep.headers.get("Content-Type", "?")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise RuntimeError(f"{methode} {url} : HTTP {e.code} {detail}") from e
    if not texte and methode != "PATCH":
        raise RuntimeError(f"{methode} {url} : réponse vide (HTTP {statut})")
    if not json_attendu:
        return texte
    contexte = f"{methode} {url_finale} (HTTP {statut}, {type_contenu})"
    return lire_json(texte, contexte)


def lire_json(texte, origine):
    """Décode une réponse JSON, ou explique ce qui a été reçu à la place."""
    try:
        return json.loads(texte)
    except ValueError:
        extrait = texte[:300].replace("\n", " ")
        raise RuntimeError(f"{origine} : réponse qui n'est pas du JSON : {extrait!r}") from None


def demander_avis(diff, jeton, modele):
    message = {
        "model": modele,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": CONSIGNES},
            {"role": "user", "content": f"Diff de la pull request :\n\n{diff}"},
        ],
    }
    donnees = requete(API_MODELES, jeton, "POST", message,
                      accept="application/json", json_attendu=True)
    try:
        return donnees["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(f"GitHub Models : réponse inattendue : {str(donnees)[:300]}") from None


def publier(depot, numero, texte, jeton):
    """Met à jour le commentaire précédent s'il existe, sinon en crée un."""
    url = f"{API_GITHUB}/repos/{depot}/issues/{numero}/comments"
    commentaires = requete(f"{url}?per_page=100", jeton, json_attendu=True)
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
    etape = "lecture du diff"
    try:
        diff = requete(f"{API_GITHUB}/repos/{depot}/pulls/{numero}", jeton,
                       accept="application/vnd.github.diff")
        etape = "appel au modèle"
        avis = demander_avis(tronquer(diff), jeton, modele)
        etape = "publication du commentaire"
        publier(depot, numero, construire_commentaire(avis, modele), jeton)
    except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as e:
        # L'IA est un bonus : une panne ne doit jamais bloquer une pull request.
        message = f"pré-revue IA indisponible ({etape}) : {e}"
        print(f"::warning::{message}")
        resume = os.environ.get("GITHUB_STEP_SUMMARY")
        if resume:
            with open(resume, "a", encoding="utf-8") as f:
                f.write(f"### ⚠️ Pré-revue IA non publiée\n\n{message}\n")
        return
    print("Pré-revue publiée.")


if __name__ == "__main__":
    main()
