"""Pré-revue d'une pull request par un modèle d'IA (API Gemini de Google).

Lancé par le workflow .github/workflows/pre-revue-ia.yml à chaque pull request.
Le script lit le diff, demande un avis au modèle et publie (ou met à jour)
un seul commentaire sur la pull request.

Variables d'environnement :
- GITHUB_TOKEN : lire le diff et publier le commentaire (API GitHub) ;
- CLE_IA : clé de l'API Gemini, envoyée uniquement à Google ;
- GITHUB_REPOSITORY, PR_NUMBER ;
- MODELE (facultatif, par défaut gemini-2.5-flash).

L'avis est indicatif : il ne remplace pas la relecture d'un membre de l'équipe
et le script ne fait jamais échouer la CI.
"""
import json
import os
import time
import urllib.error
import urllib.request

API_GITHUB = "https://api.github.com"
# Point d'accès de Gemini compatible avec le format OpenAI (chat/completions).
API_MODELES = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
MODELE_PAR_DEFAUT = "gemini-2.5-flash"
MARQUEUR = "<!-- pre-revue-ia -->"
TAILLE_MAX_DIFF = 20_000
ESSAIS = 3
PAUSE_SECONDES = 5
# 429 : trop de requêtes, 503 : service surchargé. Les deux valent un nouvel essai.
CODES_A_REESSAYER = (429, 503)

CONSIGNES = """Tu es relecteur de code pour un petit projet Python d'étudiants (gestion-notes).
Relis le diff d'une pull request et réponds en français, en Markdown, en 15 lignes maximum.
Structure ta réponse en trois parties :
1. **Résumé** : ce que fait la pull request, en une phrase.
2. **Points à vérifier** : bugs possibles, cas limites oubliés, tests manquants.
3. **Règles du dépôt** : messages Conventional Commits, pas de secret, pas de fichier généré.
Ne réécris pas le code. Si tout semble correct, dis-le simplement. N'invente rien :
si une information manque dans le diff, signale-le au lieu de supposer."""


class ErreurHTTP(RuntimeError):
    """Erreur HTTP renvoyée par une API, avec son code (404, 429, 503...)."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def tronquer(diff, taille_max=TAILLE_MAX_DIFF):
    """Coupe un diff trop long pour rester dans la limite du modèle."""
    if len(diff) <= taille_max:
        return diff
    return diff[:taille_max] + f"\n\n[diff tronqué : {len(diff) - taille_max} caractères omis]"


def construire_commentaire(avis, modele):
    """Texte du commentaire publié sur la pull request."""
    return (
        f"{MARQUEUR}\n## 🤖 Pré-revue automatique\n\n{avis}\n\n---\n"
        f"_Avis généré par `{modele}` via l'API Gemini. Indicatif : "
        "la relecture d'un membre de l'équipe reste obligatoire._"
    )


def requete(url, jeton, methode="GET", donnees=None, accept="application/vnd.github+json",
            json_attendu=False):
    """Appelle une API. Renvoie le texte, ou le JSON décodé si json_attendu."""
    corps = json.dumps(donnees).encode() if donnees is not None else None
    req = urllib.request.Request(url, data=corps, method=methode)
    req.add_header("Authorization", f"Bearer {jeton}")
    req.add_header("Accept", accept)
    if url.startswith(API_GITHUB):
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if corps is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as rep:
            texte = rep.read().decode()
            statut = rep.status
            type_contenu = rep.headers.get("Content-Type", "?")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        raise ErreurHTTP(e.code, f"{methode} {url} : HTTP {e.code} {detail}") from e
    if not texte and methode != "PATCH":
        raise RuntimeError(f"{methode} {url} : réponse vide (HTTP {statut})")
    if not json_attendu:
        return texte
    return lire_json(texte, f"{methode} {url} (HTTP {statut}, {type_contenu})")


def lire_json(texte, origine):
    """Décode une réponse JSON, ou explique ce qui a été reçu à la place."""
    try:
        return json.loads(texte)
    except ValueError:
        extrait = texte[:300].replace("\n", " ")
        raise RuntimeError(f"{origine} : réponse qui n'est pas du JSON : {extrait!r}") from None


def demander_avis(diff, cle, modele, url=API_MODELES, essais=ESSAIS, pause=PAUSE_SECONDES):
    """Demande un avis au modèle, avec de nouveaux essais si le service sature."""
    message = {
        "model": modele,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": CONSIGNES},
            {"role": "user", "content": f"Diff de la pull request :\n\n{diff}"},
        ],
    }
    for essai in range(1, essais + 1):
        try:
            donnees = requete(url, cle, "POST", message,
                              accept="application/json", json_attendu=True)
            break
        except ErreurHTTP as e:
            if e.code not in CODES_A_REESSAYER or essai == essais:
                raise
            attente = pause * essai
            print(f"Essai {essai}/{essais} : HTTP {e.code}, nouvel essai dans {attente} s")
            time.sleep(attente)
    try:
        return donnees["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        raise RuntimeError(f"API Gemini : réponse inattendue : {str(donnees)[:300]}") from None


def publier(depot, numero, texte, jeton):
    """Met à jour le commentaire précédent s'il existe, sinon en crée un."""
    url = f"{API_GITHUB}/repos/{depot}/issues/{numero}/comments"
    commentaires = requete(f"{url}?per_page=100", jeton, json_attendu=True)
    for c in commentaires:
        if MARQUEUR in (c.get("body") or ""):
            requete(c["url"], jeton, "PATCH", {"body": texte})
            return
    requete(url, jeton, "POST", {"body": texte})


def signaler(message):
    """Affiche un avertissement dans le journal et dans le résumé du job."""
    print(f"::warning::{message}")
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            f.write(f"### ⚠️ Pré-revue IA non publiée\n\n{message}\n")


def main():
    jeton = os.environ["GITHUB_TOKEN"]
    depot = os.environ["GITHUB_REPOSITORY"]
    numero = os.environ["PR_NUMBER"]
    modele = os.environ.get("MODELE") or MODELE_PAR_DEFAUT
    cle = os.environ.get("CLE_IA")
    if not cle:
        signaler("pré-revue IA indisponible : le secret GEMINI_API_KEY est absent ou vide")
        return
    etape = "lecture du diff"
    try:
        diff = requete(f"{API_GITHUB}/repos/{depot}/pulls/{numero}", jeton,
                       accept="application/vnd.github.diff")
        etape = "appel au modèle"
        avis = demander_avis(tronquer(diff), cle, modele)
        etape = "publication du commentaire"
        publier(depot, numero, construire_commentaire(avis, modele), jeton)
    except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as e:
        # L'IA est un bonus : une panne ne doit jamais bloquer une pull request.
        signaler(f"pré-revue IA indisponible ({etape}) : {e}")
        return
    print("Pré-revue publiée.")


if __name__ == "__main__":
    main()
