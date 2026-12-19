"""Événement du journal."""

from datetime import date, time

from prime.entree import Entree, valider_date
from prime.exceptions import DateInvalideErreur


class Evenement(Entree):
    """Événement avec une date et une heure optionnelle."""

    def __init__(
        self,
        nom: str,
        date_evenement: date,
        heure: time | None = None,
        description: str = "",
        date_log: date | None = None,
    ) -> None:
        """Crée un événement, dans le journal de sa date par défaut."""
        valider_date(date_evenement)
        if heure is not None and not isinstance(heure, time):
            raise DateInvalideErreur(f"Heure invalide : {heure}")
        if date_log is None:
            date_log = date_evenement

        super().__init__(nom, description, date_log)
        self._date_evenement = date_evenement
        self._heure = heure

    @property
    def date_evenement(self) -> date:
        """Renvoie la date de l'événement."""
        return self._date_evenement

    @property
    def heure(self) -> time | None:
        """Renvoie l'heure, ou None si elle n'est pas précisée."""
        return self._heure

    @property
    def symbole(self) -> str:
        """Renvoie le symbole d'un événement."""
        return "○"
