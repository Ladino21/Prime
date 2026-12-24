"""Tests des cas limites de la bibliothèque."""

from datetime import date
from pathlib import Path

import pytest

from prime.exceptions import (
    DateInvalideErreur,
    SauvegardeErreur,
    TransitionInterditeErreur,
)
from prime.journal import Journal
from prime.recherche import par_periode
from prime.stockage import sauvegarder
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def test_sauvegarde_impossible(tmp_path: Path) -> None:
    """Un chemin où l'on ne peut pas écrire est signalé."""
    fichier = tmp_path / "notes.txt"
    fichier.write_text("Ceci n'est pas un dossier.", encoding="utf-8")
    with pytest.raises(SauvegardeErreur):
        sauvegarder(Journal(), fichier / "journal.json")


def test_taches_de_meme_nom() -> None:
    """Terminer une tâche ne change pas celle qui a le même nom."""
    journal = Journal()
    premiere = Tache("Lire 10 pages", date_log=JOUR)
    seconde = Tache("Lire 10 pages", date_log=JOUR)
    journal.ajouter(premiere)
    journal.ajouter(seconde)

    journal.terminer(premiere.identifiant)
    assert premiere.etat == EtatTache.TERMINEE
    assert seconde.etat == EtatTache.A_FAIRE


def test_migrer_un_jour_vide() -> None:
    """Migrer un jour sans tâche ne crée rien."""
    journal = Journal()
    assert journal.migrer_jour(JOUR, LENDEMAIN) == []
    assert journal.entrees == []


def test_migrer_deux_fois_le_meme_jour() -> None:
    """Une seconde migration ne crée pas de copie en double."""
    journal = Journal()
    journal.ajouter(Tache("Courir 20 minutes", date_log=JOUR))
    assert len(journal.migrer_jour(JOUR, LENDEMAIN)) == 1
    assert journal.migrer_jour(JOUR, LENDEMAIN) == []
    assert len(journal.entrees) == 2


def test_migration_refusee_sans_effet() -> None:
    """Une migration vers le même jour ne modifie pas le journal."""
    journal = Journal()
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    journal.ajouter(sport)
    with pytest.raises(DateInvalideErreur):
        journal.migrer(sport.identifiant, JOUR)
    assert sport.etat == EtatTache.A_FAIRE
    assert journal.entrees == [sport]


def test_terminer_une_tache_migree() -> None:
    """Après une migration, seule la copie peut être terminée."""
    journal = Journal()
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    journal.ajouter(sport)
    copie = journal.migrer(sport.identifiant, LENDEMAIN)

    with pytest.raises(TransitionInterditeErreur):
        journal.terminer(sport.identifiant)
    journal.terminer(copie.identifiant)
    assert copie.etat == EtatTache.TERMINEE


def test_fevrier_bissextile() -> None:
    """Le 29 février est accepté et migre vers le 1er mars."""
    journal = Journal()
    journal.ajouter(Tache("Méditer", date_log=date(2028, 2, 29)))
    copies = journal.migrer_mois(2028, 2)
    assert copies[0].date_log == date(2028, 3, 1)


def test_periode_d_un_seul_jour() -> None:
    """Une période peut commencer et finir le même jour."""
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=LENDEMAIN)
    assert par_periode([lecture, sport], JOUR, JOUR) == [lecture]
