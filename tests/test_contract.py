"""Small references and temporal leakage checks for the course project."""
import sys

import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from volatility_ml.data import H1, VIX, annual_folds, make_panel, read_series
from volatility_ml.garch import GarchFit, future_variance_path
from volatility_ml.models import estimator, fit_log_model, fit_multiplier, forecast_log, qlike
from volatility_ml.pipeline import garch_vector

CONFIG = {"horizon": 20, "vix_lag": 1, "ewma_decay": .94}


def invented():
    dates = pd.bdate_range("2018-01-02", periods=850)
    x = np.arange(len(dates))
    returns = .012 * np.sin(.35 * x) + .002 * np.cos(x)
    return pd.DataFrame({"spx": 100 * np.exp(returns.cumsum()), "vix": 19 + 3 * np.sin(x / 8)}, index=dates)


def test_target_exact_twenty_and_label_end():
    prices = invented()
    panel = make_panel(prices, CONFIG)
    i = 85
    expected = np.square(np.log(prices.spx.iloc[i+1:i+21].to_numpy() / prices.spx.iloc[i:i+20].to_numpy())).mean()
    assert panel.y.iloc[i] == pytest.approx(expected, rel=1e-12)
    assert panel.label_end.iloc[i] == prices.index[i+20]
    assert panel.y.iloc[-20:].isna().all()
    assert 100 * np.sqrt(252 * .0001) == pytest.approx(15.8745078664)


def test_ewma_exact_and_shifted_vix():
    prices = invented()
    p = make_panel(prices, CONFIG)
    assert p.ewma.iloc[1] == pytest.approx(p.r.iloc[1] ** 2)
    assert p.ewma.iloc[2] == pytest.approx(.94 * p.ewma.iloc[1] + .06 * p.r.iloc[2] ** 2)
    assert p.vix_variance.iloc[70] == pytest.approx((prices.vix.iloc[69] / 100) ** 2 / 252)
    assert p.downside20.between(0, 1).sum() == len(p) - 20
    weights = np.exp2(-np.arange(59, -1, -1) / 5)
    assert p.signed5.iloc[85] == pytest.approx(np.average(p.r.iloc[26:86], weights=weights) / np.sqrt(p.ewma.iloc[85]))


def test_future_mutation_features_and_admissible_prediction():
    prices = invented()
    changed = prices.copy()
    t = prices.index[415]
    changed.loc[changed.index > t, "spx"] *= 1.15
    changed.loc[changed.index >= t, "vix"] += 15
    old, new = (make_panel(frame, CONFIG) for frame in (prices, changed))
    assert_frame_equal(old.loc[:t, H1 + [VIX, "ewma"]], new.loc[:t, H1 + [VIX, "ewma"]])
    assert old.loc[t, "y"] != new.loc[t, "y"]
    predictions = []
    for frame in (old, new):
        train = frame.loc[frame.common & frame.label_end.lt(t)]
        model, scale = fit_log_model(estimator("ridge", 10, 4), train, H1 + [VIX])
        predictions.append(forecast_log(model, scale, frame.loc[[t]], H1 + [VIX])[0])
    assert predictions[0] == predictions[1] > 0


def test_calendar_gap_does_not_compress():
    prices = invented()
    prices.iloc[200, prices.columns.get_loc("vix")] = np.nan
    p = make_panel(prices, CONFIG)
    assert p.index.equals(prices.index)
    assert not p.common.iloc[201]
    assert p.label_end.iloc[201] == prices.index[221]
    prices.iloc[400, prices.columns.get_loc("spx")] = np.nan
    with pytest.raises(ValueError, match="Missing SPX"):
        make_panel(prices, CONFIG)


def test_read_source_rejects_duplicate_and_unordered(tmp_path):
    bad = tmp_path / "input.csv"
    for pair in (("2024-02-01", "2024-02-01"), ("2024-02-02", "2024-02-01")):
        bad.write_text(f"date,close\n{pair[0]},10\n{pair[1]},11\n")
        with pytest.raises(ValueError, match="duplicate"):
            read_series(bad, "date", "close", "%Y-%m-%d")


def test_annual_purge_fixed_grid_and_validation_end():
    p = make_panel(invented(), CONFIG)
    end = pd.Timestamp("2020-12-31")
    evals = []
    for _, cut, train, ev in annual_folds(p, "2019-01-01", end, 20):
        assert train.label_end.max() < cut <= ev.index.min()
        assert ev.label_end.max() <= end
        evals.extend(ev.index)
    slots = p.loc["2019-01-01":end].index[::20]
    assert set(evals) <= set(slots)
    assert all(p.loc[a, "label_end"] <= b for a, b in zip(evals, evals[1:]))


def test_train_only_scaler_and_smearing():
    p = make_panel(invented(), CONFIG)
    train = p.loc[p.common].iloc[:200]
    model, smearing = fit_log_model(estimator("ridge", 1, 0), train, H1)
    np.testing.assert_allclose(model.steps[0][1].mean_, train[H1].mean())
    target = np.log(train.y / train.ewma)
    assert smearing == pytest.approx(np.exp(target - model.predict(train[H1])).mean())


def test_garch_horizon_and_vectorization():
    fit = GarchFit(.01, .1, .8, .2, 0, 100, True, "fixture")
    sample = np.array([-.3, .1, 0.02])
    result = future_variance_path(fit, sample[0], fit.initial_variance, 20)
    assert result[0] == pytest.approx(.01 + .1 * sample[0] ** 2 + .8 * .2)
    assert result[1] == pytest.approx(.01 + .9 * result[0])
    assert garch_vector(sample, fit, 20)[0] == pytest.approx(result.mean())
    assert garch_vector(np.array([-.3, 10., 10.]), fit, 20)[0] == pytest.approx(result.mean())


