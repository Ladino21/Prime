"""Tests de l'affichage des journaux et de l'export Markdown."""

from datetime import date, time
from pathlib import Path

import pytest

from prime.affichage import (
    afficher_journal,
    barrer,
    enregistrer_markdown,
    exporter_markdown,
    formater_entree,
    formater_entree_markdown,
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


def test_entree_markdown() -> None:
    """Les symboles « * » et « > » sont protégés en Markdown."""
    tache = Tache("Lire", date_log=JOUR)
    tache.signifiants.add(Signifiant.PRIORITE)
    assert formater_entree_markdown(tache) == "- \\* • Lire"

    tache.migrer(LENDEMAIN)
    assert formater_entree_markdown(tache) == "- \\* \\> Lire"
    assert formater_entree_markdown(Note("Bien")) == "- – Bien"


def test_markdown_quotidien() -> None:
    """Le journal du jour devient un titre suivi d'une liste."""
    entrees = [Tache("Lire", date_log=JOUR), Note("Bien", date_log=JOUR)]
    texte = exporter_markdown(JournalQuotidien(JOUR, entrees))
    assert texte == (
        "# Journal 20/12/2026\n"
        "\n"
        "- • Lire\n"
        "- – Bien\n"
    )


def test_markdown_mensuel() -> None:
    """Chaque jour du mois devient un sous-titre."""
    entrees = [Tache("Lire", date_log=JOUR), Note("Bien", date_log=LENDEMAIN)]
    texte = exporter_markdown(JournalMensuel(2026, 12, entrees))
    assert texte == (
        "# Journal 12/2026\n"
        "\n"
        "## 20/12\n"
        "\n"
        "- • Lire\n"
        "\n"
        "## 21/12\n"
        "\n"
        "- – Bien\n"
    )


def test_markdown_vide() -> None:
    """Un journal vide garde son titre et un message."""
    texte = exporter_markdown(JournalQuotidien(JOUR, []))
    assert texte == "# Journal 20/12/2026\n\nAucune entrée.\n"


def test_enregistrer_markdown(tmp_path: Path) -> None:
    """Le fichier est créé, avec ses dossiers, en UTF-8."""
    chemin = tmp_path / "exports" / "journal.md"
    journal = JournalQuotidien(JOUR, [Tache("Lire", date_log=JOUR)])
    enregistrer_markdown(journal, chemin)
    assert chemin.read_text(encoding="utf-8") == exporter_markdown(journal)
