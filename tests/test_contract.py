"""Small references and temporal leakage checks for the course project."""
import json
from pathlib import Path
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


def invented(start="2018-01-02", periods=850):
    dates = pd.bdate_range(start, periods=periods)
    x = np.arange(len(dates))
    returns = .012 * np.sin(.35 * x) + .002 * np.cos(x)
    return pd.DataFrame({"spx": 100 * np.exp(returns.cumsum()), "vix": 19 + 3 * np.sin(x / 8)}, index=dates)


@pytest.fixture(scope="module")
def study_panel():
    """Algebraic fixture with time support for all proposed comparisons."""
    plan = json.loads((Path(__file__).resolve().parents[1] / "results/protocole.json").read_text())["model_studies"]
    cfg = CONFIG | dict(validation_start="2019-01-01", test_start="2022-01-01", end="2025-12-31",
                        seed=23, bootstrap_block=3, bootstrap_draws=100)
    panel = make_panel(invented("2016-12-01", periods=2400), cfg)
    folds = list(annual_folds(panel, cfg["test_start"], cfg["end"], 20, spacing=1))
    main = pd.concat([frame for _, _, _, frame in annual_folds(panel, cfg["test_start"], cfg["end"], 20)])
    proof = pd.concat([
        frame[["y", "ewma", "label_end"]].assign(stress=frame.ewma.gt(train.ewma.quantile(.75)))
        for _, _, train, frame in folds
    ])
    proof["main"] = proof.index.isin(main.index)
    for label in ("garch", "vix_calibrated", "hgb_h1_vix", "rf_h1_vix", "ridge_h1_vix", "ridge_direct_h1_vix"):
        proof[label] = proof["ewma"] * 1.1
    return panel, folds, proof, cfg, plan


def test_har_windows_use_current_and_past_returns_only(study_panel):
    from course_research.model_studies import har_panel

    panel, *_ = study_panel
    panel = panel.copy()
    date = panel.index[230]
    panel.loc[date, "r"] = 0
    enriched, cols = har_panel(panel, [1, 5, 22], 1e-12)
    assert enriched.loc[date, cols[0]] == pytest.approx(np.log(1e-12))
    for n, col in zip((5, 22), cols[1:]):
        assert enriched.loc[date, col] == pytest.approx(np.log(panel.r.loc[:date].tail(n).pow(2).mean()))
    panel.loc[panel.index > date, "r"] += .25
    changed, _ = har_panel(panel, [1, 5, 22], 1e-12)
    assert_frame_equal(enriched.loc[:date, cols], changed.loc[:date, cols])


def test_window_selection_and_qlike_use_the_expected_panels(study_panel):
    from course_research.model_studies import compare_qlike, compare_training_windows
    panel, folds, ref, cfg, plan = study_panel
    windows = compare_training_windows(panel, folds, ref.copy(), cfg, plan)
    assert windows["fenetres_non_admissibles"] == [10]
    assert windows["validation"]["annee"] == 2023
    assert windows["ajustements"] == {"ridge": 3 * len(folds[1:]), "facteur_vix": 3 * len(folds[1:])}
    assert set(windows["scores"]["principale"]) == {
        f"{family}_{label}" for family in ("ridge", "vix") for label in ("croissante", "3", "5")
    }
    assert windows["n_daily"] == int((ref.index.year >= 2024).sum())
    assert windows["supports"]["3"][0]["n_train"] < windows["supports"]["5"][0]["n_train"]
    direct = compare_qlike(folds, ref.copy(), cfg, alpha=100)
    assert direct["n_daily"] == len(ref)
    assert all(row["gradient_max"] <= 1e-6 for row in direct["controles_numeriques"])
    for (_, _, train, _), row in zip(folds, direct["controles_numeriques"], strict=True):
        assert row["penalite_moyenne"] == 100 / len(train)


def test_window_selection_purges_labels_on_and_after_test_boundary(study_panel):
    from course_research.model_studies import compare_training_windows

    panel, folds, reference, cfg, plan = study_panel
    cutoff = next(cut for year, cut, _, _ in folds if year == 2024)
    historical = reference.loc[reference.main & (reference.index.year == 2023)]
    origins = historical.index[-2:]
    first = reference.copy()
    first.loc[origins, "label_end"] = [cutoff, cutoff + pd.Timedelta(days=1)]
    edited = first.copy()
    edited.loc[origins, "y"] *= 1e4
    expected = historical.drop(origins).label_end.lt(cutoff).sum()
    baseline = compare_training_windows(panel, folds, first, cfg, plan)
    challenger = compare_training_windows(panel, folds, edited, cfg, plan)
    assert baseline["validation"] == challenger["validation"]
    assert baseline["validation"]["n"] == expected
    assert baseline["validation"]["premiere_coupure_evaluation"] == cutoff.date().isoformat()
    assert set(origins.strftime("%Y-%m-%d")).issubset(baseline["validation"]["origines_exclues_maturite"])


