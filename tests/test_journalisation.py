"""Tests de la configuration des logs."""

from pathlib import Path

from prime.journalisation import configurer_journalisation


def test_repartition_des_messages(tmp_path: Path) -> None:
    """Vérifie le contenu des deux fichiers, sans doublon après deux appels."""
    configurer_journalisation(tmp_path)
    logger = configurer_journalisation(tmp_path)

    logger.debug("message de débogage")
    logger.warning("message d'avertissement")
    logger.error("message d'erreur")
    logger.critical("message critique")

    debug = (tmp_path / "debug.log").read_text(encoding="utf-8")
    erreurs = (tmp_path / "erreurs.log").read_text(encoding="utf-8")

    assert len(debug.splitlines()) == 4
    assert len(erreurs.splitlines()) == 2
    assert "message d'erreur" in erreurs
    assert "message critique" in erreurs
