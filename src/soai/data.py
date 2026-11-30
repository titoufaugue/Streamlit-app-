"""Téléchargement et chargement des réponses (CSV GitHub -> Parquet local)."""
from pathlib import Path
import shutil
import urllib.request

import pandas as pd

from soai import config


def _download_url(url: str, dest: Path, force: bool = False) -> Path:
    """Télécharge `url` vers `dest` si le fichier est absent (ou si force=True)."""
    if dest.exists() and not force:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out)
    tmp.replace(dest)  # écriture atomique : pas de CSV à moitié téléchargé
    return dest


def raw_path(year: int) -> Path:
    return config.DATA_RAW / f"survey_{year}.csv"


def schema_path(year: int) -> Path:
    return config.DATA_RAW / f"schema_{year}.csv"


def parquet_path(year: int) -> Path:
    return config.DATA_PROCESSED / f"so_{year}.parquet"


def download(year: int, force: bool = False) -> Path:
    """Télécharge le CSV des réponses (et le schéma) de `year`, renvoie le chemin du CSV."""
    if year not in config.URLS:
        raise ValueError(f"Année inconnue : {year}. Années disponibles : {config.YEARS}")
    _download_url(config.SCHEMA_URLS[year], schema_path(year), force)
    return _download_url(config.URLS[year], raw_path(year), force)


def load_survey(year: int) -> pd.DataFrame:
    """Renvoie les réponses brutes de `year`.

    Lit le Parquet s'il existe ; sinon télécharge le CSV, le lit une fois
    (low_memory=False pour des types cohérents) et l'écrit en Parquet.
    """
    pq = parquet_path(year)
    if pq.exists():
        return pd.read_parquet(pq)
    df = pd.read_csv(download(year), low_memory=False)
    pq.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(pq, index=False)
    return df
