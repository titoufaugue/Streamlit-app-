import pandas as pd

from soai import config, harmonize


def test_uses_ai_2026_typographic_apostrophe_and_na():
    df = pd.DataFrame({"AISelect": [config.NO_AI_2026, "General-purpose AI chat tools", None,
                                    "I don't use AI tools"]})
    out = harmonize.uses_ai(df, 2026)
    assert out.iloc[0] is False or out.iloc[0] == False  # noqa: E712
    assert out.iloc[1] == True  # noqa: E712
    assert pd.isna(out.iloc[2])
    # apostrophe droite : ce n'est PAS la modalité officielle -> compté comme utilisateur
    assert out.iloc[3] == True  # noqa: E712


def test_uses_ai_2025():
    df = pd.DataFrame({"AISelect": ["Yes, I use AI tools daily", "No, but I plan to soon", None]})
    out = harmonize.uses_ai(df, 2025)
    assert list(out[:2]) == [True, False] and pd.isna(out.iloc[2])


def test_complex_excludes_dont_know():
    df = pd.DataFrame({"AIComplex": [harmonize.COMPLEX_EXCLUDE, "Very well at handling complex tasks",
                                     "Bad at handling complex tasks", None]})
    out = harmonize.ai_complex_pos(df)
    assert pd.isna(out.iloc[0]) and out.iloc[1] == True and out.iloc[2] == False and pd.isna(out.iloc[3])  # noqa: E712


def test_sentiment_maps_cover_both_years():
    assert set(harmonize.SENTIMENT_MAP[2025].values()) == set(harmonize.SENTIMENT_ORDER)
    assert set(harmonize.SENTIMENT_MAP[2026].values()) == set(harmonize.SENTIMENT_ORDER)


def test_vendors_2025_dedup_and_exclusions():
    s = pd.Series(["openAI GPT (chatbot models);openAI Reasoning models;Mistral AI models",
                   "Perplexity Sonar models", None])
    out = harmonize.vendors_2025(s)
    assert out.iloc[0] == "OpenAI;Mistral AI"
    assert pd.isna(out.iloc[1]) and pd.isna(out.iloc[2])
