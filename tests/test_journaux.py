"""Tests des journaux quotidien et mensuel."""

from datetime import date

import pytest

from prime.evenement import Evenement
from prime.exceptions import DateInvalideErreur
from prime.journaux import JournalMensuel, JournalPeriode, JournalQuotidien
from prime.note import Note
from prime.tache import Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def test_journal_periode_abstrait() -> None:
    """La classe JournalPeriode ne peut pas être utilisée directement."""
    with pytest.raises(TypeError):
        JournalPeriode([])


def test_journal_quotidien() -> None:
    """Le journal quotidien contient seulement les entrées du jour."""
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    note = Note("Je me concentre mieux le matin", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    journal = JournalQuotidien(JOUR, [lecture, sport, note])

    assert journal.jour == JOUR
    assert journal.titre == "20/12/2026"
    assert journal.entrees == [lecture, note]


def test_journal_mensuel() -> None:
    """Le journal mensuel classe les entrées du mois par date."""
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    autre_mois = Note("Bilan", date_log=date(2026, 11, 20))
    autre_annee = Note("Bilan", date_log=date(2025, 12, 20))
    journal = JournalMensuel(
        2026, 12, [sport, lecture, autre_mois, autre_annee]
    )

    assert journal.premier_jour == date(2026, 12, 1)
    assert journal.titre == "12/2026"
    assert journal.entrees == [lecture, sport]


def test_calendrier() -> None:
    """Le calendrier regroupe les entrées par jour."""
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    note = Note("Bonne séance", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    journal = JournalMensuel(2026, 12, [sport, lecture, note])
    assert journal.calendrier() == {JOUR: [lecture, note], LENDEMAIN: [sport]}


def test_selection_par_type() -> None:
    """Les tâches et les événements peuvent être lus séparément."""
    a_faire = Tache("Lire 10 pages", date_log=JOUR)
    terminee = Tache("Méditer", date_log=JOUR)
    terminee.terminer()
    cours = Evenement("Cours de piano", JOUR)
    journal = JournalQuotidien(JOUR, [a_faire, terminee, cours])

    assert journal.taches == [a_faire, terminee]
    assert journal.taches_en_cours == [a_faire]
    assert journal.evenements == [cours]


def test_entrees_protegees() -> None:
    """Modifier la liste renvoyée ne modifie pas le journal."""
    journal = JournalQuotidien(JOUR, [Note("Bonne séance", date_log=JOUR)])
    journal.entrees.clear()
    assert len(journal.entrees) == 1


def test_periode_invalide() -> None:
    """Un jour ou un mois incorrect est refusé."""
    with pytest.raises(DateInvalideErreur):
        JournalQuotidien("2026-12-20", [])
    for mois in [0, 13, "décembre"]:
        with pytest.raises(DateInvalideErreur):
            JournalMensuel(2026, mois, [])
