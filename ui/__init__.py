"""Couche Streamlit : cache, état des filtres, composants d'affichage.

Si le paquet `soai` n'est pas installé (ex. déploiement sans `uv sync`),
on ajoute `src/` au chemin d'import pour que l'app démarre quand même.
"""
import sys
from pathlib import Path

try:
    import soai  # noqa: F401
except ModuleNotFoundError:  # pragma: no cover
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
