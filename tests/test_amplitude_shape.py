"""Algebra and calendar fixtures only. The tests contain no market prices."""

import numpy as np
import pandas as pd
import pytest

from course_research import amplitude_shape as study
from course_research.evidence import key_proof
from course_research.reporting import PAIRED_MODELS, subtraction_label
from volatility_ml.pipeline import CONTRASTS, MODEL_SPECS


def test_shape_at_fixed_sum_of_squares_and_under_rescaling():
    spread = pd.Series(np.ones(20))
    concentrated = pd.Series([np.sqrt(20), *np.zeros(19)])
    assert concentrated.pow(2).sum() == pytest.approx(spread.pow(2).sum())
    assert study.amplitude_shape(spread).iloc[-1] == pytest.approx(1)
    assert study.amplitude_shape(concentrated).iloc[-1] == pytest.approx(1 / np.sqrt(20))
    pd.testing.assert_series_equal(study.amplitude_shape(concentrated),
                                   study.amplitude_shape(-100 * concentrated))
    arbitrary = study.amplitude_shape(pd.Series([i % 7 - 3 for i in range(45)])).dropna()
    assert arbitrary.between(1 / np.sqrt(20), 1).all()


def test_shape_uses_only_the_20_rows_including_origin():
    values = pd.Series([100., *np.ones(19), 2., 3., 90.])
    original = study.amplitude_shape(values)
    assert original.iloc[:19].isna().all()
    assert original.iloc[20] == pytest.approx(21 / np.sqrt(20 * 23))
    changed = values.copy()
    changed.iloc[21:] *= -100
    pd.testing.assert_series_equal(original.iloc[:21], study.amplitude_shape(changed).iloc[:21])


@pytest.mark.parametrize("hole", [np.nan, np.inf, -np.inf])
def test_shape_keeps_missing_rows_in_the_window(hole):
    values = pd.Series([*np.ones(20), hole, *np.ones(20)])
    shape = study.amplitude_shape(values)
    assert shape.iloc[19] == pytest.approx(1)
    assert shape.iloc[20:40].isna().all()
    assert shape.iloc[40] == pytest.approx(1)
    assert study.amplitude_shape(pd.Series(np.zeros(20))).isna().all()


@pytest.fixture
def comparison_fixture():
    calendar = pd.bdate_range("2019-08-01", "2021-03-31")
    ordinal = np.arange(len(calendar))
    returns = (ordinal % 11 - 5) / 10
    columns = MODEL_SPECS[study.BASELINE][1]
    panel = pd.DataFrame({name: (ordinal % (j + 3)) / (j + 3) for j, name in enumerate(columns)},
                         index=calendar)
    panel = panel.assign(r=returns, y=1 + (ordinal % 19) / 10,
                         vix_variance=1 + (ordinal % 13) / 10, ewma=1 + (ordinal % 7) / 10,
                         label_end=pd.Series(calendar, index=calendar).shift(-20),
                         common=(ordinal >= 60) & (ordinal + 20 < len(calendar)))
    start = calendar.get_loc(pd.Timestamp("2020-01-01"))
    valid = panel.iloc[start:-20][["label_end"]].copy()
    valid["main"] = (np.arange(len(valid)) % 20 == 0)
    folds = []
    for year in (2020, 2021):
        i = calendar.get_loc(pd.Timestamp(f"{year}-01-01"))
        folds.append(dict(year=year, fit_cut=f"{year}-01-01",
                          max_train_label_end=calendar[i - 1].date().isoformat(),
                          n_train=i - 20 - 60, n_daily=int(sum(valid.index.year == year))))
    cfg = dict(test_start="2020-01-01", end="2021-03-31", horizon=20,
               seed=7, bootstrap_block=3, bootstrap_draws=100)
    return panel, cfg, {"keys": key_proof(valid), "annual_folds": folds}


def test_two_actual_ridge_fits_per_fold_same_rows_and_past_scaler(comparison_fixture, monkeypatch):
    panel, cfg, receipt = comparison_fixture
    original = study.compare_amplitude_shape(panel, cfg, receipt)
    references = {field: original[field] for field in ("main_metrics", "daily_metrics")}
    fitted_calls = []
    real_fit = study.fit_log_model

    def observe(model, train, columns, hybrid):
        fitted, smearing = real_fit(model, train, columns, hybrid=hybrid)
        np.testing.assert_allclose(fitted.steps[0][1].mean_, train[columns].mean())
        assert fitted.steps[1][1].alpha == 100
        assert hybrid is False
        assert smearing > 0
        fitted_calls.append((train.index.copy(), tuple(columns)))
        return fitted, smearing

    monkeypatch.setattr(study, "fit_log_model", observe)
    result = study.compare_amplitude_shape(panel, cfg, receipt, references=references)
    assert result["fits"] == len(fitted_calls) == 4
    for baseline, candidate in zip(fitted_calls[:2], fitted_calls[2:]):
        assert baseline[0].equals(candidate[0])
        assert candidate[1] == (*baseline[1], study.FEATURE)
    assert result["keys"] == receipt["keys"]
    assert result["primary"]["mean"] == pytest.approx(
        result["main_metrics"][study.BASELINE]["QLIKE"] - result["main_metrics"][study.CHALLENGER]["QLIKE"]
    )
    a, b = result["primary"]["annual"]
    assert result["primary"]["without_year"] == [
        {"year": a["year"], "n": b["n"], "mean": pytest.approx(b["mean"])},
        {"year": b["year"], "n": a["n"], "mean": pytest.approx(a["mean"])},
    ]


def test_missing_feature_or_wrong_keys_refuse_before_fitting(comparison_fixture, monkeypatch):
    panel, cfg, receipt = comparison_fixture
    monkeypatch.setattr(study, "fit_log_model", lambda *args, **kwargs: pytest.fail("Fit prématuré"))
    wrong = receipt | {"keys": receipt["keys"] | {"main_sha256": "0" * 64}}
    with pytest.raises(ValueError, match="attestation historique"):
        study.compare_amplitude_shape(panel, cfg, wrong)
    panel.loc[panel.index[85], "r"] = np.nan
    with pytest.raises(ValueError, match="perdre des lignes"):
        study.compare_amplitude_shape(panel, cfg, receipt)


def test_reference_drift_on_dense_grid_refuses_candidate_fits(comparison_fixture, monkeypatch):
    panel, cfg, receipt = comparison_fixture
    original = study.compare_amplitude_shape(panel, cfg, receipt)
    references = {field: original[field] for field in ("main_metrics", "daily_metrics")}
    references["daily_metrics"][study.EXTERNAL]["QLIKE"] += 0.1
    real_fit = study.fit_log_model
    calls = []

    def observe(model, train, columns, hybrid):
        assert study.FEATURE not in columns
        calls.append(tuple(columns))
        return real_fit(model, train, columns, hybrid=hybrid)

    monkeypatch.setattr(study, "fit_log_model", observe)
    with pytest.raises(ValueError, match="daily_metrics.vix_calibrated.QLIKE"):
        study.compare_amplitude_shape(panel, cfg, receipt, references=references)
    assert len(calls) == 2


def test_display_keeps_the_sign_defined_in_the_historical_pipeline():
    assert PAIRED_MODELS["VIX_increment"] == CONTRASTS["primary_vix"]
    assert subtraction_label(*CONTRASTS["hybrid_vs_direct"]) == (
        "Ridge direct avec VIX − Ridge hybride avec VIX"
    )
