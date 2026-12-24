"""Test du parcours complet d'une personne qui utilise son journal."""

from datetime import date, time
from pathlib import Path

from prime.affichage import enregistrer_markdown, formater_journal
from prime.bilan import Bilan
from prime.collection import Categorie
from prime.entree import Signifiant
from prime.evenement import Evenement
from prime.journal import Journal
from prime.recherche import par_mot_cle, par_signifiant
from prime.reflexion import Reflexion
from prime.stockage import charger, sauvegarder
from prime.tache import Tache

JOUR = date(2026, 12, 22)
LENDEMAIN = date(2026, 12, 23)


def test_parcours_complet(tmp_path: Path) -> None:
    """Noter, migrer, sauvegarder, recharger, chercher et exporter."""
    # 1. La personne remplit sa journée.
    journal = Journal()
    lecture = Tache("Lire 10 pages", date_log=JOUR)
    sport = Tache("Courir 20 minutes", date_log=JOUR)
    sport.signifiants.add(Signifiant.PRIORITE)
    journal.ajouter(lecture)
    journal.ajouter(sport)
    journal.ajouter(Evenement("Cours de piano", JOUR, time(18, 30)))
    journal.ajouter(Reflexion("Bonne journée", 4, date_log=JOUR))
    projet = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
    journal.ranger(sport.identifiant, projet.identifiant)

    # 2. Le soir, elle termine une tâche et migre l'autre.
    journal.terminer(lecture.identifiant)
    journal.migrer_jour(JOUR, LENDEMAIN)
    assert formater_journal(journal.journal_quotidien(JOUR)) == (
        "Journal 22/12/2026\n"
        "------------------\n"
        "× Lire 10 pages\n"
        "* > Courir 20 minutes\n"
        "○ 18:30 Cours de piano\n"
        "– Bonne journée"
    )

    # 3. Le lendemain, elle recharge son journal et court.
    sauvegarder(journal, tmp_path / "journal.json")
    journal = charger(tmp_path / "journal.json")
    course = journal.journal_quotidien(LENDEMAIN).taches_en_cours[0]
    journal.terminer(course.identifiant)
    assert journal.taches_en_cours() == []
    assert journal.index()["santé"][0].avancement() == 100

    # 4. Elle retrouve ses entrées.
    assert len(par_mot_cle(journal.entrees, "courir")) == 2
    assert course in par_signifiant(journal.entrees, Signifiant.PRIORITE)

    # 5. Elle regarde son bilan et exporte son mois.
    mois = journal.journal_mensuel(2026, 12)
    bilan = Bilan(mois)
    assert bilan.taux_reussite == 100
    assert bilan.taches_migrees == 1
    assert bilan.humeur_moyenne == 4
    enregistrer_markdown(mois, tmp_path / "decembre.md")
    texte = (tmp_path / "decembre.md").read_text(encoding="utf-8")
    assert "## 23/12\n\n- \\* × Courir 20 minutes" in texte
