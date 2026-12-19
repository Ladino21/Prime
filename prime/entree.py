"""Classe de base de toutes les entrées du journal."""

from abc import ABC, abstractmethod
from datetime import date, datetime
from enum import Enum
from uuid import uuid4

from prime.exceptions import DateInvalideErreur, NomInvalideErreur


class Signifiant(Enum):
    """Marque qui met une entrée en valeur."""

    PRIORITE = "*"
    IDEE = "!"


def valider_date(valeur: date) -> None:
    """Lève une exception si la valeur n'est pas une date."""
    # Un datetime est aussi une date pour Python, mais on ne peut pas
    # comparer les deux : on accepte donc seulement une date simple.
    if type(valeur) is not date:
        raise DateInvalideErreur(f"Date invalide : {valeur}")


class Entree(ABC):
    """Entrée du journal. Cette classe n'est pas utilisée directement."""

    def __init__(
        self, nom: str, description: str = "", date_log: date | None = None
    ) -> None:
        """Crée une entrée, dans le journal du jour par défaut."""
        if date_log is None:
            date_log = date.today()
        valider_date(date_log)

        self.nom = nom
        self.description = description
        self.signifiants: set[Signifiant] = set()
        self._date_log = date_log
        self._identifiant = str(uuid4())
        self._date_creation = datetime.now()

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
    def date_log(self) -> date:
        """Renvoie la date du journal qui contient l'entrée."""
        return self._date_log

    @property
    def identifiant(self) -> str:
        """Renvoie l'identifiant unique."""
        return self._identifiant

    @property
    def date_creation(self) -> datetime:
        """Renvoie la date de création."""
        return self._date_creation

    def restaurer(self, identifiant: str, date_creation: datetime) -> None:
        """Remet les valeurs d'origine d'une entrée sauvegardée."""
        self._identifiant = identifiant
        self._date_creation = date_creation

    @property
    @abstractmethod
    def symbole(self) -> str:
        """Renvoie le symbole de l'entrée."""
