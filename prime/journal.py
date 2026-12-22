"""Journal principal, qui contient toutes les entrées."""

import logging
from datetime import date

from prime.collection import Categorie, Collection
from prime.entree import Entree, valider_date
from prime.exceptions import (
    CollectionIntrouvableErreur,
    EntreeIntrouvableErreur,
    TransitionInterditeErreur,
)
from prime.journaux import JournalFutur, JournalMensuel, JournalQuotidien
from prime.tache import EtatTache, Tache

logger = logging.getLogger(__name__)


class Journal:
    """Bullet Journal d'une personne."""

    def __init__(self) -> None:
        """Crée un journal vide."""
        # Le dictionnaire retrouve directement une entrée par identifiant.
        self._entrees: dict[str, Entree] = {}
        self._collections: dict[str, Collection] = {}

    @property
    def entrees(self) -> list[Entree]:
        """Renvoie toutes les entrées, dans l'ordre d'ajout."""
        return list(self._entrees.values())

    def ajouter(self, entree: Entree) -> None:
        """Ajoute une tâche, un événement ou une note."""
        self._entrees[entree.identifiant] = entree
        logger.info("Entrée ajoutée : %s", entree.identifiant)

    def trouver(self, identifiant: str) -> Entree:
        """Renvoie l'entrée qui a cet identifiant."""
        if identifiant not in self._entrees:
            message = f"Aucune entrée avec l'identifiant {identifiant}."
            logger.error(message)
            raise EntreeIntrouvableErreur(message)
        return self._entrees[identifiant]

    def supprimer(self, identifiant: str) -> None:
        """Supprime une entrée."""
        entree = self.trouver(identifiant)
        del self._entrees[entree.identifiant]
        # L'entrée disparaît aussi des collections qui la contenaient.
        for collection in self._collections.values():
            if collection.contient(identifiant):
                collection.retirer(identifiant)
        logger.info("Entrée supprimée : %s", identifiant)

    def terminer(self, identifiant: str) -> None:
        """Termine une tâche."""
        self._trouver_tache(identifiant).terminer()

    def abandonner(self, identifiant: str) -> None:
        """Abandonne une tâche."""
        self._trouver_tache(identifiant).abandonner()

    def migrer(self, identifiant: str, nouvelle_date: date) -> Tache:
        """Migre une tâche et renvoie sa copie, ajoutée au journal."""
        copie = self._trouver_tache(identifiant).migrer(nouvelle_date)
        self.ajouter(copie)
        self._suivre_copie(identifiant, copie)
        return copie

    def planifier(self, identifiant: str, nouvelle_date: date) -> Tache:
        """Planifie une tâche et renvoie sa copie, ajoutée au journal."""
        copie = self._trouver_tache(identifiant).planifier(nouvelle_date)
        self.ajouter(copie)
        self._suivre_copie(identifiant, copie)
        return copie

    def taches_en_cours(self) -> list[Tache]:
        """Renvoie toutes les tâches encore à faire."""
        taches = []
        for entree in self._entrees.values():
            if isinstance(entree, Tache) and entree.etat == EtatTache.A_FAIRE:
                taches.append(entree)
        return taches

    def journal_quotidien(self, jour: date | None = None) -> JournalQuotidien:
        """Renvoie le journal d'un jour, aujourd'hui par défaut."""
        if jour is None:
            jour = date.today()
        return JournalQuotidien(jour, self.entrees)

    def journal_mensuel(self, annee: int, mois: int) -> JournalMensuel:
        """Renvoie le journal d'un mois."""
        return JournalMensuel(annee, mois, self.entrees)

    def journal_futur(self, depuis: date | None = None) -> JournalFutur:
        """Renvoie le journal futur, à partir d'aujourd'hui par défaut."""
        if depuis is None:
            depuis = date.today()
        return JournalFutur(depuis, self.entrees)

    def migrer_jour(self, jour: date, nouvelle_date: date) -> list[Tache]:
        """Migre les tâches à faire d'un jour et renvoie les copies."""
        valider_date(nouvelle_date)
        taches = self.journal_quotidien(jour).taches_en_cours
        return [self.migrer(t.identifiant, nouvelle_date) for t in taches]

    def migrer_mois(self, annee: int, mois: int) -> list[Tache]:
        """Migre les tâches à faire d'un mois au 1er du mois suivant."""
        taches = self.journal_mensuel(annee, mois).taches_en_cours
        if mois == 12:
            mois_suivant = date(annee + 1, 1, 1)
        else:
            mois_suivant = date(annee, mois + 1, 1)
        return [self.migrer(t.identifiant, mois_suivant) for t in taches]

    @property
    def collections(self) -> list[Collection]:
        """Renvoie toutes les collections, dans l'ordre de création."""
        return list(self._collections.values())

    def creer_collection(
        self, nom: str, categorie: Categorie, description: str = ""
    ) -> Collection:
        """Crée une collection vide et la renvoie."""
        collection = Collection(nom, categorie, description)
        self.ajouter_collection(collection)
        return collection

    def ajouter_collection(self, collection: Collection) -> None:
        """Ajoute une collection qui existe déjà."""
        self._collections[collection.identifiant] = collection
        logger.info("Collection ajoutée : %s", collection.identifiant)

    def trouver_collection(self, identifiant: str) -> Collection:
        """Renvoie la collection qui a cet identifiant."""
        if identifiant not in self._collections:
            message = f"Aucune collection avec l'identifiant {identifiant}."
            logger.error(message)
            raise CollectionIntrouvableErreur(message)
        return self._collections[identifiant]

    def supprimer_collection(self, identifiant: str) -> None:
        """Supprime une collection, sans supprimer ses entrées."""
        self.trouver_collection(identifiant)
        del self._collections[identifiant]
        logger.info("Collection supprimée : %s", identifiant)

    def ranger(self, id_entree: str, id_collection: str) -> None:
        """Range une entrée du journal dans une collection."""
        entree = self.trouver(id_entree)
        self.trouver_collection(id_collection).ajouter(entree)

    def index(self) -> dict[str, list[Collection]]:
        """Renvoie l'index : les collections classées par catégorie.

        Chaque catégorie apparaît, même sans collection, et les
        collections sont triées par nom.
        """
        index: dict[str, list[Collection]] = {}
        for categorie in Categorie:
            index[categorie.value] = []
        for collection in self._collections.values():
            index[collection.categorie.value].append(collection)
        for collections in index.values():
            collections.sort(key=lambda collection: collection.nom.lower())
        return index

    def _suivre_copie(self, identifiant: str, copie: Tache) -> None:
        """Range la copie d'une tâche dans les collections de l'originale."""
        for collection in self._collections.values():
            if collection.contient(identifiant):
                collection.ajouter(copie)

    def _trouver_tache(self, identifiant: str) -> Tache:
        """Renvoie une tâche, ou lève une exception pour un autre type."""
        entree = self.trouver(identifiant)
        if not isinstance(entree, Tache):
            message = f"« {entree.nom} » n'est pas une tâche."
            logger.error(message)
            raise TransitionInterditeErreur(message)
        return entree
