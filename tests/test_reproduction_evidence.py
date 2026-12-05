"""Contract checks based on archived evidence, without loading prices or training."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import exchange_calendars as xc
import pandas as pd
import pytest

from course_research.evidence import check_reproduction, explain_origin, key_proof, stability
from course_research.reporting import PAIRED_MODELS

ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("course_entry_evidence", ROOT / "run.py")
entry = module_from_spec(spec)
spec.loader.exec_module(entry)


def test_complete_route_stops_before_portfolios_on_missing_inputs_or_forecast_proof(tmp_path, monkeypatch):
    from course_research import spy_cash_capture

    with pytest.raises(FileNotFoundError, match=r"raw/SP500.csv"):
        entry.complete_reproduction(tmp_path)

    paths = dict(raw=tmp_path, permission=tmp_path / "receipt", forecasts=tmp_path / "forecasts",
                 spy_cash=tmp_path / "cash", multi_asset=tmp_path / "multi")
    monkeypatch.setattr(entry, "reproduction_paths", lambda _: paths)
    monkeypatch.setattr(spy_cash_capture, "verify_original_cash_capture", lambda *args: {})

    def forbid(_):
        pytest.fail("Aucune étude de portefeuille ne doit commencer sans preuve des prévisions.")

    monkeypatch.setattr(entry, "risk_budget_study", forbid)
    monkeypatch.setattr(entry, "reproduction", lambda *args, **kwargs: {"verification": {
        "status": "REPRODUCTION_VERIFIEE", "grille_dense": "VERIFIEE", "previsions_csv_octets_identiques": False,
    }})
    with pytest.raises(ValueError, match="octets des prévisions"):
        entry.complete_reproduction(tmp_path)


@pytest.fixture
def historical_control():
    history = entry.archived()
    evidence = entry.archived_keys(history)
    selection = {name: deepcopy(history[name]) for name in ("selected", "validation")}
    summary = deepcopy(history["main"]) | {"annual_fit_audit": deepcopy(evidence["annual_folds"])}
    comparisons = {}
    for key in PAIRED_MODELS:
        original = history["paired"][key]
        comparisons[key] = {k: original[k] for k in ("mean", "n", "positive", "negative", "yearly")}
        comparisons[key]["interval"] = original["intervals"]["3"]
    return history, evidence, selection, summary, evidence["keys"].copy(), comparisons


def test_reproduction_match_requires_attested_keys_and_all_aggregates(historical_control):
    history, evidence, *observed = historical_control
    assert check_reproduction(history, evidence, *observed)["status"] == "REPRODUCTION_VERIFIEE"
    assert check_reproduction(history, None, *observed)["status"] == "CALCUL_TERMINE_CLES_NON_ATTESTEES"


def test_missing_or_unexpected_pairs_prevent_verified_reproduction(historical_control):
    history, evidence, selection, summary, keys, pairs = historical_control
    for supplied, expected_differences in (
        ({}, [f"appariement.{key}" for key in PAIRED_MODELS]),
        ({k: v for k, v in pairs.items() if k != "GARCH_vs_EWMA"}, ["appariement.GARCH_vs_EWMA"]),
        (pairs | {"inconnu": {}}, ["appariement.inconnu"]),
    ):
        report = check_reproduction(history, evidence, selection, summary, keys, supplied)
        assert report["status"] == "CALCUL_TERMINE_ECART_ARCHIVE"
        assert report["differences"] == expected_differences


def test_empty_key_receipt_cannot_attest_reproduction(historical_control):
    history, _, *observed = historical_control
    report = check_reproduction(history, {}, *observed)
    assert report["status"] == "CALCUL_TERMINE_ECART_ARCHIVE"
    assert report["differences"] == ["cles_ordonnees", "coupures_et_maturites_annuelles"]


def test_reproduction_detects_drift_despite_same_sample_size(historical_control):
    history, evidence, selection, summary, keys, pairs = historical_control
    summary["main_metrics"]["ridge_h1"]["QLIKE"] += 1e-5
    summary["annual_fit_audit"][0]["max_train_label_end"] = summary["annual_fit_audit"][0]["fit_cut"]
    keys["main_sha256"] = "0" * 64
    report = check_reproduction(history, evidence, selection, summary, keys, pairs)
    assert report["status"] == "CALCUL_TERMINE_ECART_ARCHIVE"
    assert report["differences"] == [
        "evaluation.main_metrics.ridge_h1.QLIKE",
        "maturite_train", "cles_ordonnees", "coupures_et_maturites_annuelles",
    ]


def test_rounding_tolerance_does_not_cover_directional_or_scale_changes(historical_control):
    history, evidence, selection, summary, keys, pairs = historical_control
    summary["main_metrics"]["ridge_h1"]["MAE"] += 1e-14
    assert check_reproduction(history, evidence, selection, summary, keys, pairs)["differences"] == []
    summary["main_metrics"]["ridge_h1"]["MAE"] += 1e-10
    pairs["VIX_increment"]["positive"] -= 1
    assert check_reproduction(history, evidence, selection, summary, keys, pairs)["differences"] == [
        "evaluation.main_metrics.ridge_h1.MAE", "appariement.VIX_increment.positive",
    ]


def test_missing_or_unlinked_evidence_is_never_certified(tmp_path, monkeypatch):
    hist = entry.archived()
    source = ROOT / "results"
    (tmp_path / "results").mkdir()
    monkeypatch.setattr(entry, "ROOT", tmp_path)
    assert entry.archived_keys(hist) is None
    receipt = source / "reproduction_historique.json"
    (tmp_path / "results" / receipt.name).write_bytes(receipt.read_bytes())
    proof = json.loads((source / "cles_historiques.json").read_text())
    proof["source_sha256"]["predictions_local.csv"] = "0" * 64
    (tmp_path / "results/cles_historiques.json").write_text(json.dumps(proof))
    with pytest.raises(ValueError, match="rattachées"):
        entry.archived_keys(hist)


def test_date_keys_distinguish_changed_maturity_and_match_readable_example(historical_control):
    history, evidence, *_ = historical_control
    cfg = history["forecast_design"]
    span = history["input_audit"]
    calendar = xc.get_calendar("XNYS", start=span["start"], end=span["end"]).sessions_in_range(
        span["start"], span["end"],
    )
    base = evidence["exemple_calendrier"]
    origin, maturity = base["origin"], base["cible_fin"]
    assert explain_origin(calendar, origin, maturity, evidence["annual_folds"][0], cfg) == base
    keys = pd.DataFrame({"label_end": pd.to_datetime([maturity]), "main": [True]},
                        index=pd.to_datetime([origin]))
    shifted = keys.assign(label_end=keys.label_end + pd.Timedelta(days=1))
    assert key_proof(keys)["n_main"] == key_proof(shifted)["n_main"] == 1
    assert key_proof(keys)["main_sha256"] != key_proof(shifted)["main_sha256"]
    with pytest.raises(ValueError, match="maturité"):
        explain_origin(calendar, origin, shifted.label_end.iloc[0], evidence["annual_folds"][0], cfg)


def test_stability_uses_archive_date_counts_and_removes_all_years(historical_control):
    history = historical_control[0]
    table = stability(history["main"], history["paired"]["Ridge_direct_vs_VIX_calibrated"]["yearly"])
    assert table["full"]["n"] == 61
    assert [row["annee"] for row in table["without_year"]] == ["2022", "2023", "2024", "2025", "2026"]
    assert all(row["vix"] > 0 for row in table["without_year"])
    assert table["full"]["signed"] == pytest.approx(history["main"]["main_contrasts"]["signed_on_downside"])
    without_2025 = table["without_year"][3]
    assert without_2025["n"] == 48
    assert without_2025["signed"] == pytest.approx(-0.0028628909211273154)
    assert without_2025["direct"] < 0
