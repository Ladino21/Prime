"""Tests des entrées, des événements et des notes."""

from datetime import date, datetime, time

import pytest

from prime.entree import Entree
from prime.evenement import Evenement
from prime.exceptions import DateInvalideErreur, NomInvalideErreur
from prime.note import Note

JOUR = date(2026, 12, 19)


def test_entree_abstraite() -> None:
    """La classe Entree ne peut pas être utilisée directement."""
    with pytest.raises(TypeError):
        Entree("Impossible")


def test_note() -> None:
    """Une note va par défaut dans le journal du jour."""
    note = Note("  Courses ", "Pain")
    assert note.nom == "Courses"
    assert note.description == "Pain"
    assert note.date_log == date.today()
    assert note.symbole == "–"


def test_identifiants_uniques() -> None:
    """Deux entrées de même nom ont des identifiants différents."""
    assert Note("Courses").identifiant != Note("Courses").identifiant


def test_restaurer() -> None:
    """Une entrée sauvegardée retrouve son identifiant et sa création."""
    note = Note("Courses")
    creation = datetime(2026, 12, 1, 8, 30)
    note.restaurer("abc", creation)
    assert note.identifiant == "abc"
    assert note.date_creation == creation


def test_nom_invalide() -> None:
    """Un nom vide ou qui n'est pas un texte est refusé."""
    for nom in ["", "   ", None, 12]:
        with pytest.raises(NomInvalideErreur):
            Note(nom)


def test_date_invalide() -> None:
    """Un texte ou un datetime n'est pas accepté comme date."""
    for valeur in ["2026-12-19", datetime(2026, 12, 19)]:
        with pytest.raises(DateInvalideErreur):
            Note("Courses", date_log=valeur)


def test_evenement() -> None:
    """Un événement a une date et une heure."""
    evenement = Evenement("Réunion", JOUR, time(14, 0))
    assert evenement.date_evenement == JOUR
    assert evenement.heure == time(14, 0)
    assert evenement.date_log == JOUR
    assert evenement.symbole == "○"


def test_evenement_sans_heure() -> None:
    """L'heure d'un événement est optionnelle."""
    assert Evenement("Réunion", JOUR).heure is None


def test_evenement_invalide() -> None:
    """Une date ou une heure incorrecte est refusée."""
    with pytest.raises(DateInvalideErreur):
        Evenement("Réunion", "demain")
    with pytest.raises(DateInvalideErreur):
        Evenement("Réunion", JOUR, "14h")
