"""Tests du journal principal et de la migration."""

from datetime import date

import pytest

from prime.entree import Signifiant
from prime.exceptions import (
    DateInvalideErreur,
    EntreeIntrouvableErreur,
    TransitionInterditeErreur,
)
from prime.journal import Journal
from prime.note import Note
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def test_ajouter_et_trouver() -> None:
    """Deux entrées de même nom restent distinctes."""
    journal = Journal()
    premiere = Tache("Lire 10 pages", "Avant de dormir")
    seconde = Tache("Lire 10 pages")
    journal.ajouter(premiere)
    journal.ajouter(seconde)

    assert journal.entrees == [premiere, seconde]
    assert journal.trouver(premiere.identifiant) is premiere
    assert journal.journal_quotidien().entrees == [premiere, seconde]


def test_supprimer() -> None:
    """Une entrée supprimée n'est plus dans le journal."""
    journal = Journal()
    tache = Tache("Lire 10 pages")
    journal.ajouter(tache)
    journal.supprimer(tache.identifiant)
    assert journal.entrees == []


def test_identifiant_inconnu() -> None:
    """Un identifiant inconnu est refusé."""
    journal = Journal()
    with pytest.raises(EntreeIntrouvableErreur):
        journal.trouver("inconnu")
    with pytest.raises(EntreeIntrouvableErreur):
        journal.supprimer("inconnu")
    with pytest.raises(EntreeIntrouvableErreur):
        journal.terminer("inconnu")


def test_taches_en_cours() -> None:
    """Seules les tâches à faire sont en cours."""
    journal = Journal()
    lecture = Tache("Lire 10 pages")
    sport = Tache("Courir 20 minutes")
    piano = Tache("Apprendre un morceau")
    for entree in [lecture, sport, piano, Note("Bonne journée")]:
        journal.ajouter(entree)

    journal.terminer(lecture.identifiant)
    journal.abandonner(piano.identifiant)
    assert lecture.etat == EtatTache.TERMINEE
    assert piano.etat == EtatTache.ABANDONNEE
    assert journal.taches_en_cours() == [sport]


def test_migrer_une_tache() -> None:
    """La copie est ajoutée et la tâche d'origine reste visible."""
    journal = Journal()
    tache = Tache("Courir 20 minutes", date_log=JOUR)
    tache.signifiants.add(Signifiant.PRIORITE)
    journal.ajouter(tache)
    copie = journal.migrer(tache.identifiant, LENDEMAIN)

    assert tache.etat == EtatTache.MIGREE
    assert copie.signifiants == {Signifiant.PRIORITE}
    assert journal.journal_quotidien(JOUR).entrees == [tache]
    assert journal.journal_quotidien(LENDEMAIN).entrees == [copie]


def test_planifier_une_tache() -> None:
    """Une tâche planifiée a une copie dans un mois à venir."""
    journal = Journal()
    tache = Tache("Courir 10 km", date_log=JOUR)
    journal.ajouter(tache)
    copie = journal.planifier(tache.identifiant, date(2027, 3, 1))

    assert tache.etat == EtatTache.PLANIFIEE
    assert journal.journal_mensuel(2027, 3).entrees == [copie]


def test_migration_refusee() -> None:
    """Après une erreur, le journal n'a pas changé."""
    journal = Journal()
    tache = Tache("Courir 20 minutes", date_log=JOUR)
    journal.ajouter(tache)
    with pytest.raises(DateInvalideErreur):
        journal.migrer(tache.identifiant, JOUR)
    with pytest.raises(DateInvalideErreur):
        journal.migrer_jour(JOUR, "demain")

    assert journal.entrees == [tache]
    assert tache.etat == EtatTache.A_FAIRE


def test_migrer_une_note() -> None:
    """Une note ne peut pas être migrée."""
    journal = Journal()
    note = Note("Je progresse", date_log=JOUR)
    journal.ajouter(note)
    with pytest.raises(TransitionInterditeErreur):
        journal.migrer(note.identifiant, LENDEMAIN)


def test_migrer_jour() -> None:
    """Seules les tâches à faire du jour sont migrées."""
    journal = Journal()
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    for entree in [lecture, sport, Note("Bonne journée", date_log=JOUR)]:
        journal.ajouter(entree)
    journal.terminer(lecture.identifiant)
    copies = journal.migrer_jour(JOUR, LENDEMAIN)

    assert [copie.nom for copie in copies] == ["Courir 20 minutes"]
    assert journal.taches_en_cours() == copies
    assert lecture.etat == EtatTache.TERMINEE
    assert sport.etat == EtatTache.MIGREE


def test_migrer_mois() -> None:
    """Les tâches passent au 1er du mois suivant."""
    journal = Journal()
    journal.ajouter(Tache("Lire un livre", date_log=date(2026, 11, 30)))

    copies = journal.migrer_mois(2026, 11)
    assert copies[0].date_log == date(2026, 12, 1)

    # Décembre est suivi de janvier de l'année d'après.
    copies = journal.migrer_mois(2026, 12)
    assert copies[0].date_log == date(2027, 1, 1)
    assert journal.taches_en_cours() == copies
