"""Tests du journal principal, de la migration et de l'index."""

from datetime import date

import pytest

from prime.collection import Categorie
from prime.entree import Signifiant
from prime.exceptions import (
    CollectionIntrouvableErreur,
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


def test_journal_futur() -> None:
    """Le journal futur part d'aujourd'hui par défaut."""
    journal = Journal()
    passee = Tache("Lire 10 pages", date_log=JOUR)
    piano = Tache("Apprendre un morceau", date_log=date(2099, 1, 1))
    journal.ajouter(passee)
    journal.ajouter(piano)

    assert journal.journal_futur().entrees == [piano]
    assert journal.journal_futur(date(2000, 1, 1)).entrees == [passee, piano]


def test_creer_et_trouver_collection() -> None:
    """Une collection créée est retrouvée par son identifiant."""
    journal = Journal()
    lecture = journal.creer_collection("Lire", Categorie.APPRENTISSAGE)
    assert journal.collections == [lecture]
    assert journal.trouver_collection(lecture.identifiant) is lecture

    journal.supprimer_collection(lecture.identifiant)
    assert journal.collections == []
    with pytest.raises(CollectionIntrouvableErreur):
        journal.trouver_collection(lecture.identifiant)
    with pytest.raises(CollectionIntrouvableErreur):
        journal.supprimer_collection("inconnu")


def test_ranger() -> None:
    """Seule une entrée du journal peut être rangée."""
    journal = Journal()
    sport = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    seance = Tache("Courir 20 minutes")
    journal.ajouter(seance)
    journal.ranger(seance.identifiant, sport.identifiant)
    assert sport.entrees == [seance]

    with pytest.raises(EntreeIntrouvableErreur):
        journal.ranger("inconnu", sport.identifiant)
    with pytest.raises(CollectionIntrouvableErreur):
        journal.ranger(seance.identifiant, "inconnu")


def test_supprimer_entree_rangee() -> None:
    """Une entrée supprimée du journal quitte aussi ses collections."""
    journal = Journal()
    sport = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    seance = Tache("Courir 20 minutes")
    journal.ajouter(seance)
    journal.ranger(seance.identifiant, sport.identifiant)
    journal.supprimer(seance.identifiant)
    assert sport.entrees == []


def test_migration_et_collection() -> None:
    """La copie d'une tâche migrée reste dans la même collection."""
    journal = Journal()
    sport = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    seance = Tache("Courir 5 km", date_log=JOUR)
    journal.ajouter(seance)
    journal.ranger(seance.identifiant, sport.identifiant)

    copie = journal.migrer(seance.identifiant, LENDEMAIN)
    plus_tard = journal.planifier(copie.identifiant, date(2027, 1, 10))
    assert sport.entrees == [seance, copie, plus_tard]

    # Seule la dernière copie compte : elle est terminée, donc 100 %.
    journal.terminer(plus_tard.identifiant)
    assert sport.avancement() == 100


def test_index() -> None:
    """L'index classe les collections par catégorie, puis par nom."""
    journal = Journal()
    piano = journal.creer_collection("Piano", Categorie.APPRENTISSAGE)
    anglais = journal.creer_collection("anglais", Categorie.APPRENTISSAGE)
    course = journal.creer_collection("Courir un 10 km", Categorie.SANTE)

    assert journal.index() == {
        "santé": [course],
        "apprentissage": [anglais, piano],
        "travail": [],
        "personnel": [],
    }
