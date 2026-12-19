"""Configuration de la documentation Sphinx."""

import sys
from pathlib import Path

# Rend le paquet prime importable pendant la génération.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

project = "prime"
author = "Ladino, Yassine et Matteo"
copyright = f"2026, {author}"
language = "fr"

extensions = ["sphinx.ext.autodoc"]
exclude_patterns = ["_build"]
autodoc_typehints = "description"
html_theme = "alabaster"
