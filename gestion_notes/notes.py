"""Calcul des moyennes et des mentions."""


def moyenne(notes):
    """Moyenne arithmétique d'une liste de notes sur 20.

    Lève ValueError si la liste est vide.
    """
    if not notes:
        raise ValueError("impossible de calculer la moyenne : aucune note")
    return round(sum(notes) / len(notes), 2)


def mention(m):
    """Mention correspondant à une moyenne sur 20."""
    if m < 10:
        return "Ajourné"
    if m < 12:
        return "Passable"
    if m < 14:
        return "Assez bien"
    if m < 16:
        return "Bien"
    if m < 18:
        return "Très bien"
    return "Excellent"


def admis(m):
    """Un étudiant est admis à partir de 10 de moyenne."""
    return m >= 10
