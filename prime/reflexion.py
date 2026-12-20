"""Réflexion personnelle, accompagnée d'une humeur."""

from datetime import date

from prime.exceptions import HumeurInvalideErreur
from prime.note import Note

HUMEUR_MIN = 1
HUMEUR_MAX = 5


class Reflexion(Note):
    """Note personnelle pour prendre du recul sur sa journée."""

    def __init__(
        self,
        nom: str,
        humeur: int,
        description: str = "",
        date_log: date | None = None,
    ) -> None:
        """Crée une réflexion avec une humeur de 1 (basse) à 5 (haute)."""
        super().__init__(nom, description, date_log)
        self.humeur = humeur

    @property
    def humeur(self) -> int:
        """Renvoie l'humeur."""
        return self._humeur

    @humeur.setter
    def humeur(self, valeur: int) -> None:
        """Modifie l'humeur, qui doit être un entier de 1 à 5."""
        # True est aussi un entier pour Python : on vérifie le type exact.
        if type(valeur) is not int:
            raise HumeurInvalideErreur("L'humeur doit être un entier.")
        if valeur < HUMEUR_MIN or valeur > HUMEUR_MAX:
            raise HumeurInvalideErreur(
                f"L'humeur doit être entre {HUMEUR_MIN} et {HUMEUR_MAX}."
            )
        self._humeur = valeur