def test_garch_anchors_check_each_annual_prefix_and_reuse_historical_keys(study_panel, monkeypatch):
    from course_research import model_studies as study

    panel, folds, ref, cfg, plan = study_panel
    fitted_prefixes = []
    returns = panel.r.dropna()
    for_cut = GarchFit(1e-6, .05, .9, 2e-5, 0, 252, True, "double technique")

    def calibrate(training):
        fitted_prefixes.append(training.copy())
        return for_cut

    monkeypatch.setattr(study, "fit_garch", calibrate)
    anchors, audits = study.garch_training_anchors(returns, ref.garch, 2022, 20, 252)
    assert [row["annee"] for row in audits] == [2018, 2019, 2020, 2021]
    for data, audit in zip(fitted_prefixes, audits, strict=True):
        cutoff = pd.Timestamp(audit["coupure"])
        np.testing.assert_array_equal(data, returns.loc[returns.index < cutoff].to_numpy())
    sample_origin = anchors.index[300]
    expected = garch_vector(returns.loc[:sample_origin].to_numpy(), for_cut, 20)[-1]
    assert anchors.at[sample_origin] == expected
    np.testing.assert_array_equal(anchors.loc[ref.index], ref.garch)

    result = study.compare_garch_anchors(panel, folds, ref.copy(), cfg, plan, 100)
    assert len(result["scores"]["principale"]) == 8
    assert result["n_daily"] == len(ref)
    assert all(x["n_ecarte_demarrage"] > 0 for x in result["supports"])
    assert "ridge_garch_prix_moins_ridge_garch_vix" in result["contrastes"]
    assert result["ajustements"] == {"ridge": 5 * len(folds), "garch": 4}
    with pytest.raises(ValueError, match="manquante"):
        broken = ref.drop(ref.index[10])
        study.compare_garch_anchors(panel, folds[1:], broken, cfg, plan, 100)


def test_xgboost_and_har_fit_on_one_common_calendar(study_panel, monkeypatch):
    from course_research import model_studies as study

    pytest.importorskip("xgboost")
    panel, folds, ref, cfg, plan = study_panel
    predictions = ref.copy()
    result = study.compare_xgboost(panel, folds, predictions, cfg, plan)
    assert result["n_daily"] == len(ref)
    assert result["selection"]["max_leaves"] in {3, 7}
    assert len({v["n"] for v in result["selection"]["validation"].values()}) == 1
    assert {"har_prix", "har_vix", "xgb_prix", "xgb_vix"} <= result["scores"]["principale"].keys()

    def forbid_har(*args):
        pytest.fail("Ajustement HAR répété malgré les prévisions attestées.")

    monkeypatch.setattr(study, "forecast_har", forbid_har)
    har = predictions[["har_prix", "har_vix"]]
    with pytest.raises(ValueError, match="clés"):
        study.compare_xgboost(panel, folds, ref.copy(), cfg, plan, har_predictions=har.iloc[1:])
    reused = study.compare_xgboost(panel, folds, ref.copy(), cfg, plan, har_predictions=har)
    assert reused["ajustements"]["har"] == 0
    assert reused["scores"] == result["scores"]


def test_direct_vix_ablation_fits_only_price_variant_and_keeps_references(study_panel, monkeypatch):
    from course_research import model_studies as study

    _, folds, reference, cfg, _ = study_panel
    actual_prediction = study._prediction
    fitted = []

    def trace(model, train, daily, columns, *, hybrid):
        fitted.append((train.index, daily.index, columns, hybrid, model[-1].alpha))
        return actual_prediction(model, train, daily, columns, hybrid=hybrid)

    monkeypatch.setattr(study, "_prediction", trace)
    predictions = reference.copy()
    result = study.compare_direct_vix(folds, predictions, cfg, 100)
    assert result["ajustements"] == {"ridge": len(folds)}
    for (train_keys, eval_keys, columns, hybrid, alpha), (_, _, train, daily) in zip(fitted, folds, strict=True):
        assert train_keys.equals(train.index) and eval_keys.equals(daily.index)
        assert columns == H1 and not hybrid and alpha == 100
    assert_frame_equal(predictions[reference.columns], reference)
    main = predictions.loc[predictions.main]
    expected = (qlike(main.y, main.ridge_direct_h1) - qlike(main.y, main.ridge_direct_h1_vix)).mean()
    assert result["contrastes"]["ridge_direct_h1_moins_ridge_direct_h1_vix"]["gain_principal"] == expected
    assert result["scores"]["principale"]["ridge_direct_h1"]["erreur_signee_prevision_moins_observation"] == (
        main.ridge_direct_h1 - main.y
    ).mean()
    assert sum(group["n"] for group in result["regimes_principale"].values()) == len(main)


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
