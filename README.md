# prime

`prime` est une bibliothèque Python de Bullet Journal. Elle permet de gérer des tâches, des événements et des notes selon la méthode de Ryder Carroll. Elle est tournée vers le développement personnel : réflexions avec une humeur, projets avec un pourcentage d'avancement.

## Fonctionnalités

- Ajouter, terminer, abandonner et supprimer des tâches.
- Noter des événements, des notes et des réflexions.
- Consulter le journal d'un jour, d'un mois ou des mois à venir.
- Migrer ou planifier les tâches non terminées.
- Marquer une entrée comme priorité ou idée.
- Regrouper des entrées dans des collections, classées dans un index.
- Faire le bilan d'une période : taux de réussite, tâches migrées, humeur moyenne.
- Rechercher par type, signifiant, période ou mot-clé.
- Sauvegarder le journal en JSON et l'exporter en Markdown.

## Installation

Avec Anaconda :

```bash
git clone https://github.com/Ladino21/Prime.git
cd Prime
conda env create -f environment.yml
conda activate prime
```

Sans Anaconda, avec Python 3.12 :

```bash
python -m pip install -r requirements.txt
```

## Utilisation

```python
from prime.affichage import afficher_journal
from prime.journal import Journal
from prime.stockage import charger, sauvegarder
from prime.tache import Tache

journal = Journal()
lecture = Tache("Lire 10 pages", "avant de dormir")
journal.ajouter(lecture)
journal.ajouter(Tache("Courir 20 minutes"))
journal.terminer(lecture.identifiant)
afficher_journal(journal.journal_quotidien())

sauvegarder(journal, "journal.json")
journal = charger("journal.json")
```

Exemple d'affichage :

```text
Journal 22/12/2026
------------------
× Lire 10 pages (avant de dormir)
• Courir 20 minutes
```

Un exemple plus complet est fourni. Il se lance depuis la racine du projet :

```bash
python exemple.py
```

Il écrit les logs dans `logs/`, la sauvegarde dans `donnees/` et l'export Markdown dans `exports/`.

Le guide complet est dans `docs/guide.rst`.

## Vérifications

```bash
flake8 prime tests
interrogate --fail-under 100 prime tests
python -m pytest --cov=prime
```

Ces vérifications sont aussi lancées par GitHub Actions à chaque push.

## Documentation

```bash
python -m sphinx docs docs/_build/html
```

Ouvrir ensuite `docs/_build/html/index.html` dans un navigateur.

## Organisation du dépôt

- `prime/` : code de la bibliothèque
- `tests/` : tests unitaires
- `docs/` : documentation Sphinx
- `exemple.py` : exemple d'utilisation
- `logs/` : `debug.log` (tous les messages) et `erreurs.log` (erreurs seulement)

## Équipe

Nidal, Yassine et Matteo.
