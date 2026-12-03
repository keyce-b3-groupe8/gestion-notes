"""Calcul des moyennes et des mentions."""


def moyenne(notes, coefficients=None):
    """Moyenne d'une liste de notes sur 20, pondérée si des coefficients sont donnés.

    Sans coefficients, chaque note compte pour 1 (moyenne arithmétique).
    Lève ValueError si la liste est vide.
    """
    if not notes:
        raise ValueError("impossible de calculer la moyenne : aucune note")
    if coefficients is None:
        return round(sum(notes) / len(notes), 2)
    if len(coefficients) != len(notes):
        raise ValueError(
            f"{len(notes)} notes mais {len(coefficients)} coefficients : il en faut autant"
        )
    if any(c < 0 for c in coefficients):
        raise ValueError("un coefficient ne peut pas être négatif")
    total = sum(coefficients)
    if total == 0:
        raise ValueError("la somme des coefficients ne peut pas être nulle")
    return round(sum(n * c for n, c in zip(notes, coefficients, strict=True)) / total, 2)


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
