"""Tests des tâches."""

from datetime import date

import pytest

from prime.entree import Signifiant
from prime.exceptions import DateInvalideErreur, TransitionInterditeErreur
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 19)
LENDEMAIN = date(2026, 12, 20)


def test_nouvelle_tache() -> None:
    """Une nouvelle tâche est à faire."""
    tache = Tache("Réviser", "Chapitre 3", JOUR)
    assert tache.nom == "Réviser"
    assert tache.description == "Chapitre 3"
    assert tache.date_log == JOUR
    assert tache.etat == EtatTache.A_FAIRE
    assert tache.symbole == "•"


def test_terminer() -> None:
    """Une tâche peut être terminée."""
    tache = Tache("Réviser")
    tache.terminer()
    assert tache.etat == EtatTache.TERMINEE
    assert tache.symbole == "×"


def test_abandonner() -> None:
    """Une tâche peut être abandonnée."""
    tache = Tache("Réviser")
    tache.abandonner()
    assert tache.etat == EtatTache.ABANDONNEE
    assert tache.symbole == "•"


def test_migrer() -> None:
    """Migrer garde l'ancienne tâche et crée une copie à faire."""
    tache = Tache("Réviser", "Chapitre 3", JOUR)
    tache.signifiants.add(Signifiant.PRIORITE)
    copie = tache.migrer(LENDEMAIN)

    assert tache.etat == EtatTache.MIGREE
    assert tache.symbole == ">"
    assert tache.date_log == JOUR
    assert copie.etat == EtatTache.A_FAIRE
    assert copie.date_log == LENDEMAIN
    assert copie.nom == "Réviser"
    assert copie.description == "Chapitre 3"
    assert copie.signifiants == {Signifiant.PRIORITE}
    assert copie.identifiant != tache.identifiant


def test_planifier() -> None:
    """Planifier garde l'ancienne tâche et crée une copie à faire."""
    tache = Tache("Réviser", date_log=JOUR)
    copie = tache.planifier(LENDEMAIN)
    assert tache.etat == EtatTache.PLANIFIEE
    assert tache.symbole == "<"
    assert copie.etat == EtatTache.A_FAIRE
    assert copie.date_log == LENDEMAIN


def test_migrer_vers_une_date_invalide() -> None:
    """Si la date est incorrecte, la tâche reste à faire."""
    tache = Tache("Réviser", date_log=JOUR)
    with pytest.raises(DateInvalideErreur):
        tache.migrer(JOUR)
    with pytest.raises(DateInvalideErreur):
        tache.migrer("demain")
    assert tache.etat == EtatTache.A_FAIRE


def test_transitions_interdites() -> None:
    """Une tâche qui n'est plus à faire ne peut plus changer d'état."""
    for etat in EtatTache:
        if etat == EtatTache.A_FAIRE:
            continue
        tache = Tache("Réviser", date_log=JOUR, etat=etat)
        with pytest.raises(TransitionInterditeErreur):
            tache.terminer()
        with pytest.raises(TransitionInterditeErreur):
            tache.abandonner()
        with pytest.raises(TransitionInterditeErreur):
            tache.migrer(LENDEMAIN)
        with pytest.raises(TransitionInterditeErreur):
            tache.planifier(LENDEMAIN)
        assert tache.etat == etat
