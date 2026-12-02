"""Statistiques simples sur une liste de notes."""
from .notes import admis, moyenne


def ecart(notes):
    """Écart entre la meilleure et la moins bonne note."""
    return max(notes) - min(notes)


def mediane(notes):
    """Valeur du milieu de la liste triée (moyenne des deux du milieu si la taille est paire)."""
    triees = sorted(notes)
    milieu = len(triees) // 2
    if len(triees) % 2:
        return triees[milieu]
    return (triees[milieu - 1] + triees[milieu]) / 2


def taux_reussite(moyennes):
    """Part des étudiants admis, entre 0 et 1."""
    if not moyennes:
        raise ValueError("aucune moyenne")
    return sum(1 for m in moyennes if admis(m)) / len(moyennes)


def statistiques(moyennes):
    """Moyenne, médiane, écart et taux de réussite d'une promotion."""
    return {
        "moyenne": moyenne(moyennes),
        "mediane": mediane(moyennes),
        "ecart": ecart(moyennes),
        "reussite": taux_reussite(moyennes),
    }
