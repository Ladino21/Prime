"""Journaux d'une journée et d'un mois."""

from abc import ABC, abstractmethod
from datetime import date

from prime.entree import Entree, valider_date
from prime.evenement import Evenement
from prime.exceptions import DateInvalideErreur
from prime.tache import EtatTache, Tache


class JournalPeriode(ABC):
    """Vue sur les entrées d'une période, classées par date.

    Les entrées appartiennent à la classe Journal. Une vue ne fait que
    les sélectionner, ce qui évite de les ranger à deux endroits.
    """

    def __init__(self, entrees: list[Entree]) -> None:
        """Garde seulement les entrées de la période."""
        selection = [entree for entree in entrees if self.contient(entree)]
        self._entrees = sorted(selection, key=lambda entree: entree.date_log)

    @property
    def entrees(self) -> list[Entree]:
        """Renvoie une copie de la liste des entrées."""
        return self._entrees.copy()

    @property
    def taches(self) -> list[Tache]:
        """Renvoie les tâches, quel que soit leur état."""
        return [e for e in self._entrees if isinstance(e, Tache)]

    @property
    def taches_en_cours(self) -> list[Tache]:
        """Renvoie les tâches encore à faire."""
        return [t for t in self.taches if t.etat == EtatTache.A_FAIRE]

    @property
    def evenements(self) -> list[Evenement]:
        """Renvoie les événements."""
        return [e for e in self._entrees if isinstance(e, Evenement)]

    @property
    @abstractmethod
    def titre(self) -> str:
        """Renvoie le titre de la période."""

    @abstractmethod
    def contient(self, entree: Entree) -> bool:
        """Indique si l'entrée fait partie de la période."""


class JournalQuotidien(JournalPeriode):
    """Journal d'une journée."""

    def __init__(self, jour: date, entrees: list[Entree]) -> None:
        """Crée le journal d'un jour."""
        valider_date(jour)
        # Le jour est défini avant l'appel à super(), qui utilise contient().
        self._jour = jour
        super().__init__(entrees)

    @property
    def jour(self) -> date:
        """Renvoie le jour."""
        return self._jour

    @property
    def titre(self) -> str:
        """Renvoie le jour, par exemple 20/12/2026."""
        return self._jour.strftime("%d/%m/%Y")

    def contient(self, entree: Entree) -> bool:
        """Indique si l'entrée est notée ce jour-là."""
        return entree.date_log == self._jour


class JournalMensuel(JournalPeriode):
    """Journal d'un mois."""

    def __init__(self, annee: int, mois: int, entrees: list[Entree]) -> None:
        """Crée le journal d'un mois, numéroté de 1 à 12."""
        try:
            self._premier_jour = date(annee, mois, 1)
        except (TypeError, ValueError) as erreur:
            raise DateInvalideErreur(
                f"Mois invalide : {mois}/{annee}"
            ) from erreur
        super().__init__(entrees)

    @property
    def premier_jour(self) -> date:
        """Renvoie le premier jour du mois."""
        return self._premier_jour

    @property
    def titre(self) -> str:
        """Renvoie le mois, par exemple 12/2026."""
        return self._premier_jour.strftime("%m/%Y")

    def contient(self, entree: Entree) -> bool:
        """Indique si l'entrée est notée pendant ce mois."""
        return (
            entree.date_log.year == self._premier_jour.year
            and entree.date_log.month == self._premier_jour.month
        )

    def calendrier(self) -> dict[date, list[Entree]]:
        """Regroupe les entrées par jour, sans les jours vides."""
        jours: dict[date, list[Entree]] = {}
        for entree in self._entrees:
            if entree.date_log not in jours:
                jours[entree.date_log] = []
            jours[entree.date_log].append(entree)
        return jours
