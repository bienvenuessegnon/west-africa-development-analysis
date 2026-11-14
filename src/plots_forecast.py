"""Graphiques des prévisions 2025–2034 (style sobre, Bénin en violet)."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import COUNTRIES
from .plots import ACCENT, GREY, INK, _finish

SHORT = {
    "life_expectancy": ("Espérance de vie", "années", 1),
    "gdp_pc": ("PIB par habitant", "USD constants 2015", 1),
    "under5_mortality": ("Mortalité des moins de 5 ans", "pour 1 000 naissances", 1),
    "electricity": ("Accès à l'électricité", "% de la population", 1),
    "internet": ("Utilisateurs d'Internet", "% de la population", 1),
    "population": ("Population", "millions d'habitants", 1e6),
}
NOTE = "Prévisions : combinaison ETS amorti + dérive · bandes : intervalles 80 % et 95 % · aucun choc modélisé"


def _fmt(v: float) -> str:
    return f"{v:,.0f}".replace(",", " ") if abs(v) >= 1000 else (f"{v:.1f}" if abs(v) >= 10 else f"{v:.2f}")


def _fan(ax, hist: pd.DataFrame, fc: pd.DataFrame, col: str, color=ACCENT, annotate=True, lw=2.2):
    scale = SHORT[col][2]
    ax.plot(hist.year, hist[col] / scale, color=INK, lw=1.6)
    if fc.empty:
        return
    last = hist.dropna(subset=[col]).iloc[-1]
    years = np.r_[last.year, fc.year]
    def link(c):
        return np.r_[last[col], fc[c]] / scale
    ax.fill_between(years, link("lo95"), link("hi95"), color=color, alpha=0.12, lw=0)
    ax.fill_between(years, link("lo80"), link("hi80"), color=color, alpha=0.25, lw=0)
    ax.plot(years, link("mean"), color=color, lw=lw)
    ax.axvline(last.year, color="#999", lw=0.8, ls=":")
    if annotate:
        end = fc.iloc[-1]
        ax.annotate(_fmt(end["mean"] / scale), (end.year, end["mean"] / scale), xytext=(4, 0),
                    textcoords="offset points", color=color, fontweight="bold", va="center", fontsize=9)


def fan_benin(panel: pd.DataFrame, fc: pd.DataFrame, path: Path | None = None, iso3: str = "BEN"):
    """Six indicateurs du Bénin : historique 1990– + prévisions jusqu'en 2034 (fan charts)."""
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.2))
    hist = panel[panel.iso3 == iso3].sort_values("year")
    for ax, col in zip(axes.flat, SHORT):
        h = hist.dropna(subset=[col])
        _fan(ax, h, fc[(fc.iso3 == iso3) & (fc.indicator == col)], col)
        ax.set_title(SHORT[col][0], fontsize=11.5)
        ax.set_ylabel(SHORT[col][1], fontsize=9)
        ax.set_xlim(1990, 2036.5)
        if col in ("electricity", "internet"):
            ax.set_ylim(0, 100)
    fig.suptitle(f"{COUNTRIES[iso3]} — historique et prévisions jusqu'en 2034", fontweight="bold", fontsize=14)
    fig.text(0.99, 0.005, NOTE, fontsize=7.5, color="#777", ha="right")
    return _finish(fig, path)


