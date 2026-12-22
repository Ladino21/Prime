"""Tests de la sauvegarde et du rechargement du journal."""

import json
from datetime import date, time
from pathlib import Path

import pytest

from prime.collection import Categorie
from prime.entree import Signifiant
from prime.evenement import Evenement
from prime.exceptions import EntreeIntrouvableErreur, SauvegardeErreur
from prime.journal import Journal
from prime.note import Note
from prime.reflexion import Reflexion
from prime.stockage import (
    charger,
    entree_vers_dict,
    journal_vers_dict,
    sauvegarder,
)
from prime.tache import EtatTache, Tache

JOUR = date(2026, 12, 20)
LENDEMAIN = date(2026, 12, 21)


class NoteSpeciale(Note):
    """Type d'entrée que la sauvegarde ne connaît pas."""


def creer_journal() -> Journal:
    """Crée un journal avec chaque type d'entrée et une collection."""
    journal = Journal()
    seance = Tache("Courir 5 km", "Au parc", JOUR)
    seance.signifiants.add(Signifiant.PRIORITE)
    journal.ajouter(seance)
    journal.ajouter(Evenement("Cours de piano", JOUR, time(18, 30)))
    journal.ajouter(Evenement("Course", LENDEMAIN, date_log=JOUR))
    journal.ajouter(Note("Je progresse", date_log=JOUR))
    journal.ajouter(Reflexion("Bonne journée", 4, date_log=JOUR))

    sport = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    journal.ranger(seance.identifiant, sport.identifiant)
    journal.migrer(seance.identifiant, LENDEMAIN)
    return journal


def test_sauvegarder_et_charger(tmp_path: Path) -> None:
    """Le journal rechargé contient les mêmes données."""
    chemin = tmp_path / "donnees" / "journal.json"
    journal = creer_journal()
    sauvegarder(journal, chemin)
    copie = charger(chemin)

    assert journal_vers_dict(copie) == journal_vers_dict(journal)
    for avant, apres in zip(journal.entrees, copie.entrees):
        assert type(apres) is type(avant)
        assert apres.identifiant == avant.identifiant
        assert apres.date_creation == avant.date_creation


def test_details_recharges(tmp_path: Path) -> None:
    """Les états, les heures, l'humeur et les signifiants sont gardés."""
    chemin = tmp_path / "journal.json"
    sauvegarder(creer_journal(), chemin)
    seance, piano, course, _, bilan, copie = charger(chemin).entrees

    assert seance.etat == EtatTache.MIGREE
    assert copie.etat == EtatTache.A_FAIRE
    assert copie.signifiants == {Signifiant.PRIORITE}
    assert piano.heure == time(18, 30)
    assert course.heure is None
    assert course.date_evenement == LENDEMAIN
    assert course.date_log == JOUR
    assert bilan.humeur == 4


def test_journal_recharge_utilisable(tmp_path: Path) -> None:
    """Terminer une tâche rechargée fait avancer sa collection."""
    chemin = tmp_path / "journal.json"
    sauvegarder(creer_journal(), chemin)
    journal = charger(chemin)
    sport = journal.collections[0]
    assert sport.avancement() == 0

    journal.terminer(journal.taches_en_cours()[0].identifiant)
    assert sport.avancement() == 100


def test_journal_vide(tmp_path: Path) -> None:
    """Un journal vide peut être sauvegardé."""
    chemin = tmp_path / "journal.json"
    sauvegarder(Journal(), chemin)
    assert charger(chemin).entrees == []
    assert charger(chemin).collections == []


def test_remplacer_une_sauvegarde(tmp_path: Path) -> None:
    """La nouvelle sauvegarde remplace l'ancienne, sans autre fichier."""
    chemin = tmp_path / "journal.json"
    sauvegarder(creer_journal(), chemin)
    sauvegarder(Journal(), chemin)
    assert charger(chemin).entrees == []
    assert list(tmp_path.iterdir()) == [chemin]


def test_sauvegarde_refusee(tmp_path: Path) -> None:
    """Après une erreur, l'ancienne sauvegarde est intacte."""
    chemin = tmp_path / "journal.json"
    journal = creer_journal()
    sauvegarder(journal, chemin)
    ancien_texte = chemin.read_text(encoding="utf-8")

    # Cette note est rangée sans avoir été ajoutée au journal.
    journal.collections[0].ajouter(Note("Oubliée"))
    with pytest.raises(EntreeIntrouvableErreur):
        sauvegarder(journal, chemin)
    assert chemin.read_text(encoding="utf-8") == ancien_texte


def test_type_inconnu() -> None:
    """Un type d'entrée inconnu n'est pas sauvegardé."""
    with pytest.raises(SauvegardeErreur):
        entree_vers_dict(NoteSpeciale("Je progresse"))


def test_fichier_introuvable(tmp_path: Path) -> None:
    """Un fichier absent est signalé."""
    with pytest.raises(SauvegardeErreur):
        charger(tmp_path / "absent.json")


def test_fichier_illisible(tmp_path: Path) -> None:
    """Un contenu qui n'est pas un journal est refusé."""
    chemin = tmp_path / "journal.json"
    for texte in ["", "bonjour", "[]", "{}", '{"entrees": [3]}']:
        chemin.write_text(texte, encoding="utf-8")
        with pytest.raises(SauvegardeErreur):
            charger(chemin)


def test_valeur_modifiee(tmp_path: Path) -> None:
    """Une valeur incorrecte dans le fichier est refusée."""
    chemin = tmp_path / "journal.json"
    modifications = {
        "type": "inconnu",
        "nom": "",
        "date_log": "demain",
        "etat": "presque finie",
        "signifiants": ["?"],
    }
    for champ, valeur in modifications.items():
        donnees = journal_vers_dict(creer_journal())
        donnees["entrees"][0][champ] = valeur
        chemin.write_text(json.dumps(donnees), encoding="utf-8")
        with pytest.raises(SauvegardeErreur):
            charger(chemin)
