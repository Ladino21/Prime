"""Configuration des fichiers de logs de la bibliothèque."""

import logging
from pathlib import Path

NOM_LOGGER = "prime"
DOSSIER_LOGS = Path("logs")
FORMAT_LOGS = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def _creer_gestionnaire(chemin: Path, niveau: int) -> logging.FileHandler:
    """Crée un gestionnaire écrivant dans un fichier à partir d'un niveau."""
    gestionnaire = logging.FileHandler(chemin, encoding="utf-8")
    gestionnaire.setLevel(niveau)
    gestionnaire.setFormatter(logging.Formatter(FORMAT_LOGS))
    return gestionnaire


def configurer_journalisation(dossier: Path = DOSSIER_LOGS) -> logging.Logger:
    """Configure et renvoie le logger de la bibliothèque.

    Tous les messages vont dans debug.log ; les messages ERROR et CRITICAL
    vont aussi dans erreurs.log. Un nouvel appel remplace la configuration
    précédente, ce qui évite les messages en double.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(NOM_LOGGER)
    logger.setLevel(logging.DEBUG)

    for ancien in logger.handlers[:]:
        logger.removeHandler(ancien)
        ancien.close()

    logger.addHandler(
        _creer_gestionnaire(dossier / "debug.log", logging.DEBUG)
    )
    logger.addHandler(
        _creer_gestionnaire(dossier / "erreurs.log", logging.ERROR)
    )
    return logger
