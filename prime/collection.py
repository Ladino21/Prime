"""Collections : projets personnels qui regroupent des entrées."""

import logging
from enum import Enum
from uuid import uuid4

from prime.entree import Entree
from prime.exceptions import (
    CategorieInvalideErreur,
    EntreeIntrouvableErreur,
    NomInvalideErreur,
)
from prime.tache import EtatTache, Tache

logger = logging.getLogger(__name__)

# Seules ces tâches comptent dans l'avancement d'une collection.
ETATS_COMPTES = [EtatTache.A_FAIRE, EtatTache.TERMINEE]


class Categorie(Enum):
    """Domaine de vie d'une collection."""

    SANTE = "santé"
    APPRENTISSAGE = "apprentissage"
    TRAVAIL = "travail"
    PERSONNEL = "personnel"


class Collection:
    """Projet personnel, par exemple « Lire 12 livres cette année »."""

    def __init__(
        self, nom: str, categorie: Categorie, description: str = ""
    ) -> None:
        """Crée une collection vide."""
        if not isinstance(categorie, Categorie):
            raise CategorieInvalideErreur(f"Catégorie inconnue : {categorie}")
        self.nom = nom
        self.description = description
        self._categorie = categorie
        self._identifiant = str(uuid4())
        self._entrees: dict[str, Entree] = {}

    @property
    def nom(self) -> str:
        """Renvoie le nom."""
        return self._nom

    @nom.setter
    def nom(self, valeur: str) -> None:
        """Modifie le nom, qui ne doit pas être vide."""
        if not isinstance(valeur, str) or valeur.strip() == "":
            raise NomInvalideErreur("Le nom ne peut pas être vide.")
        self._nom = valeur.strip()

    @property
    def categorie(self) -> Categorie:
        """Renvoie la catégorie."""
        return self._categorie

    @property
    def identifiant(self) -> str:
        """Renvoie l'identifiant unique."""
        return self._identifiant

    @property
    def entrees(self) -> list[Entree]:
        """Renvoie les entrées, dans l'ordre d'ajout."""
        return list(self._entrees.values())

    def restaurer(self, identifiant: str) -> None:
        """Remet l'identifiant d'origine d'une collection sauvegardée."""
        self._identifiant = identifiant

    def ajouter(self, entree: Entree) -> None:
        """Range une entrée dans la collection."""
        self._entrees[entree.identifiant] = entree
        logger.info("Entrée rangée dans « %s »", self._nom)

    def retirer(self, identifiant: str) -> None:
        """Retire une entrée de la collection."""
        if identifiant not in self._entrees:
            message = f"L'entrée {identifiant} n'est pas dans « {self._nom} »."
            logger.error(message)
            raise EntreeIntrouvableErreur(message)
        del self._entrees[identifiant]

    def contient(self, identifiant: str) -> bool:
        """Indique si l'entrée est dans la collection."""
        return identifiant in self._entrees

    def avancement(self) -> int:
        """Renvoie le pourcentage de tâches terminées, de 0 à 100.

        Une tâche migrée ou planifiée a une copie qui la remplace, et une
        tâche abandonnée ne compte plus : on ne les prend pas en compte.
        """
        comptees = 0
        terminees = 0
        for entree in self._entrees.values():
            if isinstance(entree, Tache) and entree.etat in ETATS_COMPTES:
                comptees += 1
                if entree.etat == EtatTache.TERMINEE:
                    terminees += 1
        if comptees == 0:
            return 0
        return round(100 * terminees / comptees)
