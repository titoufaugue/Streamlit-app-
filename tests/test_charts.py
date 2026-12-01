import matplotlib.pyplot as plt
import pandas as pd

from soai import charts, config

T = pd.DataFrame({"answer": ["a", "b", "c"], "share": [0.2, 0.5, 0.3],
                  "ci_low": [0.1, 0.4, 0.2], "ci_high": [0.3, 0.6, 0.4], "base": [100] * 3, "n": [20, 50, 30]})


def _texts(fig):
    return " ".join(t.get_text() for t in fig.texts)


def test_source_note_contains_n_and_volunteers():
    note = charts.source_note(2026, "pop", 612)
    assert "n = 612" in note and "volontaires" in note and "2026" in note


def test_barh_axis_starts_at_zero_and_note():
    fig = charts.barh_claim(T, "answer", "share", "Titre", charts.source_note(2026, "p", 100), highlight="b")
    ax = fig.axes[0]
    assert ax.get_xlim()[0] == 0
    assert "n = 100" in _texts(fig)
    colors = [p.get_facecolor() for p in ax.patches]
    assert sum(1 for c in colors if c[:3] == plt.matplotlib.colors.to_rgb(config.ACCENT)) == 1
    plt.close(fig)


def test_all_chart_types_render():
    note = charts.source_note(2026, "p", 100)
    figs = [
        charts.compare_bars(pd.DataFrame({"year": [2025, 2026], "share": [0.3, 0.6], "base": [10, 20],
                                          "ci_low": [0.2, 0.5], "ci_high": [0.4, 0.7]}), "t", note),
        charts.stacked_100(pd.DataFrame({"g": ["x", "x", "y", "y"], "a": ["o", "p", "o", "p"],
                                         "v": [1, 3, 2, 2]}), "g", "a", "v", "t", note, highlight="o"),
        charts.dumbbell(pd.DataFrame({"l": ["k"], "a": [0.3], "b": [0.6]}), "l", "a", "b", "t", note, "2025", "2026"),
        charts.scatter_claim(T, "share", "ci_low", "answer", "t", note, highlight="a"),
        charts.heatmap_share(pd.DataFrame({"r": ["x", "y"], "c": ["o", "o"], "v": [0.1, 0.5]}), "r", "c", "v", "t", note),
    ]
    for f in figs:
        assert "volontaires" in _texts(f)
        plt.close(f)
