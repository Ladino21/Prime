"""Tests de l'affichage des journaux."""

from datetime import date, time

import pytest

from prime.affichage import (
    afficher_journal,
    barrer,
    formater_entree,
    formater_journal,
)
from prime.entree import Signifiant
from prime.evenement import Evenement
from prime.journaux import JournalMensuel, JournalQuotidien
from prime.note import Note
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


def test_symboles_des_taches() -> None:
    """Chaque état a son affichage."""
    attendus = {
        EtatTache.A_FAIRE: "• Lire",
        EtatTache.TERMINEE: "× Lire",
        EtatTache.MIGREE: "> Lire",
        EtatTache.PLANIFIEE: "< Lire",
        EtatTache.ABANDONNEE: "• " + barrer("Lire"),
    }
    for etat, ligne in attendus.items():
        assert formater_entree(Tache("Lire", etat=etat)) == ligne


def test_barrer() -> None:
    """Chaque lettre est suivie du caractère qui la barre."""
    assert barrer("ab") == "a\u0336b\u0336"


def test_note_et_description() -> None:
    """La description est affichée entre parenthèses."""
    assert formater_entree(Note("Je progresse")) == "– Je progresse"
    note = Note("Je progresse", "surtout le matin")
    assert formater_entree(note) == "– Je progresse (surtout le matin)"


def test_evenement() -> None:
    """L'heure est affichée seulement si elle existe."""
    cours = Evenement("Cours de piano", JOUR, time(9, 5))
    assert formater_entree(cours) == "○ 09:05 Cours de piano"
    assert formater_entree(Evenement("Course", JOUR)) == "○ Course"


def test_signifiants() -> None:
    """La priorité est toujours affichée avant l'idée."""
    tache = Tache("Lire")
    tache.signifiants.add(Signifiant.IDEE)
    tache.signifiants.add(Signifiant.PRIORITE)
    assert formater_entree(tache) == "* ! • Lire"


def test_journal_quotidien() -> None:
    """Les entrées du jour sont affichées sous le titre."""
    entrees = [Tache("Lire", date_log=JOUR), Note("Bien", date_log=JOUR)]
    texte = formater_journal(JournalQuotidien(JOUR, entrees))
    assert texte == (
        "Journal 20/12/2026\n"
        "------------------\n"
        "• Lire\n"
        "– Bien"
    )


def test_journal_mensuel() -> None:
    """Les entrées du mois sont regroupées par jour."""
    entrees = [Tache("Lire", date_log=JOUR), Note("Bien", date_log=LENDEMAIN)]
    texte = formater_journal(JournalMensuel(2026, 12, entrees))
    assert texte == (
        "Journal 12/2026\n"
        "---------------\n"
        "20/12\n"
        "  • Lire\n"
        "21/12\n"
        "  – Bien"
    )


def test_journal_vide(capsys: pytest.CaptureFixture[str]) -> None:
    """Un journal vide affiche un message."""
    afficher_journal(JournalQuotidien(JOUR, []))
    sortie = capsys.readouterr().out
    assert sortie == (
        "Journal 20/12/2026\n"
        "------------------\n"
        "Aucune entrée.\n"
    )
