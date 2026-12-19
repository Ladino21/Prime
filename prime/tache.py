"""Tâche du journal et ses différents états."""

import logging
from datetime import date
from enum import Enum

from prime.entree import Entree, valider_date
from prime.exceptions import DateInvalideErreur, TransitionInterditeErreur

logger = logging.getLogger(__name__)


class EtatTache(Enum):
    """États possibles d'une tâche."""

    A_FAIRE = "à faire"
    TERMINEE = "terminée"
    MIGREE = "migrée"
    PLANIFIEE = "planifiée"
    ABANDONNEE = "abandonnée"


# Une tâche abandonnée garde le point : c'est son texte qui sera barré.
SYMBOLES = {
    EtatTache.A_FAIRE: "•",
    EtatTache.TERMINEE: "×",
    EtatTache.MIGREE: ">",
    EtatTache.PLANIFIEE: "<",
    EtatTache.ABANDONNEE: "•",
}


class Tache(Entree):
    """Tâche du journal."""

    def __init__(
        self,
        nom: str,
        description: str = "",
        date_log: date | None = None,
        etat: EtatTache = EtatTache.A_FAIRE,
    ) -> None:
        """Crée une tâche, à faire par défaut."""
        super().__init__(nom, description, date_log)
        self._etat = etat

    @property
    def etat(self) -> EtatTache:
        """Renvoie l'état de la tâche."""
        return self._etat

    @property
    def symbole(self) -> str:
        """Renvoie le symbole qui correspond à l'état."""
        return SYMBOLES[self._etat]

    def terminer(self) -> None:
        """Termine la tâche."""
        self._changer_etat(EtatTache.TERMINEE)

    def abandonner(self) -> None:
        """Abandonne la tâche."""
        self._changer_etat(EtatTache.ABANDONNEE)

    def migrer(self, nouvelle_date: date) -> "Tache":
        """Migre la tâche et renvoie sa copie à la nouvelle date."""
        copie = self._copier(nouvelle_date)
        self._changer_etat(EtatTache.MIGREE)
        return copie

    def planifier(self, nouvelle_date: date) -> "Tache":
        """Planifie la tâche et renvoie sa copie à la nouvelle date."""
        copie = self._copier(nouvelle_date)
        self._changer_etat(EtatTache.PLANIFIEE)
        return copie

    def _copier(self, nouvelle_date: date) -> "Tache":
        """Crée une copie à faire, à une date plus tardive."""
        valider_date(nouvelle_date)
        if nouvelle_date <= self.date_log:
            raise DateInvalideErreur("La nouvelle date doit être plus tard.")
        copie = Tache(self.nom, self.description, nouvelle_date)
        copie.signifiants = self.signifiants.copy()
        return copie

    def _changer_etat(self, nouvel_etat: EtatTache) -> None:
        """Change l'état, seulement si la tâche est encore à faire."""
        if self._etat != EtatTache.A_FAIRE:
            message = f"Impossible de modifier une tâche {self._etat.value}."
            logger.error(message)
            raise TransitionInterditeErreur(message)
        self._etat = nouvel_etat
        logger.info("Tâche %s : %s", self.identifiant, nouvel_etat.value)
