"""Verify the opt-in EDA formulas and the maturity contract on algebraic fixtures."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from course_research.development import development_diagnostics
from volatility_ml.data import H1, VIX


@pytest.fixture
def diagnostic_panel():
    dates = pd.bdate_range("2001-01-01", periods=36)
    x = np.arange(36, dtype=float)
    panel = pd.DataFrame({"r": np.sin(x) + x / 25, "y": np.exp(x / 30), "common": True},
                         index=dates)
    panel["label_end"] = pd.Series(dates, index=dates).shift(-4)
    for position, col in enumerate([*H1, VIX]):
        panel[col] = np.cos(x / (position + 1))
    return panel, dates[31]


def test_maturity_and_independent_diagnostic_formulas(diagnostic_panel):
    panel, cut = diagnostic_panel
    out = development_diagnostics(panel, cut)
    values = panel.r.iloc[:27].to_numpy()
    centered = values - values.mean()
    n = len(values)
    assert out["n"] == n
    assert out["max_label_end"] == panel.index[30].strftime("%Y-%m-%d")
    autocovariances = np.correlate(centered, centered, "full")[n - 1:n + 10]
    acf = autocovariances[1:] / autocovariances[0]
    expected_q = sum(n * (n + 2) * rho**2 / (n - k) for k, rho in enumerate(acf, 1))
    assert out["lb_returns"]["statistic"] == pytest.approx(expected_q)
    assert out["lb_returns"]["p_asymptotic"] == pytest.approx(stats.chi2.sf(expected_q, 10))
    squares = pd.Series(centered**2)
    lags = pd.concat([squares.shift(k) for k in range(1, 11)], axis=1).iloc[10:].to_numpy()
    target = squares.iloc[10:].to_numpy()
    fitted = lags - lags.mean(axis=0)
    projection, _ = np.linalg.qr(fitted, mode="reduced")
    expected_lm = len(target) * np.linalg.norm(projection.T @ (target - target.mean()))**2 / np.var(target) / len(target)
    assert out["arch_lm"]["n"] == n - 10
    assert out["arch_lm"]["statistic"] == pytest.approx(expected_lm)
    dist = out["distribution"]
    assert sum(dist["histogram_counts"]) + dist["omitted_from_histogram"] == n
    assert len(dist["normal_quantiles"]) == len(dist["observed_quantiles"]) == 49


def test_future_mutation_does_not_change_development(diagnostic_panel):
    panel, cut = diagnostic_panel
    expected = development_diagnostics(panel, cut)
    panel.iloc[27:, panel.columns.get_loc("r")] *= 100
    panel.iloc[27:, panel.columns.get_loc("y")] *= 10
    assert development_diagnostics(panel, cut) == expected


def test_rejects_internal_holes_and_degenerate_returns(diagnostic_panel):
    panel, cut = diagnostic_panel
    panel.loc[panel.index[4], "common"] = False
    with pytest.raises(ValueError, match="sans trou"):
        development_diagnostics(panel, cut)
    panel["common"] = True
    panel["r"] = 1.0
    with pytest.raises(ValueError, match="variance finie et positive"):
        development_diagnostics(panel, cut)
