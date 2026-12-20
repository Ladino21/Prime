"""Tests des réflexions personnelles."""

from datetime import date

import pytest

from prime.exceptions import HumeurInvalideErreur, NomInvalideErreur
from prime.journal import Journal
from prime.note import Note
from prime.reflexion import Reflexion

JOUR = date(2026, 12, 20)


def test_reflexion() -> None:
    """Une réflexion est une note avec une humeur."""
    reflexion = Reflexion("J'ai osé parler", 4, "Pendant l'exposé", JOUR)
    assert isinstance(reflexion, Note)
    assert reflexion.nom == "J'ai osé parler"
    assert reflexion.humeur == 4
    assert reflexion.description == "Pendant l'exposé"
    assert reflexion.date_log == JOUR
    assert reflexion.symbole == "–"


def test_humeurs_limites() -> None:
    """Les humeurs 1 et 5 sont acceptées."""
    assert Reflexion("Journée difficile", 1).humeur == 1
    assert Reflexion("Très belle journée", 5).humeur == 5


def test_humeur_invalide() -> None:
    """Une humeur hors limites ou qui n'est pas un entier est refusée."""
    for humeur in [0, 6, -1, 3.5, "4", None, True]:
        with pytest.raises(HumeurInvalideErreur):
            Reflexion("Ma journée", humeur)


def test_modifier_humeur() -> None:
    """Une modification refusée garde l'ancienne humeur."""
    reflexion = Reflexion("Ma journée", 2)
    reflexion.humeur = 3
    with pytest.raises(HumeurInvalideErreur):
        reflexion.humeur = 10
    assert reflexion.humeur == 3


def test_nom_vide() -> None:
    """Une réflexion suit les mêmes règles de nom qu'une note."""
    with pytest.raises(NomInvalideErreur):
        Reflexion("  ", 3)


def test_reflexion_dans_le_journal() -> None:
    """Une réflexion apparaît dans le journal de son jour."""
    journal = Journal()
    reflexion = Reflexion("Je progresse", 4, date_log=JOUR)
    journal.ajouter(reflexion)
    assert journal.journal_quotidien(JOUR).entrees == [reflexion]
