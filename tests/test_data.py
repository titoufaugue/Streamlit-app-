"""Tests rapides du socle : constantes et absence de Streamlit dans la logique."""
from pathlib import Path

from soai import config, schema


def test_no_streamlit_in_logic():
    src = Path(config.ROOT, "src", "soai")
    for f in src.rglob("*.py"):
        text = f.read_text(encoding="utf-8")
        assert "import streamlit" not in text and "from streamlit" not in text, f"Streamlit importé dans {f}"


def test_no_ai_constant_uses_typographic_apostrophe():
    assert "’" in config.NO_AI_2026


def test_urls_are_lfs_media_links():
    for url in list(config.URLS.values()) + list(config.SCHEMA_URLS.values()):
        assert url.startswith("https://media.githubusercontent.com/")


def test_clean_removes_html():
    assert schema._clean("Don&#39;t <strong>use</strong>") == "Don't use"
