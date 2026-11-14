"""Prévisions 2025–2034 des indicateurs clés, avec backtest et intervalles de prédiction.

Cinq méthodes, ajustées pays par pays sur une échelle transformée qui garantit des prévisions plausibles :

* ``log`` pour les grandeurs positives (PIB par habitant, population, mortalité des moins de 5 ans) ;
* ``logit`` pour les pourcentages (électricité, Internet) : retransformées, les prévisions restent dans ]0, 100[
  et suivent une croissance logistique (ralentissement à l'approche de la saturation) ;
* identité pour l'espérance de vie.

Méthodes : dernière valeur connue, dérive (marche aléatoire avec dérive), tendance linéaire (références),
lissage exponentiel à tendance amortie ETS(A,Ad,N) (statsmodels) et combinaison (moyenne ETS amorti + dérive).

Protocole (deux origines, sans fuite) :

1. **Validation** — données ≤ 2004, prévision 2005–2014. La méthode principale est celle qui a le meilleur rang moyen
   (MAPE) sur les six indicateurs ; on y estime aussi les quantiles d'erreur des intervalles.
2. **Backtest** — données ≤ 2014, prévision 2015–2024 (horizons 1 à 10 ans) : MAE/MAPE de toutes les méthodes
   et couverture réelle des intervalles 80 % / 95 %.
3. **Prévision finale** — toutes les données, jusqu'en 2034 ; quantiles d'erreur ré-estimés sur les deux origines.

Intervalles de prédiction **empiriques** : à l'horizon h, ± le quantile 80 % (ou 95 %) des erreurs absolues
commises à ce même horizon dans les backtests (échelle transformée, puis retransformation). Les intervalles
théoriques d'ETS se sont révélés bien trop étroits sur 10 ans. La couverture est vérifiée hors échantillon : quantiles
estimés sur la validation (origine 2004), testés sur le backtest (origine 2014).

Usage : ``python -m src.forecast``
"""
from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd

from .config import COUNTRIES, FIGURES_DIR, PROCESSED_DIR, ROOT

TARGETS = {  # colonne -> transformation
    "life_expectancy": "identity",
    "gdp_pc": "log",
    "under5_mortality": "log",
    "electricity": "logit",
    "internet": "logit",
    "population": "log",
}
FIRST_YEAR = 1990
VALIDATION_ORIGIN = 2004
BACKTEST_ORIGIN = 2014
HORIZON = 10
FORECAST_END = 2034
COMBO = "Combinaison ETS + dérive"
METHODS = ["Dernière valeur", "Dérive", "Tendance linéaire", "ETS amorti", COMBO]
EPS = 0.1  # bornes pour le logit : [0,1 %, 99,9 %]
FORECAST_FILE = PROCESSED_DIR / "forecasts_2025_2034.csv"
REPORTS = ROOT / "reports"


# --------------------------------------------------------------------------- transformations
def transform(x, kind: str):
    x = np.asarray(x, dtype=float)
    if kind == "log":
        return np.log(x)
    if kind == "logit":
        p = np.clip(x, EPS, 100 - EPS) / 100
        return np.log(p / (1 - p))
    return x


def inverse(z, kind: str):
    z = np.asarray(z, dtype=float)
    if kind == "log":
        return np.exp(z)
    if kind == "logit":
        return 100 / (1 + np.exp(-z))
    return z


def series(panel: pd.DataFrame, iso3: str, col: str, end: int | None = None) -> pd.Series:
    """Série annuelle d'un pays (trous internes interpolés linéairement), jusqu'à ``end`` inclus."""
    s = panel.loc[(panel.iso3 == iso3) & (panel.year >= FIRST_YEAR), ["year", col]].dropna()
    if end is not None:
        s = s[s.year <= end]
    s = s.set_index("year")[col].sort_index()
    if s.empty:
        return s
    full = s.reindex(range(int(s.index.min()), int(s.index.max()) + 1)).interpolate()
    return full.astype(float)


