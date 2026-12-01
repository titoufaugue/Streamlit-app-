"""Figures Matplotlib qui appliquent les « 5 gestes » :

1. titre = conclusion ; 2. gris + une couleur (ACCENT) ; 3. annotation directe ;
4. étiquettes de valeur, axe allégé ; 5. note de source (source, population, année, n, volontaires).

Chaque fonction reçoit un tableau déjà calculé (metrics / axes) et renvoie une Figure.
Aucun import de Streamlit ici.
"""
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from soai import config  # noqa: E402

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
})


def source_note(year, population: str, n, extra: str = "") -> str:
    """« Source : Stack Overflow Developer Survey 2026 · Population : … · n = 382 · volontaires »."""
    n_txt = f"{n:,}".replace(",", " ") if isinstance(n, (int, np.integer)) else str(n)
    parts = [f"Source : {config.SOURCE} {year}", f"Population : {population}", f"n = {n_txt}"]
    if extra:
        parts.append(extra)
    parts.append(config.VOLUNTEER_NOTE)
    return " · ".join(parts)


def _wrap(text: str, width: int = 34) -> str:
    return "\n".join(textwrap.wrap(str(text), width)) or str(text)


def _finish(fig: Figure, ax, title: str, note: str, bottom_extra: float = 0.0) -> Figure:
    """Titre-conclusion en haut à gauche de la figure + note de source en bas."""
    w, h = fig.get_size_inches()
    title_lines = textwrap.wrap(title, int(w * 7.5)) or [title]
    note_lines = textwrap.wrap(note, int(w * 17)) or [note]
    fig.suptitle("\n".join(title_lines), x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.01, "\n".join(note_lines), fontsize=7.5, color=config.DARK, ha="left", va="bottom")
    top = 1.0  # tight_layout tient compte du suptitle
    bottom = (0.12 + 0.14 * len(note_lines)) / h + bottom_extra
    fig.tight_layout(rect=(0, bottom, 1, top))
    return fig


def _colors(labels, highlight) -> list[str]:
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    return [config.ACCENT if lab in hl else config.GREY for lab in labels]


def barh_claim(table: pd.DataFrame, label_col: str, value_col: str, title: str, note: str,
               highlight=None, fmt: str = "{:.0%}", ci: bool = True, xlabel: str | None = None,
               sort: bool = True) -> Figure:
    """Barres horizontales triées (plus grande en haut), gris + accent sur `highlight`.

    sort=False garde l'ordre du tableau (catégories ordonnées : heures, tranches…), 1re ligne en haut.
    """
    t = (table.sort_values(value_col, ascending=True) if sort else table.iloc[::-1]).reset_index(drop=True)
    labels = [_wrap(x) for x in t[label_col]]
    fig, ax = plt.subplots(figsize=(9, max(2.8, 0.45 * len(t) + 1.6)))
    colors = _colors(t[label_col], highlight)
    ax.barh(labels, t[value_col], color=colors, height=0.65)
    has_ci = ci and {"ci_low", "ci_high"} <= set(t.columns)
    if has_ci:
        err = np.vstack([t[value_col] - t["ci_low"], t["ci_high"] - t[value_col]])
        ax.errorbar(t[value_col], range(len(t)), xerr=np.clip(err, 0, None), fmt="none",
                    ecolor=config.DARK, elinewidth=0.8, capsize=2)
    top = (t["ci_high"].max() if has_ci else t[value_col].max()) or 1
    for i, v in enumerate(t[value_col]):
        x = t["ci_high"].iloc[i] if has_ci else v
        ax.text(x + top * 0.015, i, fmt.format(v), va="center", fontsize=9,
                color=config.ACCENT if colors[i] == config.ACCENT else config.DARK,
                fontweight="bold" if colors[i] == config.ACCENT else "normal")
    ax.set_xlim(0, top * 1.15)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    if xlabel:
        ax.set_xlabel(xlabel, color=config.DARK)
    return _finish(fig, ax, title, note)


