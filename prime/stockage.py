"""Sauvegarde et rechargement du journal dans un fichier JSON."""

import json
import logging
from datetime import date, datetime, time
from pathlib import Path

from prime.collection import Categorie, Collection
from prime.entree import Entree, Signifiant
from prime.evenement import Evenement
from prime.exceptions import ErreurJournal, SauvegardeErreur
from prime.journal import Journal
from prime.note import Note
from prime.reflexion import Reflexion
from prime.tache import EtatTache, Tache

logger = logging.getLogger(__name__)

# Seuls ces types sont acceptés : un fichier modifié ne peut pas créer
# un autre objet, contrairement à pickle.
TYPES = {
    "tâche": Tache,
    "événement": Evenement,
    "note": Note,
    "réflexion": Reflexion,
}


def nom_du_type(entree: Entree) -> str:
    """Renvoie le nom du type enregistré dans le fichier."""
    for nom, classe in TYPES.items():
        # Une réflexion est aussi une note : on compare le type exact.
        if type(entree) is classe:
            return nom
    raise SauvegardeErreur(f"Type impossible à sauvegarder : {type(entree)}")


def entree_vers_dict(entree: Entree) -> dict:
    """Transforme une entrée en dictionnaire."""
    signifiants = [s.value for s in Signifiant if s in entree.signifiants]
    donnees = {
        "type": nom_du_type(entree),
        "identifiant": entree.identifiant,
        "nom": entree.nom,
        "description": entree.description,
        "date_creation": entree.date_creation.isoformat(),
        "date_log": entree.date_log.isoformat(),
        "signifiants": signifiants,
    }
    if isinstance(entree, Tache):
        donnees["etat"] = entree.etat.value
    elif isinstance(entree, Evenement):
        donnees["date_evenement"] = entree.date_evenement.isoformat()
        donnees["heure"] = None
        if entree.heure is not None:
            donnees["heure"] = entree.heure.isoformat()
    elif isinstance(entree, Reflexion):
        donnees["humeur"] = entree.humeur
    return donnees


def dict_vers_entree(donnees: dict) -> Entree:
    """Recrée une entrée à partir de son dictionnaire."""
    nom = donnees["nom"]
    description = donnees["description"]
    date_log = date.fromisoformat(donnees["date_log"])
    classe = TYPES[donnees["type"]]

    if classe is Tache:
        etat = EtatTache(donnees["etat"])
        entree = Tache(nom, description, date_log, etat)
    elif classe is Evenement:
        jour = date.fromisoformat(donnees["date_evenement"])
        heure = None
        if donnees["heure"] is not None:
            heure = time.fromisoformat(donnees["heure"])
        entree = Evenement(nom, jour, heure, description, date_log)
    elif classe is Reflexion:
        entree = Reflexion(nom, donnees["humeur"], description, date_log)
    else:
        entree = Note(nom, description, date_log)

    for signifiant in donnees["signifiants"]:
        entree.signifiants.add(Signifiant(signifiant))
    # Sans cette étape, l'entrée aurait un nouvel identifiant.
    entree.restaurer(
        donnees["identifiant"],
        datetime.fromisoformat(donnees["date_creation"]),
    )
    return entree


def journal_vers_dict(journal: Journal) -> dict:
    """Transforme un journal en dictionnaire.

    Une collection garde seulement les identifiants de ses entrées, pour
    ne pas enregistrer deux fois la même entrée.
    """
    collections = []
    for collection in journal.collections:
        identifiants = []
        for entree in collection.entrees:
            # trouver() refuse une entrée qui n'est pas dans le journal.
            journal.trouver(entree.identifiant)
            identifiants.append(entree.identifiant)
        collections.append(
            {
                "identifiant": collection.identifiant,
                "nom": collection.nom,
                "categorie": collection.categorie.value,
                "description": collection.description,
                "entrees": identifiants,
            }
        )
    return {
        "entrees": [entree_vers_dict(entree) for entree in journal.entrees],
        "collections": collections,
    }


def dict_vers_journal(donnees: dict) -> Journal:
    """Recrée un journal à partir de son dictionnaire."""
    journal = Journal()
    for element in donnees["entrees"]:
        journal.ajouter(dict_vers_entree(element))

    for element in donnees["collections"]:
        collection = Collection(
            element["nom"],
            Categorie(element["categorie"]),
            element["description"],
        )
        collection.restaurer(element["identifiant"])
        journal.ajouter_collection(collection)
        for identifiant in element["entrees"]:
            journal.ranger(identifiant, collection.identifiant)
    return journal


def sauvegarder(journal: Journal, chemin: Path) -> None:
    """Enregistre le journal dans un fichier JSON."""
    chemin = Path(chemin)
    texte = json.dumps(
        journal_vers_dict(journal), ensure_ascii=False, indent=2
    )
    # On écrit d'abord dans un fichier temporaire : en cas de problème,
    # l'ancienne sauvegarde n'est pas abîmée.
    temporaire = chemin.with_name(chemin.name + ".tmp")
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        # 0o600 : seul le propriétaire peut lire le fichier (Linux et macOS).
        temporaire.touch(mode=0o600)
        temporaire.write_text(texte, encoding="utf-8")
        temporaire.replace(chemin)
    except OSError as erreur:
        # Dossier protégé, disque plein ou chemin incorrect.
        message = f"Sauvegarde impossible : {chemin}"
        logger.error(message)
        raise SauvegardeErreur(message) from erreur
    logger.info("Journal sauvegardé dans %s", chemin)


def charger(chemin: Path) -> Journal:
    """Recharge un journal à partir d'un fichier JSON."""
    chemin = Path(chemin)
    if not chemin.is_file():
        message = f"Sauvegarde introuvable : {chemin}"
        logger.error(message)
        raise SauvegardeErreur(message)

    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
        journal = dict_vers_journal(donnees)
    except (KeyError, TypeError, ValueError, ErreurJournal) as erreur:
        # Texte qui n'est pas du JSON, champ absent ou valeur incorrecte.
        message = f"Sauvegarde illisible : {chemin}"
        logger.error(message)
        raise SauvegardeErreur(message) from erreur
    logger.info("Journal chargé depuis %s", chemin)
    return journal
