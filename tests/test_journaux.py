"""Tests des journaux quotidien, mensuel et futur."""

from datetime import date

import pytest

from prime.evenement import Evenement
from prime.exceptions import DateInvalideErreur
from prime.journaux import (
    JournalFutur,
    JournalMensuel,
    JournalPeriode,
    JournalQuotidien,
)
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


def test_journal_futur() -> None:
    """Le journal futur garde seulement les entrées à venir."""
    passee = Tache("Lire 10 pages", date_log=JOUR)
    piano = Evenement("Audition de piano", date(2027, 1, 15))
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    journal = JournalFutur(JOUR, [piano, passee, sport])

    assert journal.depuis == JOUR
    assert journal.titre == "futur après le 20/12/2026"
    assert journal.entrees == [sport, piano]


def test_prochains_jours() -> None:
    """Les 7 prochains jours ne contiennent pas les entrées plus lointaines."""
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    lecture = Tache("Finir un livre", date_log=date(2026, 12, 27))
    piano = Evenement("Audition de piano", date(2027, 1, 15))
    journal = JournalFutur(JOUR, [sport, lecture, piano])

    assert journal.prochains_jours() == [sport, lecture]
    assert journal.prochains_jours(1) == [sport]
    for nombre in [0, -3, "7", True]:
        with pytest.raises(DateInvalideErreur):
            journal.prochains_jours(nombre)


def test_futur_par_mois() -> None:
    """Les entrées à venir sont regroupées par mois."""
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    piano = Evenement("Audition de piano", date(2027, 1, 15))
    lecture = Tache("Lire un roman", date_log=date(2027, 1, 2))
    journal = JournalFutur(JOUR, [sport, piano, lecture])

    assert journal.par_mois() == {
        "12/2026": [sport],
        "01/2027": [lecture, piano],
    }


def test_futur_date_invalide() -> None:
    """Le jour de départ doit être une date."""
    with pytest.raises(DateInvalideErreur):
        JournalFutur("2026-12-20", [])
