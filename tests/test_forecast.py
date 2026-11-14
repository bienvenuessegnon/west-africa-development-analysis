import numpy as np
import pandas as pd
import pytest

from src import forecast as fc


@pytest.fixture
def trend_panel() -> pd.DataFrame:
    """Deux pays, 1990–2024, six indicateurs à tendance régulière (+ léger bruit)."""
    rng = np.random.default_rng(1)
    rows = []
    for k, iso3 in enumerate(["BEN", "TGO"]):
        for year in range(1990, 2025):
            t = year - 1990
            rows.append({
                "iso3": iso3, "country": f"Pays {iso3}", "is_aggregate": False, "year": year,
                "life_expectancy": 50 + k + 0.3 * t + rng.normal(0, 0.05),
                "gdp_pc": 700 * (1 + k) * 1.02 ** t * np.exp(rng.normal(0, 0.01)),
                "under5_mortality": 180 * 0.97 ** t,
                "electricity": 100 / (1 + np.exp(-(-2 + 0.12 * t + 0.2 * k))),
                "internet": 100 / (1 + np.exp(-(-6 + 0.2 * t))),
                "population": 5e6 * (1 + k) * 1.03 ** t,
            })
    return pd.DataFrame(rows)


def test_transforms_roundtrip_and_bounds():
    x = np.array([0.5, 12.0, 50.0, 99.0])
    for kind in ("identity", "log", "logit"):
        assert np.allclose(fc.inverse(fc.transform(x, kind), kind), x)
    z = np.linspace(-50, 50, 101)
    p = fc.inverse(z, "logit")
    assert (p >= 0).all() and (p <= 100).all()


def test_baselines_exact_on_straight_line():
    z = np.arange(20, dtype=float) * 0.5 + 3
    expected = 3 + 0.5 * np.arange(20, 25)
    assert np.allclose(fc.drift(z, 5), expected)
    assert np.allclose(fc.linear(z, 5), expected)
    assert np.allclose(fc.naive(z, 5), z[-1])


def test_ets_follows_a_clean_trend():
    z = 50 + 0.3 * np.arange(30) + np.random.default_rng(0).normal(0, 0.05, 30)
    pred = fc.ets(z, 5)
    assert pred.shape == (5,)
    assert np.all(np.diff(pred) > 0) and abs(pred[0] - (50 + 0.3 * 30)) < 0.5


def test_series_interpolates_internal_gaps(trend_panel):
    panel = trend_panel.copy()
    panel.loc[(panel.iso3 == "BEN") & (panel.year == 2000), "gdp_pc"] = np.nan
    s = fc.series(panel, "BEN", "gdp_pc")
    assert 2000 in s.index and s.notna().all()


def test_backtest_has_no_leakage(trend_panel):
    bt = fc.backtest(trend_panel, origin=2014)
    assert bt.year.min() == 2015 and bt.year.max() == 2024
    assert set(bt.h) == set(range(1, 11))
    future = trend_panel.copy()
    cols = list(fc.TARGETS)
    future.loc[future.year > 2014, cols] = future.loc[future.year > 2014, cols] * 0.9
    bt2 = fc.backtest(future, origin=2014)
    for m in fc.METHODS:
        assert np.allclose(bt[m], bt2[m]), m  # les prévisions n'utilisent pas l'après-2014


def test_combination_beats_naive_on_trending_data(trend_panel):
    metrics = fc.backtest_metrics(fc.backtest(trend_panel, origin=2014))
    mape = metrics.pivot(index="indicator", columns="methode", values="MAPE")
    assert (mape[fc.COMBO] < mape["Dernière valeur"]).all()


def test_error_quantiles_monotone(trend_panel):
    q = fc.error_quantiles(fc.backtest(trend_panel, origin=2014), fc.COMBO)
    assert (q.q95 >= q.q80).all()
    for _, g in q.groupby("indicator"):
        assert g.sort_values("h").q80.is_monotonic_increasing


def test_forecasts_bounded_and_ordered(trend_panel):
    bt = fc.backtest(trend_panel, origin=2014)
    q = fc.error_quantiles(bt, fc.COMBO)
    cov = fc.coverage(bt, fc.COMBO, q)
    assert cov[["couverture_80", "couverture_95"]].apply(lambda c: c.between(0, 100)).all().all()
    out = fc.forecast_all(trend_panel, q, countries=["BEN", "TGO"])
    assert out.year.min() == 2025 and out.year.max() == 2034
    assert len(out) == 2 * len(fc.TARGETS) * 10
    pct = out[out.indicator.isin(["electricity", "internet"])]
    assert (pct[["lo95", "hi95"]] >= 0).all().all() and (pct[["lo95", "hi95"]] <= 100).all().all()
    assert (out.lo95 <= out.lo80).all() and (out.lo80 <= out["mean"]).all()
    assert (out["mean"] <= out.hi80).all() and (out.hi80 <= out.hi95).all()
