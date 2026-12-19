"""Note du journal."""

from prime.entree import Entree


class Note(Entree):
    """Texte simple à retenir."""

    @property
    def symbole(self) -> str:
        """Renvoie le symbole d'une note."""
        return "–"