def compare_bars(table: pd.DataFrame, title: str, note: str,
                 label_col: str = "year", value_col: str = "share") -> Figure:
    """Comparaison 2025 (gris foncé) / 2026 (accent), avec IC de Wilson et n sous chaque barre."""
    t = table.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6, 4))
    labels = [f"{x}\n(n = {int(b)})" for x, b in zip(t[label_col], t["base"])] if "base" in t.columns \
        else [str(x) for x in t[label_col]]
    colors = [config.ACCENT if str(x) == str(config.CURRENT_YEAR) else config.ACCENT_2025 for x in t[label_col]]
    ax.bar(labels, t[value_col], color=colors, width=0.55)
    if {"ci_low", "ci_high"} <= set(t.columns):
        err = np.vstack([t[value_col] - t["ci_low"], t["ci_high"] - t[value_col]])
        ax.errorbar(range(len(t)), t[value_col], yerr=np.clip(err, 0, None), fmt="none",
                    ecolor=config.DARK, elinewidth=0.8, capsize=3)
    for i, row in t.iterrows():
        ax.text(i, row[value_col] / 2, f"{row[value_col]:.0%}", ha="center", va="center",
                color="white", fontsize=14, fontweight="bold")
    if len(t) == 2:
        d = t[value_col].iloc[1] - t[value_col].iloc[0]
        ax.annotate(f"{d * 100:+.0f} pts", xy=(1, t[value_col].iloc[1]),
                    xytext=(0.5, max(t[value_col]) * 1.12), ha="center",
                    fontsize=11, fontweight="bold", color=config.ACCENT,
                    arrowprops=dict(arrowstyle="->", color=config.ACCENT))
    ax.set_ylim(0, max(1.0, float(t.get("ci_high", t[value_col]).max()) * 1.2))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    return _finish(fig, ax, title, note)


def stacked_100(table: pd.DataFrame, group_col: str, answer_col: str, value_col: str,
                title: str, note: str, order=None, highlight=None) -> Figure:
    """Barres empilées à 100 % par groupe ; la modalité `highlight` en accent, à gauche."""
    pv = table.pivot_table(index=group_col, columns=answer_col, values=value_col,
                           aggfunc="sum", observed=True).fillna(0)
    cols = list(order) if order is not None else list(pv.columns)
    cols = [c for c in cols if c in pv.columns]
    if highlight in cols:
        cols = [highlight] + [c for c in cols if c != highlight]
    pv = pv[cols]
    pv = pv.div(pv.sum(axis=1), axis=0)
    if highlight in cols:
        pv = pv.sort_values(highlight)
    greys = plt.cm.Greys(np.linspace(0.25, 0.6, max(1, len(cols))))
    fig, ax = plt.subplots(figsize=(10, max(3, 0.5 * len(pv) + 2)))
    left = np.zeros(len(pv))
    for j, c in enumerate(cols):
        color = config.ACCENT if c == highlight else greys[j % len(greys)]
        ax.barh([_wrap(i, 28) for i in pv.index.astype(str)], pv[c], left=left,
                color=color, label=_wrap(c, 30), edgecolor="white", height=0.7)
        for i, v in enumerate(pv[c]):
            if v >= 0.07:
                ax.text(left[i] + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if c == highlight else "black")
        left += pv[c].values
    ax.set_xlim(0, 1)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=min(3, len(cols)),
              frameon=False, fontsize=8)
    return _finish(fig, ax, title, note, bottom_extra=0.08)


def dumbbell(table: pd.DataFrame, label_col: str, a_col: str, b_col: str,
             title: str, note: str, a_label: str, b_label: str) -> Figure:
    """Haltères : point gris (a, ex. 2025) -> point accent (b, ex. 2026) ; 1re ligne du tableau en haut."""
    t = table.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, max(3.2, 0.9 * len(t) + 1.8)))
    y = np.arange(len(t))[::-1]
    for yi, (_, row) in zip(y, t.iterrows()):
        ax.plot([row[a_col], row[b_col]], [yi, yi], color=config.GREY, lw=3, zorder=1)
    ax.scatter(t[a_col], y, color=config.ACCENT_2025, s=90, zorder=2, label=a_label)
    ax.scatter(t[b_col], y, color=config.ACCENT, s=90, zorder=3, label=b_label)
    for yi, (_, row) in zip(y, t.iterrows()):
        a, b = row[a_col], row[b_col]
        # étiquette à gauche du plus petit point, à droite du plus grand : jamais de chevauchement
        a_left = a <= b
        ax.text(a + (-0.015 if a_left else 0.015), yi, f"{a:.0%}", ha="right" if a_left else "left",
                va="center", fontsize=9, color=config.ACCENT_2025)
        ax.text(b + (0.015 if a_left else -0.015), yi, f"{b:.0%}", ha="left" if a_left else "right",
                va="center", fontsize=10, color=config.ACCENT, fontweight="bold")
    ax.set_yticks(y, [_wrap(x, 30) for x in t[label_col]])
    ax.set_ylim(-0.6, len(t) - 0.4)
    ax.set_xlim(-0.08, 1.02)  # marge à gauche pour les étiquettes des valeurs proches de 0
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False)
    return _finish(fig, ax, title, note)