# --------------------------------------------------------------------------- méthodes (échelle transformée)
def naive(z: np.ndarray, h: int) -> np.ndarray:
    return np.repeat(z[-1], h)


def drift(z: np.ndarray, h: int) -> np.ndarray:
    slope = (z[-1] - z[0]) / (len(z) - 1)
    return z[-1] + slope * np.arange(1, h + 1)


def linear(z: np.ndarray, h: int) -> np.ndarray:
    t = np.arange(len(z))
    slope, intercept = np.polyfit(t, z, 1)
    return intercept + slope * np.arange(len(z), len(z) + h)


def ets(z: np.ndarray, h: int) -> np.ndarray:
    """ETS(A,Ad,N) estimé par maximum de vraisemblance : prévision moyenne (échelle transformée)."""
    from statsmodels.tsa.exponential_smoothing.ets import ETSModel

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = ETSModel(pd.Series(np.asarray(z, dtype=float)), error="add", trend="add",
                       damped_trend=True).fit(disp=False, maxiter=2000)
    return np.asarray(fit.forecast(h), dtype=float)


def all_methods(z: np.ndarray, h: int) -> dict[str, np.ndarray]:
    """Prévisions de toutes les méthodes (échelle transformée)."""
    preds = {"Dernière valeur": naive(z, h), "Dérive": drift(z, h), "Tendance linéaire": linear(z, h),
             "ETS amorti": ets(z, h)}
    preds[COMBO] = (preds["ETS amorti"] + preds["Dérive"]) / 2
    return preds


# --------------------------------------------------------------------------- backtest
def backtest(panel: pd.DataFrame, origin: int = BACKTEST_ORIGIN, horizon: int = HORIZON,
             countries=None) -> pd.DataFrame:
    """Prévisions faites avec les données ≤ ``origin`` pour origin+1 … origin+horizon, vs observé.

    Colonnes : valeurs prévues de chaque méthode (unités d'origine), ``z_<méthode>`` (échelle transformée),
    et ``z_actual``."""
    rows = []
    for iso3 in countries or list(COUNTRIES):
        for col, kind in TARGETS.items():
            train = series(panel, iso3, col, end=origin)
            if len(train) < 10 or train.index.max() < origin - 2:
                continue
            last = int(train.index.max())
            h = origin + horizon - last
            preds = all_methods(transform(train.to_numpy(), kind), h)
            actual = series(panel, iso3, col)
            for i, year in enumerate(range(last + 1, last + h + 1)):
                if year <= origin or year not in actual.index:
                    continue
                rec = {"origin": origin, "iso3": iso3, "indicator": col, "year": year, "h": year - origin,
                       "actual": float(actual[year]), "z_actual": float(transform([actual[year]], kind)[0])}
                for m, v in preds.items():
                    rec[m] = float(inverse(v[i], kind))
                    rec[f"z_{m}"] = float(v[i])
                rows.append(rec)
    return pd.DataFrame(rows)


def backtest_metrics(bt: pd.DataFrame) -> pd.DataFrame:
    """MAE (unités de l'indicateur), MAPE (%) et MAE à 10 ans, par indicateur et par méthode."""
    out = []
    for col, g in bt.groupby("indicator", sort=False):
        for m in METHODS:
            err = (g[m] - g["actual"]).abs()
            out.append({"indicator": col, "methode": m, "MAE": err.mean(),
                        "MAPE": (err / g["actual"].abs()).mean() * 100,
                        "MAE_h10": err[g.h == g.h.max()].mean(), "n": len(g)})
    return pd.DataFrame(out)


def select_method(metrics: pd.DataFrame) -> tuple[str, pd.Series]:
    """Méthode au meilleur rang moyen de MAPE sur l'ensemble des indicateurs."""
    ranks = metrics.assign(rang=metrics.groupby("indicator").MAPE.rank()).groupby("methode").rang.mean()
    return str(ranks.idxmin()), ranks.sort_values()


