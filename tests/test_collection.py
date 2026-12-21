"""Tests des collections."""

import pytest

from prime.collection import Categorie, Collection
from prime.exceptions import (
    CategorieInvalideErreur,
    EntreeIntrouvableErreur,
    NomInvalideErreur,
)
from prime.note import Note
from prime.tache import EtatTache, Tache


def test_creer_collection() -> None:
    """Une collection a un nom, une catégorie et un identifiant."""
    lecture = Collection(
        "  Lire 12 livres  ", Categorie.APPRENTISSAGE, "Un par mois"
    )
    autre = Collection("Lire 12 livres", Categorie.APPRENTISSAGE)

    assert lecture.nom == "Lire 12 livres"
    assert lecture.categorie == Categorie.APPRENTISSAGE
    assert lecture.description == "Un par mois"
    assert lecture.entrees == []
    assert lecture.identifiant != autre.identifiant


def test_collection_invalide() -> None:
    """Le nom et la catégorie sont vérifiés."""
    with pytest.raises(NomInvalideErreur):
        Collection("   ", Categorie.SANTE)
    with pytest.raises(CategorieInvalideErreur):
        Collection("Courir un 10 km", "santé")


def test_ajouter_et_retirer() -> None:
    """Une entrée peut être rangée puis retirée."""
    sport = Collection("Courir un 10 km", Categorie.SANTE)
    seance = Tache("Courir 20 minutes")
    sport.ajouter(seance)
    assert sport.contient(seance.identifiant)
    assert sport.entrees == [seance]

    sport.retirer(seance.identifiant)
    assert not sport.contient(seance.identifiant)
    with pytest.raises(EntreeIntrouvableErreur):
        sport.retirer(seance.identifiant)


def test_avancement() -> None:
    """L'avancement compte les tâches terminées parmi les tâches utiles."""
    projet = Collection("Apprendre le piano", Categorie.PERSONNEL)
    assert projet.avancement() == 0

    gammes = Tache("Faire les gammes")
    morceau = Tache("Apprendre un morceau")
    solfege = Tache("Réviser le solfège")
    abandon = Tache("Acheter un piano")
    migree = Tache("Prendre un cours", etat=EtatTache.MIGREE)
    for entree in [gammes, morceau, solfege, abandon, migree, Note("Super")]:
        projet.ajouter(entree)
    gammes.terminer()
    abandon.abandonner()

    # Il reste 3 tâches utiles, dont 1 terminée : 33 %.
    assert projet.avancement() == 33
    morceau.terminer()
    solfege.terminer()
    assert projet.avancement() == 100