def test_qlike_exact_positive_and_multiplier():
    y = np.array([3., 2.])
    f = np.array([2., 2.])
    np.testing.assert_allclose(qlike(y, f), [1.5-np.log(1.5)-1, 0])
    multiplier = fit_multiplier(y, f)
    assert multiplier == pytest.approx(1.25)
    assert qlike(y, multiplier * f).mean() < qlike(y, f).mean()
    with pytest.raises(ValueError, match="positive"):
        qlike(y, np.zeros(2))


def test_real_annual_fit_and_verification_using_separate_functions(monkeypatch):
    import run as entry
    from course_research.evidence import fold_dates, key_proof
    from threadpoolctl import threadpool_limits
    from volatility_ml.pipeline import predict_folds, summarize

    cfg = CONFIG | dict(validation_start="2019-01-01", test_start="2020-01-01", end="2020-12-31",
                        seed=23, ridge_grid=[100], rf_leaf_grid=[50], boost_leaf_grid=[3],
                        bootstrap_block=3, bootstrap_draws=100)
    panel = make_panel(invented(), cfg)
    expected_settings = {"ridge": 100, "rf": 50, "hgb": 3}
    with threadpool_limits(limits=1):
        chosen = entry.historical_selection(cfg, panel, {"selected": expected_settings})
        predictions, fits = predict_folds(cfg, panel, chosen["selected"])
    assert len(fits) == 1
    assert fits[0]["garch"]["converged"]
    assert predictions.main.sum() < len(predictions)
    assert (predictions[["garch", "rf_h1_vix", "hgb_h1_vix", "ridge_h1_vix"]] > 0).all().all()

    # Build a technical receipt for this independent algebraic panel.
    initial = summarize(cfg, predictions, fits)
    paired = entry.paired_diagnostics(predictions.loc[predictions.main], cfg, initial)
    history = chosen | {
        "main": {key: initial[key] for key in ("n_main", "n_daily", "main_metrics")},
        "forecast_design": cfg,
        "paired": {key: value | {"intervals": {"3": value["interval"]}} for key, value in paired.items()},
    }
    receipt = {"keys": key_proof(predictions), "annual_folds": fold_dates(fits)}
    _, principal, keys, audits = entry.historical_plan(panel, cfg, receipt)
    assert principal.equals(predictions.main)
    assert keys == receipt["keys"] and audits == receipt["annual_folds"]
    result = entry.historical_evaluation(panel, cfg, {}, history, receipt, initial, chosen, predictions, fits)
    assert result["verification"]["status"] == "REPRODUCTION_VERIFIEE"
    assert result["verification"]["grille_dense"] == "VERIFIEE"

    monkeypatch.setattr(entry, "summarize", lambda *args: pytest.fail("Score avant le contrôle des lignes"))
    for column, delta, message in (("label_end", pd.Timedelta(days=1), "maturités"),
                                   ("y", 1e-5, "panel courant"), ("ewma", 1e-5, "panel courant")):
        corrupted = predictions.copy()
        corrupted.loc[corrupted.index[0], column] += delta
        with pytest.raises(ValueError, match=message):
            entry.historical_evaluation(panel, cfg, {}, history, receipt, initial, chosen, corrupted, fits)
    wrong_grid = predictions.copy()
    wrong_grid.loc[wrong_grid.index[:2], "main"] = [False, True]
    assert wrong_grid.main.sum() == predictions.main.sum()
    with pytest.raises(ValueError, match="origines et coupures attestées"):
        entry.historical_evaluation(panel, cfg, {}, history, receipt, initial, chosen, wrong_grid, fits)


def test_cli_refuses_calendar_with_same_counts_before_first_fit(monkeypatch):
    import run as entry

    cfg = CONFIG | dict(test_start="2020-01-01", end="2020-12-31")
    prices = invented()
    panel = make_panel(prices, cfg)
    folds, _, keys, audits = entry.historical_plan(panel, cfg, None)
    receipt = {"keys": keys, "annual_folds": audits}
    altered = panel.copy()
    row = folds[0][3].index[0]
    altered.loc[row, "label_end"] += pd.Timedelta(days=1)
    _, _, changed, _ = entry.historical_plan(altered, cfg, None)
    assert (changed["n_main"], changed["n_daily"]) == (keys["n_main"], keys["n_daily"])
    assert changed["main_sha256"] != keys["main_sha256"]

    monkeypatch.setattr(entry, "archived_keys", lambda history: receipt)
    monkeypatch.setattr(entry, "archived_daily", lambda history, keys: None)
    monkeypatch.setattr(entry, "historical_prices", lambda *a, **k: (prices, cfg, {}))
    monkeypatch.setattr(entry, "make_panel", lambda *a: altered)
    monkeypatch.setattr(entry, "historical_selection", lambda *a: pytest.fail("Un ajustement a commencé"))
    with pytest.raises(ValueError, match="attestation historique"):
        entry.reproduction(permission="fixture")


def test_cli_explains_missing_reproduction_permission(monkeypatch, capsys):
    import run as entry

    monkeypatch.setattr(sys, "argv", ["run.py", "--recalculer"])
    with pytest.raises(SystemExit) as stopped:
        entry.main()
    captured = capsys.readouterr()
    assert stopped.value.code == 2
    assert not captured.out
    assert "Fournir le reçu institutionnel" in captured.err