def error_quantiles(bt: pd.DataFrame, method: str) -> pd.DataFrame:
    """Demi-largeurs empiriques des intervalles (échelle transformée), par indicateur et horizon.

    Quantiles 80 % et 95 % des erreurs absolues ``|observé − prévu|`` du backtest à chaque horizon, rendus
    croissants avec l'horizon (l'incertitude ne peut pas diminuer en s'éloignant)."""
    err = bt.assign(e=(bt.z_actual - bt[f"z_{method}"]).abs())
    q = err.groupby(["indicator", "h"]).e.quantile([0.80, 0.95]).unstack()
    q.columns = ["q80", "q95"]
    q = q.groupby(level="indicator").cummax()
    return q.reset_index()


def coverage(bt: pd.DataFrame, method: str, quantiles: pd.DataFrame) -> pd.DataFrame:
    """Part (%) des valeurs observées tombant dans les intervalles 80/95 % construits avec ``quantiles``."""
    g = bt.merge(quantiles, on=["indicator", "h"], how="left")
    err = (g.z_actual - g[f"z_{method}"]).abs()
    g = g.assign(c80=(err <= g.q80) * 100.0, c95=(err <= g.q95) * 100.0)
    out = g.groupby("indicator", sort=False)[["c80", "c95"]].mean().reset_index()
    return out.rename(columns={"c80": "couverture_80", "c95": "couverture_95"})


# --------------------------------------------------------------------------- prévisions finales
def forecast_all(panel: pd.DataFrame, quantiles: pd.DataFrame, method: str = COMBO,
                 end: int = FORECAST_END, countries=None) -> pd.DataFrame:
    """Prévisions jusqu'à ``end`` (depuis la dernière année observée de chaque série), intervalles 80/95 %."""
    rows = []
    names = panel.drop_duplicates("iso3").set_index("iso3")["country"]
    for iso3 in countries or list(COUNTRIES):
        for col, kind in TARGETS.items():
            s = series(panel, iso3, col)
            h = end - int(s.index.max()) if len(s) else 0
            if len(s) < 10 or h <= 0:
                continue
            preds = all_methods(transform(s.to_numpy(), kind), h)
            mean = preds[method]
            q = quantiles[quantiles.indicator == col].set_index("h")
            for i, year in enumerate(range(int(s.index.max()) + 1, end + 1)):
                rec = {"iso3": iso3, "country": names.get(iso3, iso3), "indicator": col, "year": year,
                       "last_observed_year": int(s.index.max()), "last_observed_value": float(s.iloc[-1]),
                       "mean": float(inverse(mean[i], kind))}
                for lvl in (80, 95):
                    half = q.loc[min(i + 1, q.index.max()), f"q{lvl}"]
                    rec[f"lo{lvl}"] = float(inverse(mean[i] - half, kind))
                    rec[f"hi{lvl}"] = float(inverse(mean[i] + half, kind))
                rec.update({"method": method, "transform": kind})
                rows.append(rec)
    return pd.DataFrame(rows)