def scatter_claim(table: pd.DataFrame, x_col: str, y_col: str, label_col: str, title: str, note: str,
                  highlight=None, xlabel: str | None = None, ylabel: str | None = None) -> Figure:
    """Nuage de points étiquetés ; points `highlight` en accent ; médianes en pointillés."""
    t = table.reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = _colors(t[label_col], highlight)
    sizes = 60 + 240 * (t["base"] / t["base"].max()) if "base" in t.columns else 80
    ax.scatter(t[x_col], t[y_col], s=sizes, c=colors, alpha=0.85, edgecolor="white", zorder=2)
    # Étiquettes sans chevauchement : on essaie plusieurs positions autour de chaque point
    # (points mis en avant d'abord) ; un point gris sans place reste sans étiquette.
    ax.set_xlim(0, max(t[x_col].max() * 1.2, 0.1))
    ax.set_ylim(0, max(t[y_col].max() * 1.2, 0.1))
    renderer = fig.canvas.get_renderer()
    offsets = [(6, 4, "left"), (6, -12, "left"), (-6, 4, "right"), (-6, -12, "right"), (0, 12, "center"),
               (0, -18, "center")]
    placed = []
    order = sorted(range(len(t)), key=lambda i: colors[i] != config.ACCENT)
    for i in order:
        row = t.iloc[i]
        hl = colors[i] == config.ACCENT
        for k, (dx, dy, ha) in enumerate(offsets):
            ann = ax.annotate(_wrap(row[label_col], 24), (row[x_col], row[y_col]), xytext=(dx, dy),
                              textcoords="offset points", ha=ha, fontsize=8.5 if hl else 7.5,
                              color=config.ACCENT if hl else config.DARK,
                              fontweight="bold" if hl else "normal")
            box = ann.get_window_extent(renderer).expanded(1.02, 1.05)
            if not any(box.overlaps(b) for b in placed):
                placed.append(box)
                break
            if hl and k == len(offsets) - 1:
                placed.append(box)  # point mis en avant : on garde l'étiquette quoi qu'il arrive
                break
            ann.remove()
    ax.axvline(t[x_col].median(), color=config.GREY, ls=":", lw=1, zorder=1)
    ax.axhline(t[y_col].median(), color=config.GREY, ls=":", lw=1, zorder=1)
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    if xlabel:
        ax.set_xlabel(xlabel, color=config.DARK)
    if ylabel:
        ax.set_ylabel(ylabel, color=config.DARK)
    return _finish(fig, ax, title, note)


def heatmap_share(table: pd.DataFrame, row_col: str, col_col: str, value_col: str,
                  title: str, note: str) -> Figure:
    """Carte de chaleur des parts (gris -> accent), valeur écrite dans chaque case."""
    pv = table.pivot_table(index=row_col, columns=col_col, values=value_col,
                           aggfunc="mean", observed=True)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("soai", ["#F2F2F2", config.ACCENT])
    fig, ax = plt.subplots(figsize=(max(6, 1.1 * pv.shape[1] + 3), max(3, 0.45 * pv.shape[0] + 2)))
    ax.imshow(pv.values, cmap=cmap, vmin=0, vmax=max(0.01, np.nanmax(pv.values)), aspect="auto")
    for i in range(pv.shape[0]):
        for j in range(pv.shape[1]):
            v = pv.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if v > 0.6 * np.nanmax(pv.values) else "black")
    ax.set_xticks(range(pv.shape[1]), [_wrap(c, 14) for c in pv.columns], fontsize=8)
    ax.set_yticks(range(pv.shape[0]), [_wrap(r, 40) for r in pv.index], fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    return _finish(fig, ax, title, note)
