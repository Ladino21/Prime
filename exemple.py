"""Exemple d'utilisation de la bibliothèque : deux jours de journal.

À lancer depuis la racine du projet : python exemple.py
"""

from datetime import date, time

from prime.affichage import afficher_journal, enregistrer_markdown
from prime.bilan import Bilan
from prime.collection import Categorie
from prime.entree import Signifiant
from prime.evenement import Evenement
from prime.exceptions import ErreurJournal
from prime.journal import Journal
from prime.journalisation import configurer_journalisation
from prime.note import Note
from prime.recherche import par_signifiant
from prime.reflexion import Reflexion
from prime.stockage import charger, sauvegarder
from prime.tache import Tache

JOUR = date(2026, 12, 22)
LENDEMAIN = date(2026, 12, 23)
MOIS_PROCHAIN = date(2027, 1, 10)
SAUVEGARDE = "donnees/journal.json"
EXPORT = "exports/decembre.md"


def remplir_journal() -> Journal:
    """Crée un journal avec plusieurs types d'entrées."""
    journal = Journal()
    lecture = Tache("Lire 10 pages", "avant de dormir", JOUR)
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    sport.signifiants.add(Signifiant.PRIORITE)
    anglais = Tache("S'inscrire au cours d'anglais", date_log=JOUR)
    podcast = Tache("Écouter un podcast", date_log=JOUR)
    idee = Note("Apprendre un morceau par mois", date_log=JOUR)
    idee.signifiants.add(Signifiant.IDEE)

    for entree in [lecture, sport, anglais, podcast, idee]:
        journal.ajouter(entree)
    journal.ajouter(Evenement("Cours de piano", JOUR, time(18, 30)))
    journal.ajouter(Reflexion("Bonne journée", 4, date_log=JOUR))

    projet = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    journal.ranger(sport.identifiant, projet.identifiant)

    # En fin de journée, on décide du sort de chaque tâche.
    journal.terminer(lecture.identifiant)
    journal.planifier(anglais.identifiant, MOIS_PROCHAIN)
    journal.abandonner(podcast.identifiant)
    # Il ne reste que la course à faire : elle est migrée au lendemain.
    journal.migrer_jour(JOUR, LENDEMAIN)
    return journal


def montrer_erreurs(journal: Journal) -> None:
    """Provoque deux erreurs, enregistrées dans logs/erreurs.log."""
    lecture = journal.entrees[0]
    try:
        journal.terminer(lecture.identifiant)
    except ErreurJournal as erreur:
        print("Erreur :", erreur)
    try:
        journal.trouver("identifiant-inconnu")
    except ErreurJournal as erreur:
        print("Erreur :", erreur)


def main() -> None:
    """Lance l'exemple."""
    configurer_journalisation()
    journal = remplir_journal()

    afficher_journal(journal.journal_quotidien(JOUR))
    print()
    afficher_journal(journal.journal_futur(JOUR))
    print()
    print(Bilan(journal.journal_mensuel(2026, 12)).formater())
    print()

    print("Priorités :")
    for entree in par_signifiant(journal.entrees, Signifiant.PRIORITE):
        print("-", entree.nom, entree.date_log.strftime("(%d/%m/%Y)"))
    print()

    sauvegarder(journal, SAUVEGARDE)
    journal = charger(SAUVEGARDE)
    enregistrer_markdown(journal.journal_mensuel(2026, 12), EXPORT)
    montrer_erreurs(journal)


if __name__ == "__main__":
    main()