def run(panel=None, make_figures: bool = True) -> dict:
    from .data import load_panel
    from . import plots_forecast as pf

    panel = load_panel() if panel is None else panel
    val = backtest(panel, origin=VALIDATION_ORIGIN)
    val_metrics = backtest_metrics(val)
    method, ranks = select_method(val_metrics)
    val_q = error_quantiles(val, method)

    test = backtest(panel, origin=BACKTEST_ORIGIN)
    test_metrics = backtest_metrics(test)
    cov = coverage(test, method, val_q)
    final_q = error_quantiles(pd.concat([val, test]), method)
    fc = forecast_all(panel, final_q, method)

    REPORTS.mkdir(exist_ok=True)
    fc.round(4).to_csv(FORECAST_FILE, index=False)
    val_metrics.round(4).to_csv(REPORTS / "forecast_validation_metrics.csv", index=False)
    test_metrics.round(4).to_csv(REPORTS / "forecast_backtest_metrics.csv", index=False)
    cov.round(2).to_csv(REPORTS / "forecast_coverage.csv", index=False)
    final_q.round(5).to_csv(REPORTS / "forecast_interval_quantiles.csv", index=False)
    by_h = (test.assign(**{m: (test[m] - test.actual).abs() / test.actual.abs() * 100 for m in METHODS})
                .groupby(["indicator", "h"])[METHODS].mean().reset_index())
    by_h.round(4).to_csv(REPORTS / "forecast_backtest_mape_by_horizon.csv", index=False)

    ben = fc[(fc.iso3 == "BEN") & (fc.year == FORECAST_END)].set_index("indicator")
    summary = {
        "validation_origin": VALIDATION_ORIGIN, "backtest_origin": BACKTEST_ORIGIN, "horizon": HORIZON,
        "selected_method": method, "mean_rank_validation": ranks.round(3).to_dict(),
        "n_points": {"validation": int(len(val)), "backtest": int(len(test))},
        "benin_2034": {c: {k: float(ben.loc[c, k]) for k in
                           ["last_observed_year", "last_observed_value", "mean", "lo80", "hi80", "lo95", "hi95"]}
                       for c in ben.index},
    }
    (REPORTS / "forecast_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    (REPORTS / "forecast.md").write_text(_markdown(summary, val_metrics, test_metrics, cov))
    if make_figures:
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        pf.fan_benin(panel, fc, FIGURES_DIR / "09_previsions_benin.png")
        pf.small_multiples(panel, fc, "life_expectancy", FIGURES_DIR / "10_previsions_esperance_vie_16_pays.png")
        pf.small_multiples(panel, fc, "electricity", FIGURES_DIR / "11_previsions_electricite_16_pays.png")
        pf.ranking_2034(fc, "life_expectancy", FIGURES_DIR / "12_classement_2034_esperance_vie.png")
        pf.backtest_by_horizon(by_h, FIGURES_DIR / "13_backtest_horizon.png")
    return {"validation": val, "validation_metrics": val_metrics, "backtest": test, "metrics": test_metrics,
            "coverage": cov, "forecasts": fc, "summary": summary, "by_horizon": by_h, "method": method}


def _markdown(summary, val_metrics, test_metrics, cov) -> str:
    def table(df):
        df = df.copy()
        return "\n".join(["| " + " | ".join(df.columns) + " |", "|" + " --- |" * len(df.columns)] +
                         ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)])
    piv = lambda m, v: m.pivot(index="methode", columns="indicator", values=v).loc[METHODS].round(2).reset_index()
    return (f"# Prévisions — backtest et calibration\n\nMéthode retenue sur la validation (origine "
            f"{summary['validation_origin']}) : **{summary['selected_method']}**.\n\n"
            f"## Validation (données ≤ {summary['validation_origin']}, prévision sur 10 ans) — MAPE (%)\n\n"
            + table(piv(val_metrics, "MAPE")) +
            f"\n\n## Backtest (données ≤ {summary['backtest_origin']}, prévision 2015–2024) — MAPE (%)\n\n"
            + table(piv(test_metrics, "MAPE")) +
            "\n\n## Backtest — MAE (unités de l'indicateur)\n\n" + table(piv(test_metrics, "MAE")) +
            "\n\n## Couverture des intervalles sur le backtest 2015–2024 (%, quantiles estimés sur la validation)\n\n" + table(cov.round(1)) + "\n")


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    res = run()
    print("Méthode retenue :", res["method"])
    print(res["metrics"].round(3).to_string(index=False))
    print(res["coverage"].to_string(index=False))
    print(json.dumps(res["summary"]["benin_2034"], indent=1, ensure_ascii=False))
    print(f"Prévisions -> {FORECAST_FILE}")
