Guide d'utilisation
===================

Les exemples de cette page se suivent : ils utilisent le même journal.

Noter sa journée
----------------

.. code-block:: python

   from datetime import date, time

   from prime.affichage import afficher_journal
   from prime.entree import Signifiant
   from prime.evenement import Evenement
   from prime.journal import Journal
   from prime.reflexion import Reflexion
   from prime.tache import Tache

   jour = date(2026, 12, 22)
   journal = Journal()

   lecture = Tache("Lire 10 pages", "avant de dormir", jour)
   sport = Tache("Courir 20 minutes", date_log=jour)
   sport.signifiants.add(Signifiant.PRIORITE)

   journal.ajouter(lecture)
   journal.ajouter(sport)
   journal.ajouter(Evenement("Cours de piano", jour, time(18, 30)))
   journal.ajouter(Reflexion("Bonne journée", 4, date_log=jour))

   journal.terminer(lecture.identifiant)
   afficher_journal(journal.journal_quotidien(jour))

Résultat :

.. code-block:: text

   Journal 22/12/2026
   ------------------
   × Lire 10 pages (avant de dormir)
   * • Courir 20 minutes
   ○ 18:30 Cours de piano
   – Bonne journée

Sans ``date_log``, une tâche ou une note est ajoutée au journal
d'aujourd'hui. Deux entrées peuvent avoir le même nom : c'est leur
identifiant unique qui permet de les distinguer.

Suivre un projet personnel
--------------------------

Une collection regroupe des entrées. Son avancement est le pourcentage de
tâches terminées.

.. code-block:: python

   from prime.collection import Categorie

   projet = journal.creer_collection("Courir un 10 km", Categorie.SANTE)
   journal.ranger(sport.identifiant, projet.identifiant)
   print(projet.avancement())

Résultat :

.. code-block:: text

   0

Reporter une tâche
------------------

Une tâche à faire peut être migrée vers un autre jour, ou planifiée pour plus
tard. L'originale reste visible et une copie à faire est créée.

.. code-block:: python

   copie = journal.migrer(sport.identifiant, date(2026, 12, 23))
   journal.planifier(copie.identifiant, date(2027, 1, 10))
   afficher_journal(journal.journal_mensuel(2026, 12))

Résultat :

.. code-block:: text

   Journal 12/2026
   ---------------
   22/12
     × Lire 10 pages (avant de dormir)
     * > Courir 20 minutes
     ○ 18:30 Cours de piano
     – Bonne journée
   23/12
     * < Courir 20 minutes

``migrer_jour`` et ``migrer_mois`` migrent d'un coup toutes les tâches encore
à faire d'un jour ou d'un mois.

Faire le bilan
--------------

Un bilan résume un journal quotidien, mensuel ou futur. Le taux de réussite
compte seulement les tâches terminées et à faire.

.. code-block:: python

   from prime.bilan import Bilan

   bilan = Bilan(journal.journal_mensuel(2026, 12))
   print(bilan.formater())

Résultat :

.. code-block:: text

   Bilan 12/2026
   -------------
   Taux de réussite : 100 %
   Tâches migrées : 1
   Humeur moyenne : 4.0 / 5

Rechercher des entrées
----------------------

.. code-block:: python

   from prime.recherche import par_mot_cle, par_type

   for entree in par_mot_cle(journal.entrees, "piano"):
       print(entree.nom)
   print(len(par_type(journal.entrees, Tache)))

Résultat :

.. code-block:: text

   Cours de piano
   4

On peut aussi chercher avec ``par_signifiant`` et ``par_periode``.

Sauvegarder et exporter
-----------------------

Le journal est sauvegardé en JSON. Un mois ou un jour peut être exporté en
Markdown.

.. code-block:: python

   from prime.affichage import enregistrer_markdown
   from prime.stockage import charger, sauvegarder

   sauvegarder(journal, "donnees/journal.json")
   journal = charger("donnees/journal.json")
   enregistrer_markdown(
       journal.journal_mensuel(2026, 12), "exports/decembre.md"
   )

Gérer les erreurs
-----------------

Toutes les erreurs de la bibliothèque héritent de ``ErreurJournal``.

.. code-block:: python

   from prime.exceptions import ErreurJournal

   try:
       journal.terminer(lecture.identifiant)
   except ErreurJournal as erreur:
       print(erreur)

Résultat :

.. code-block:: text

   Impossible de modifier une tâche terminée.

Activer les logs
----------------

.. code-block:: python

   from prime.journalisation import configurer_journalisation

   configurer_journalisation()

Les actions sont ensuite enregistrées dans ``logs/debug.log``, et les erreurs
aussi dans ``logs/erreurs.log``.
