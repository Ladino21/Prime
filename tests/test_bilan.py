"""Tests du bilan d'une période."""

from datetime import date

from prime.bilan import Bilan
from prime.journal import Journal
from prime.note import Note
from prime.reflexion import Reflexion
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def creer_journal() -> Journal:
    """Crée un journal avec des tâches dans plusieurs états."""
    journal = Journal()
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    piano = Tache("Acheter un piano", date_log=JOUR)
    anglais = Tache("Réviser l'anglais", date_log=JOUR)
    for tache in [lecture, sport, piano, anglais]:
        journal.ajouter(tache)
    journal.ajouter(Note("Je progresse", date_log=JOUR))
    journal.ajouter(Reflexion("Bonne journée", 4, date_log=JOUR))
    journal.ajouter(Reflexion("Très bonne journée", 5, date_log=LENDEMAIN))

    journal.terminer(lecture.identifiant)
    journal.migrer(sport.identifiant, LENDEMAIN)
    journal.abandonner(piano.identifiant)
    return journal


def test_bilan_du_jour() -> None:
    """Seules les entrées du jour sont prises en compte."""
    bilan = Bilan(creer_journal().journal_quotidien(JOUR))
    # Une tâche est terminée et une autre est à faire : 50 %.
    assert bilan.taux_reussite == 50
    assert bilan.taches_migrees == 1
    assert bilan.humeur_moyenne == 4


def test_bilan_du_mois() -> None:
    """La copie d'une tâche migrée compte, mais pas l'originale."""
    bilan = Bilan(creer_journal().journal_mensuel(2026, 12))
    # Une tâche est terminée et deux sont à faire : 33 %.
    assert bilan.taux_reussite == 33
    assert bilan.taches_migrees == 1
    assert bilan.humeur_moyenne == 4.5


def test_compter() -> None:
    """Les tâches sont comptées selon leur état."""
    bilan = Bilan(creer_journal().journal_quotidien(JOUR))
    assert bilan.compter(EtatTache.ABANDONNEE) == 1
    assert bilan.compter(EtatTache.PLANIFIEE) == 0


def test_bilan_vide() -> None:
    """Sans tâche ni réflexion, il n'y a ni taux ni moyenne."""
    bilan = Bilan(Journal().journal_quotidien(JOUR))
    assert bilan.taux_reussite is None
    assert bilan.humeur_moyenne is None
    assert bilan.formater() == (
        "Bilan 20/12/2026\n"
        "----------------\n"
        "Taux de réussite : aucune tâche\n"
        "Tâches migrées : 0\n"
        "Humeur moyenne : aucune réflexion"
    )


def test_formater() -> None:
    """Le texte du bilan contient les trois chiffres."""
    bilan = Bilan(creer_journal().journal_mensuel(2026, 12))
    assert bilan.formater() == (
        "Bilan 12/2026\n"
        "-------------\n"
        "Taux de réussite : 33 %\n"
        "Tâches migrées : 1\n"
        "Humeur moyenne : 4.5 / 5"
    )
