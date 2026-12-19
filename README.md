# prime

`prime` est une bibliothèque Python de Bullet Journal. Elle permet de gérer des tâches, des événements et des notes selon la méthode de Ryder Carroll.

Le projet est en cours de développement.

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
- `logs/` : fichiers de logs, créés à l'exécution

## Équipe

Ladino, Yassine et Matteo.
