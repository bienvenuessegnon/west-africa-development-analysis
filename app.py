"""Explorateur interactif : historique WDI + prévisions 2025–2034 par pays.

Lancer : pip install -r requirements-app.txt && streamlit run app.py
Prérequis : data/processed/forecasts_2025_2034.csv (python -m src.forecast).
"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.config import COUNTRIES
from src.data import load_panel
from src.forecast import FORECAST_FILE
from src.plots_forecast import SHORT, _fan

st.set_page_config(page_title="Afrique de l'Ouest : historique et prévisions", layout="wide")


@st.cache_data
def data():
    return load_panel(), pd.read_csv(FORECAST_FILE)


panel, fc = data()
names = {v: k for k, v in COUNTRIES.items()}

st.title("Afrique de l'Ouest : historique et prévisions 2025–2034")
st.caption("Données : Banque mondiale, World Development Indicators (CC BY 4.0). Prévisions : combinaison ETS amorti "
           "+ dérive, intervalles empiriques 80 % / 95 % issus d'un backtest. Extrapolations de tendances : "
           "aucun choc n'est modélisé.")

with st.sidebar:
    country = st.selectbox("Pays", sorted(names), index=sorted(names).index("Bénin"))
    indicator = st.selectbox("Indicateur", list(SHORT), format_func=lambda c: SHORT[c][0])
    compare = st.multiselect("Comparer avec", [c for c in sorted(names) if c != country])
    start = st.slider("Début de l'historique", 1990, 2020, 2000, step=5)

iso3 = names[country]
label, unit, scale = SHORT[indicator]
sub = fc[(fc.iso3 == iso3) & (fc.indicator == indicator)]
hist = panel[(panel.iso3 == iso3) & (panel.year >= start)].dropna(subset=[indicator]).sort_values("year")

left, right = st.columns([2, 1])
with left:
    fig, ax = plt.subplots(figsize=(9, 4.8))
    _fan(ax, hist, sub, indicator)
    for other in compare:
        o = names[other]
        h = panel[(panel.iso3 == o) & (panel.year >= start)].dropna(subset=[indicator])
        f = fc[(fc.iso3 == o) & (fc.indicator == indicator)]
        line = ax.plot(h.year, h[indicator] / scale, lw=1, alpha=0.7, label=other)[0]
        ax.plot(f.year, f["mean"] / scale, lw=1, ls="--", color=line.get_color())
    ax.set_title(f"{country} — {label}")
    ax.set_ylabel(unit)
    if compare:
        ax.legend(fontsize=8)
    st.pyplot(fig)

with right:
    last = sub.iloc[0]
    end = sub.iloc[-1]
    st.metric(f"Dernière valeur ({int(last.last_observed_year)})", f"{last.last_observed_value / scale:,.1f}")
    st.metric(f"Prévision {int(end.year)}", f"{end['mean'] / scale:,.1f}",
              delta=f"{(end['mean'] - last.last_observed_value) / scale:+,.1f}")
    st.write(f"Intervalle 80 % : {end.lo80 / scale:,.1f} – {end.hi80 / scale:,.1f}")
    st.write(f"Intervalle 95 % : {end.lo95 / scale:,.1f} – {end.hi95 / scale:,.1f}")

st.subheader("Tableau des prévisions")
table = sub[["year", "mean", "lo80", "hi80", "lo95", "hi95"]].copy()
table[["mean", "lo80", "hi80", "lo95", "hi95"]] /= scale
st.dataframe(table.round(2).set_index("year"), width="stretch")
