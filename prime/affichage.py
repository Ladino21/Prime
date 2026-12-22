"""Affichage des journaux avec les symboles, et export en Markdown."""

import logging
from pathlib import Path

from prime.entree import Entree, Signifiant
from prime.evenement import Evenement
from prime.journaux import JournalMensuel, JournalPeriode
from prime.tache import EtatTache, Tache

logger = logging.getLogger(__name__)

# Ce caractère spécial barre la lettre placée juste avant lui.
BARRE = "\u0336"


def barrer(texte: str) -> str:
    """Barre chaque lettre d'un texte."""
    return "".join(lettre + BARRE for lettre in texte)


def formater_entree(entree: Entree) -> str:
    """Renvoie la ligne d'une entrée, par exemple « * • Lire »."""
    nom = entree.nom
    if isinstance(entree, Tache) and entree.etat == EtatTache.ABANDONNEE:
        nom = barrer(nom)

    # On parcourt l'énumération pour garder toujours le même ordre.
    morceaux = [s.value for s in Signifiant if s in entree.signifiants]
    morceaux.append(entree.symbole)
    if isinstance(entree, Evenement) and entree.heure is not None:
        morceaux.append(entree.heure.strftime("%H:%M"))
    morceaux.append(nom)

    ligne = " ".join(morceaux)
    if entree.description != "":
        ligne += f" ({entree.description})"
    return ligne


def formater_journal(journal: JournalPeriode) -> str:
    """Renvoie le texte d'un journal quotidien ou mensuel."""
    titre = f"Journal {journal.titre}"
    lignes = [titre, "-" * len(titre)]

    if journal.entrees == []:
        lignes.append("Aucune entrée.")
    elif isinstance(journal, JournalMensuel):
        # Dans un mois, les entrées sont regroupées sous leur jour.
        for jour, entrees in journal.calendrier().items():
            lignes.append(jour.strftime("%d/%m"))
            for entree in entrees:
                lignes.append(f"  {formater_entree(entree)}")
    else:
        for entree in journal.entrees:
            lignes.append(formater_entree(entree))
    return "\n".join(lignes)


def afficher_journal(journal: JournalPeriode) -> None:
    """Affiche un journal dans le terminal."""
    print(formater_journal(journal))


def formater_entree_markdown(entree: Entree) -> str:
    """Renvoie l'entrée sous forme d'élément de liste Markdown."""
    ligne = formater_entree(entree)
    # En Markdown, « * » et « > » changent la mise en forme : la barre
    # oblique inverse les affiche tels quels.
    ligne = ligne.replace("*", "\\*").replace(">", "\\>")
    return "- " + ligne


def exporter_markdown(journal: JournalPeriode) -> str:
    """Renvoie le texte Markdown d'un journal."""
    lignes = [f"# Journal {journal.titre}", ""]

    if journal.entrees == []:
        lignes.append("Aucune entrée.")
    elif isinstance(journal, JournalMensuel):
        # Chaque jour du mois devient un sous-titre.
        for jour, entrees in journal.calendrier().items():
            lignes.append("## " + jour.strftime("%d/%m"))
            lignes.append("")
            for entree in entrees:
                lignes.append(formater_entree_markdown(entree))
            lignes.append("")
    else:
        for entree in journal.entrees:
            lignes.append(formater_entree_markdown(entree))

    # Un fichier texte se termine par un seul retour à la ligne.
    return "\n".join(lignes).rstrip("\n") + "\n"


def enregistrer_markdown(journal: JournalPeriode, chemin: Path) -> None:
    """Enregistre un journal dans un fichier Markdown (.md)."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(exporter_markdown(journal), encoding="utf-8")
    logger.info("Journal exporté dans %s", chemin)
