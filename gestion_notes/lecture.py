"""Lecture d'un fichier de notes au format CSV.

Format attendu : une ligne par étudiant, séparateur point-virgule,
le nom puis les notes sur 20. Exemple : « Abena;12;14;15 ».
"""
import csv


def lire_csv(chemin):
    """Renvoie un dictionnaire {nom: [notes]}."""
    etudiants = {}
    with open(chemin, encoding="utf-8-sig", newline="") as f:  # utf-8-sig : ignore le BOM d'Excel
        for ligne in csv.reader(f, delimiter=";"):
            if not ligne or ligne[0].startswith("#"):
                continue
            nom, *notes = ligne
            etudiants[nom.strip()] = [float(n.replace(",", ".")) for n in notes if n.strip()]
    return etudiants
