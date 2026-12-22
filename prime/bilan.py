"""Bilan d'une période, pour prendre du recul sur ses progrès."""

from prime.journaux import JournalPeriode
from prime.reflexion import Reflexion
from prime.tache import EtatTache


class Bilan:
    """Chiffres clés d'un journal quotidien, mensuel ou futur."""

    def __init__(self, journal: JournalPeriode) -> None:
        """Crée le bilan des entrées d'un journal."""
        self._journal = journal

    def compter(self, etat: EtatTache) -> int:
        """Renvoie le nombre de tâches qui sont dans cet état."""
        nombre = 0
        for tache in self._journal.taches:
            if tache.etat == etat:
                nombre += 1
        return nombre

    @property
    def taches_migrees(self) -> int:
        """Renvoie le nombre de tâches migrées."""
        return self.compter(EtatTache.MIGREE)

    @property
    def taux_reussite(self) -> int | None:
        """Renvoie le pourcentage de tâches terminées, ou None sans tâche.

        Comme pour les collections, seules les tâches à faire et terminées
        comptent : une tâche migrée ou planifiée est remplacée par sa copie,
        et une tâche abandonnée n'a plus d'objet.
        """
        terminees = self.compter(EtatTache.TERMINEE)
        total = terminees + self.compter(EtatTache.A_FAIRE)
        if total == 0:
            return None
        return round(100 * terminees / total)

    @property
    def humeur_moyenne(self) -> float | None:
        """Renvoie l'humeur moyenne, ou None sans réflexion."""
        humeurs = []
        for entree in self._journal.entrees:
            if isinstance(entree, Reflexion):
                humeurs.append(entree.humeur)
        if humeurs == []:
            return None
        return round(sum(humeurs) / len(humeurs), 1)

    def formater(self) -> str:
        """Renvoie le texte du bilan."""
        reussite = "aucune tâche"
        if self.taux_reussite is not None:
            reussite = f"{self.taux_reussite} %"
        humeur = "aucune réflexion"
        if self.humeur_moyenne is not None:
            humeur = f"{self.humeur_moyenne} / 5"

        titre = f"Bilan {self._journal.titre}"
        lignes = [
            titre,
            "-" * len(titre),
            f"Taux de réussite : {reussite}",
            f"Tâches migrées : {self.taches_migrees}",
            f"Humeur moyenne : {humeur}",
        ]
        return "\n".join(lignes)