def small_multiples(panel: pd.DataFrame, fc: pd.DataFrame, col: str, path: Path | None = None, start=2000):
    """Un petit graphique par pays (16), même échelle, Bénin en violet."""
    order = (fc[(fc.indicator == col) & (fc.year == fc.year.max())].sort_values("mean", ascending=False).iso3)
    fig, axes = plt.subplots(4, 4, figsize=(13, 10), sharex=True, sharey=True)
    for ax, iso3 in zip(axes.flat, order):
        h = panel[(panel.iso3 == iso3) & (panel.year >= start)].dropna(subset=[col]).sort_values("year")
        _fan(ax, h, fc[(fc.iso3 == iso3) & (fc.indicator == col)], col,
             color=ACCENT if iso3 == "BEN" else "#0E7490", lw=1.8)
        ax.set_title(COUNTRIES[iso3], fontsize=10.5, color=ACCENT if iso3 == "BEN" else INK)
        ax.tick_params(labelsize=8)
    for ax in axes.flat[len(order):]:
        ax.axis("off")
    if col in ("electricity", "internet"):
        axes.flat[0].set_ylim(0, 100)
    fig.suptitle(f"{SHORT[col][0]} ({SHORT[col][1]}) : {start}–{int(fc.year.max())}, "
                 f"pays classés par valeur prévue en {int(fc.year.max())}", fontweight="bold", fontsize=13)
    fig.text(0.99, 0.005, NOTE, fontsize=7.5, color="#777", ha="right")
    return _finish(fig, path)


def ranking_2034(fc: pd.DataFrame, col: str, path: Path | None = None, year: int = 2034):
    """Classement prévu en ``year`` : point = prévision, barre = intervalle 80 %, ◦ = dernière valeur observée."""
    t = fc[(fc.indicator == col) & (fc.year == year)].sort_values("mean")
    scale = SHORT[col][2]
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    y = np.arange(len(t))
    colors = [ACCENT if i == "BEN" else INK for i in t.iso3]
    ax.hlines(y, t.lo80 / scale, t.hi80 / scale, color=[ACCENT if i == "BEN" else GREY for i in t.iso3], lw=5, alpha=0.8)
    ax.scatter(t.last_observed_value / scale, y, facecolors="white", edgecolors="#888", s=28, zorder=3,
               label=f"dernière valeur observée ({int(t.last_observed_year.max())})")
    ax.scatter(t["mean"] / scale, y, color=colors, s=40, zorder=4, label=f"prévision {year}")
    for yi, (_, r) in zip(y, t.iterrows()):
        ax.text(r.hi80 / scale, yi, f"  {_fmt(r['mean'] / scale)}", va="center", fontsize=8.5,
                color=ACCENT if r.iso3 == "BEN" else INK, fontweight="bold" if r.iso3 == "BEN" else None)
    ax.set_yticks(y, t.country)
    for lab, iso3 in zip(ax.get_yticklabels(), t.iso3):
        if iso3 == "BEN":
            lab.set_color(ACCENT); lab.set_fontweight("bold")
    ax.set_xlabel(SHORT[col][1])
    ax.set_title(f"{SHORT[col][0]} prévue en {year} (barre : intervalle 80 %)")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.grid(axis="y", visible=False)
    return _finish(fig, path)


def backtest_by_horizon(by_h: pd.DataFrame, path: Path | None = None):
    """Backtest 2015–2024 : erreur moyenne en % (MAPE) selon l'horizon, par méthode."""
    styles = {"Dernière valeur": (GREY, ":"), "Dérive": ("#E0A800", "--"), "Tendance linéaire": ("#94A3B8", "-."),
              "ETS amorti": ("#0E7490", "-"), "Combinaison ETS + dérive": (ACCENT, "-")}
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for ax, col in zip(axes.flat, SHORT):
        g = by_h[by_h.indicator == col]
        for m, (c, ls) in styles.items():
            ax.plot(g.h, g[m], color=c, ls=ls, lw=2.6 if m.startswith("Combinaison") else 1.5, label=m)
        ax.set_title(SHORT[col][0], fontsize=11.5)
        ax.set_xticks(range(1, 11))
        ax.set_ylim(bottom=0)
    for ax in axes[1]:
        ax.set_xlabel("horizon (années après 2014)")
    for ax in axes[:, 0]:
        ax.set_ylabel("erreur absolue moyenne (%)")
    axes.flat[0].legend(fontsize=8)
    fig.suptitle("Backtest : prévisions faites en 2014 comparées aux valeurs observées 2015–2024",
                 fontweight="bold", fontsize=13)
    return _finish(fig, path)
