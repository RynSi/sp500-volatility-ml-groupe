"""Verify the SPX budget mapping on hand-calculable values and shifted dates."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from course_research.portfolio import FORECASTS
from course_research.risk_budget import compare_risk_budget, risk_budget_from_archive


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def dated_budget():
    sessions = pd.bdate_range("2001-01-02", periods=66)
    forecast = pd.DataFrame({name: 0.20**2 / 252 for name in FORECASTS}, index=sessions[:45])
    forecast["ridge_direct_h1_vix"] = 0.08**2 / 252
    forecast["main"] = forecast.index.isin(sessions[[0, 20, 40]])
    forecast["label_end"] = sessions[20:65]
    forecast["y"] = 0.99**2 / 252
    forecast.loc[sessions[[2, 22, 42]], "y"] = np.array([0.20, 0.30, 0.10])**2 / 252
    rule = json.loads((ROOT / "configs/portfolio.json").read_text())
    inference = {"bootstrap_block": 3, "bootstrap_draws": 30, "seed": 1}
    return forecast, sessions, rule, inference


def test_budget_uses_delayed_labels_and_caps_the_weight(dated_budget):
    results = compare_risk_budget(*dated_budget)
    reference = results["metrics"]["vix_calibrated"]
    direct = results["metrics"]["ridge_direct_h1_vix"]
    assert results["n"] == 3
    assert results["first_risk_start_close"] == "2001-01-04"
    assert reference["weight_mean"] == .5
    assert reference["mae_pp"] == pytest.approx((0 + 5 + 5) / 3)
    assert reference["rms_amplitude_pp"] == pytest.approx(np.sqrt((100 + 225 + 25) / 3))
    assert direct["weight_mean"] == 1
    assert direct["at_cap"] == 3
    assert direct["mae_pp"] == pytest.approx((10 + 20 + 0) / 3)
    assert results["primary"]["mean_gain_pp"] == pytest.approx((0 - 10 + 5 - 20 + 5 - 0) / 3)


def test_budget_rejects_a_gap_or_shifted_end_in_delayed_window(dated_budget):
    forecasts, sessions, rule, inference = dated_budget
    with pytest.raises(ValueError, match="fenêtres décalées"):
        compare_risk_budget(forecasts.drop(sessions[22]), sessions, rule, inference)
    forecasts.loc[sessions[22], "label_end"] = sessions[43]
    with pytest.raises(ValueError, match="fin de Y20 décalée"):
        compare_risk_budget(forecasts, sessions, rule, inference)


def test_forecast_fingerprint_is_checked_before_parsing(tmp_path):
    source = tmp_path / "predictions_local.csv"
    source.write_text("arbitrary")
    receipt = {"source_sha256": {source.name: "0" * 64}}
    with pytest.raises(ValueError, match="empreinte"):
        risk_budget_from_archive(source, {}, receipt, b"")


def test_published_budget_has_matching_proofs_and_consistent_gain():
    import run as entry
    from course_research.evidence import validate_budget_evidence

    history = entry.archived()
    receipt = entry.archived_keys(history)
    genuine = entry.archived_risk_budget(history, receipt)
    assert genuine["risk_budget"]["n"] == 61
    assert entry.archived_risk_budget(history, None) is None

    corrupt = deepcopy(genuine)
    corrupt["risk_budget"]["primary"]["mean_gain_pp"] += .001
    config = ROOT / "configs/portfolio.json"
    with pytest.raises(ValueError, match="Contraste principal"):
        validate_budget_evidence(corrupt, history, receipt, entry.digest(config), 10)
    with pytest.raises(ValueError, match="archive attestée"):
        validate_budget_evidence(genuine, history, receipt, "0" * 64, 10)
