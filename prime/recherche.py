"""Recherche d'entrées par type, signifiant, période ou mot-clé."""

from datetime import date

from prime.entree import Entree, Signifiant, valider_date
from prime.exceptions import DateInvalideErreur, RechercheInvalideErreur


def par_type(entrees: list[Entree], type_entree: type) -> list[Entree]:
    """Renvoie les entrées d'un type, par exemple Tache.

    Une réflexion est aussi une note : chercher Note renvoie les deux.
    """
    # On vérifie d'abord que c'est une classe, puis une classe d'entrée.
    if not isinstance(type_entree, type):
        raise RechercheInvalideErreur(f"Type inconnu : {type_entree}")
    if not issubclass(type_entree, Entree):
        raise RechercheInvalideErreur(f"Type inconnu : {type_entree}")
    return [entree for entree in entrees if isinstance(entree, type_entree)]


def par_signifiant(
    entrees: list[Entree], signifiant: Signifiant
) -> list[Entree]:
    """Renvoie les entrées qui portent un signifiant (priorité ou idée)."""
    if not isinstance(signifiant, Signifiant):
        raise RechercheInvalideErreur(f"Signifiant inconnu : {signifiant}")
    return [entree for entree in entrees if signifiant in entree.signifiants]


def par_periode(
    entrees: list[Entree], debut: date, fin: date
) -> list[Entree]:
    """Renvoie les entrées notées entre deux dates, bornes comprises."""
    valider_date(debut)
    valider_date(fin)
    if debut > fin:
        raise DateInvalideErreur("Le début doit être avant la fin.")
    return [entree for entree in entrees if debut <= entree.date_log <= fin]


def par_mot_cle(entrees: list[Entree], mot_cle: str) -> list[Entree]:
    """Renvoie les entrées dont le nom ou la description contient le mot.

    Les majuscules et les minuscules ne sont pas distinguées.
    """
    if not isinstance(mot_cle, str) or mot_cle.strip() == "":
        raise RechercheInvalideErreur("Le mot-clé ne peut pas être vide.")
    mot = mot_cle.strip().lower()
    resultats = []
    for entree in entrees:
        texte = (entree.nom + " " + entree.description).lower()
        if mot in texte:
            resultats.append(entree)
    return resultats
