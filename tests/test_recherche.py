"""Tests de la recherche d'entrées."""

from datetime import date

import pytest

from prime.entree import Entree, Signifiant
from prime.evenement import Evenement
from prime.exceptions import DateInvalideErreur, RechercheInvalideErreur
from prime.note import Note
from prime.recherche import par_mot_cle, par_periode, par_signifiant, par_type
from prime.reflexion import Reflexion
from prime.tache import Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def creer_entrees() -> list[Entree]:
    """Crée quelques entrées de progression personnelle."""
    lecture = Tache("Lire 10 pages", "Livre sur la confiance", JOUR)
    lecture.signifiants.add(Signifiant.PRIORITE)
    piano = Evenement("Cours de piano", LENDEMAIN)
    idee = Note("Lire avant de dormir", date_log=LENDEMAIN)
    idee.signifiants.add(Signifiant.IDEE)
    bilan = Reflexion("Bonne semaine de sport", 4, date_log=date(2027, 1, 3))
    return [lecture, piano, idee, bilan]


def test_par_type() -> None:
    """Chercher Note renvoie aussi les réflexions."""
    lecture, piano, idee, bilan = creer_entrees()
    entrees = [lecture, piano, idee, bilan]

    assert par_type(entrees, Tache) == [lecture]
    assert par_type(entrees, Evenement) == [piano]
    assert par_type(entrees, Note) == [idee, bilan]
    assert par_type(entrees, Reflexion) == [bilan]


def test_par_type_invalide() -> None:
    """Seul un type d'entrée est accepté."""
    for type_entree in ["Tache", str, 3]:
        with pytest.raises(RechercheInvalideErreur):
            par_type([], type_entree)


def test_par_signifiant() -> None:
    """Les entrées sont filtrées selon leur signifiant."""
    lecture, piano, idee, bilan = creer_entrees()
    entrees = [lecture, piano, idee, bilan]

    assert par_signifiant(entrees, Signifiant.PRIORITE) == [lecture]
    assert par_signifiant(entrees, Signifiant.IDEE) == [idee]
    with pytest.raises(RechercheInvalideErreur):
        par_signifiant(entrees, "*")


def test_par_periode() -> None:
    """Les deux dates de la période sont comprises."""
    lecture, piano, idee, bilan = creer_entrees()
    entrees = [lecture, piano, idee, bilan]

    assert par_periode(entrees, JOUR, LENDEMAIN) == [lecture, piano, idee]
    assert par_periode(entrees, LENDEMAIN, LENDEMAIN) == [piano, idee]
    assert par_periode(entrees, date(2027, 1, 1), date(2027, 1, 31)) == [
        bilan
    ]


def test_par_periode_invalide() -> None:
    """Le début doit être une date avant la fin."""
    with pytest.raises(DateInvalideErreur):
        par_periode([], LENDEMAIN, JOUR)
    with pytest.raises(DateInvalideErreur):
        par_periode([], "2026-12-20", LENDEMAIN)


def test_par_mot_cle() -> None:
    """Le mot est cherché dans le nom et la description."""
    lecture, piano, idee, bilan = creer_entrees()
    entrees = [lecture, piano, idee, bilan]

    assert par_mot_cle(entrees, "lire") == [lecture, idee]
    assert par_mot_cle(entrees, "  CONFIANCE ") == [lecture]
    assert par_mot_cle(entrees, "méditer") == []


def test_par_mot_cle_invalide() -> None:
    """Un mot-clé vide est refusé."""
    for mot_cle in ["", "   ", None]:
        with pytest.raises(RechercheInvalideErreur):
            par_mot_cle([], mot_cle)
