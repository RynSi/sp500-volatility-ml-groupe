"""Verification-only tests for the original SPX archive entry point."""
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("course_entry", ROOT / "run.py")
entry = module_from_spec(spec)
spec.loader.exec_module(entry)


def test_archive_locks_inputs_and_comparison():
    archive = entry.archived()
    assert archive["input_audit"]["sessions"] == 2512
    assert archive["main"]["n_main"] == 61
    assert set(archive["provenance"]["frozen"]["raw"]) == set(entry.RAW)
    assert archive["main"]["main_metrics"]["ridge_direct_h1_vix"]["QLIKE"] == pytest.approx(.20196073220097396)


def test_different_file_never_becomes_original(tmp_path):
    (tmp_path / "SP500.csv").write_bytes(b"corrupted bytes")
    status = entry.capture_status(tmp_path)
    assert status["status"] == "CAPTURE_ORIGINALE_INDISPONIBLE"
    assert status["details"][0]["different_sha256"] == ["SP500.csv"]


def test_reproduction_stops_before_reading_without_permission(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        pytest.fail("A fit or a download must not be possible without permission")

    monkeypatch.setattr(entry, "load", forbidden)
    monkeypatch.setattr(entry, "_download", forbidden)
    with pytest.raises(ValueError, match="reçu institutionnel"):
        entry.reproduction(tmp_path, acquire=True)


def test_permission_hash_mismatch_rejected(tmp_path):
    fingerprint = deepcopy(entry.archived()["provenance"]["frozen"]["raw"])
    fingerprint["SP500.csv"] = "0" * 64
    p = tmp_path / "receipt.json"
    p.write_text(json.dumps({"scope": entry.SCOPE, "permission_reference": "unit-test only", "sha256": fingerprint}))
    with pytest.raises(ValueError, match="empreintes de la capture attendue"):
        entry._permission(p)


def test_amplitude_study_rejects_a_historical_only_permission(monkeypatch, tmp_path):
    receipt = tmp_path / "receipt.json"
    receipt.write_text(json.dumps({
        "scope": entry.SCOPE,
        "permission_reference": "unit-test only",
        "sha256": entry.archived()["provenance"]["frozen"]["raw"],
    }))
    monkeypatch.setattr(entry, "_verified_panel", lambda *args, **kwargs: pytest.fail("Lecture prématurée"))
    with pytest.raises(ValueError, match="spx_amplitude_shape_educational_ml"):
        entry.amplitude_comparison(tmp_path, permission=receipt)


def test_model_study_rejects_reproduction_only_receipt_before_loading_prices(monkeypatch, tmp_path):
    permission = tmp_path / "receipt.json"
    permission.write_text(json.dumps({
        "scope": entry.SCOPE,
        "permission_reference": "Reçu technique restreint à la reproduction",
        "sha256": entry.archived()["provenance"]["frozen"]["raw"],
    }))
    monkeypatch.setattr(entry, "_verified_prices", lambda *args: pytest.fail("Lecture de marché prématurée"))
    with pytest.raises(ValueError, match="spx_supplementary_educational_ml"):
        entry.model_study("har", tmp_path, permission)


def test_amplitudes_requires_dense_evidence_before_loading(monkeypatch, tmp_path):
    monkeypatch.setattr(entry, "_permission", lambda *args, **kwargs: {})
    monkeypatch.setattr(entry, "archived_daily", lambda *args: None)

    def forbidden(*args, **kwargs):
        pytest.fail("Aucune donnée ne doit être lue en l’absence du témoin dense.")

    monkeypatch.setattr(entry, "_verified_panel", forbidden)
    with pytest.raises(ValueError, match="grille dense"):
        entry.amplitude_comparison(tmp_path, permission="doublure")


def test_amplitudes_connects_main_and_dense_references(monkeypatch, tmp_path):
    from course_research import amplitude_shape as study

    history = entry.archived()
    dense = entry.archived_daily(history, entry.archived_keys(history))
    assert "daily_metrics" not in history["main"]
    monkeypatch.setattr(entry, "_permission", lambda *args, **kwargs: {})
    monkeypatch.setattr(entry, "_verified_panel", lambda *args: ("panel", "configuration", {}))

    def observe(panel, cfg, keys, *, references):
        assert (panel, cfg) == ("panel", "configuration")
        assert references["main_metrics"] == history["main"]["main_metrics"]
        assert references["daily_metrics"] == dense["daily_metrics"]
        assert keys["keys"]["n_daily"] == 1212
        return {"source": "doublure du raccordement"}

    monkeypatch.setattr(study, "compare_amplitude_shape", observe)
    result = entry.amplitude_comparison(tmp_path, permission="doublure")
    assert result["comparison"] == {"source": "doublure du raccordement"}
    assert result["dense_evidence_sha256"] == entry.digest(ROOT / "results/grille_dense_historique.json")


def test_dense_evidence_integrity():
    from course_research.evidence import dense_evidence, validate_dense_evidence

    history = entry.archived()
    keys = entry.archived_keys(history)
    dense = entry.archived_daily(history, keys)
    assert dense["daily_metrics"]["vix_calibrated"]["QLIKE"] == pytest.approx(0.241436, abs=1e-6)
    with pytest.raises(ValueError, match="empreinte"):
        dense_evidence(b"{}", history, keys)
    changed = deepcopy(dense)
    changed["daily_metrics"]["ridge_h1"]["QLIKE"] += 0.1
    with pytest.raises(ValueError, match="contrast"):
        validate_dense_evidence(changed, history, keys)


def test_invalid_configuration_stops_acquisition(monkeypatch, tmp_path):
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/experiment.json").write_text("{}")
    history = entry.archived()
    monkeypatch.setattr(entry, "ROOT", tmp_path)
    monkeypatch.setattr(entry, "capture_status", lambda *args: pytest.fail("Recherche de capture prématurée"))
    monkeypatch.setattr(entry, "_acquire_exact", lambda *args: pytest.fail("Acquisition prématurée"))
    with pytest.raises(ValueError, match="configuration historique"):
        entry._verified_prices(tmp_path / "new", history, acquire=True)


def test_spx_reproduction_resolves_only_forecast_inputs(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    for name in entry.RAW:
        (raw / name).write_bytes(b"fixture de chemin uniquement")
    receipt = tmp_path / "autorisation.json"
    receipt.write_text("{}")
    paths = entry.reproduction_paths(tmp_path, require_economic=False)
    assert paths == {
        "raw": raw, "permission": receipt,
        "forecasts": None, "spy_cash": None, "multi_asset": None,
    }

    cash = tmp_path / "spy_cash_20261205/manifest.json"
    cash.parent.mkdir()
    cash.write_text("{}")
    paths = entry.reproduction_paths(tmp_path, require_economic=False)
    assert paths["spy_cash"] == cash
    assert paths["multi_asset"] is None
    with pytest.raises(FileNotFoundError, match="multi_asset_20261205/manifest.json"):
        entry.reproduction_paths(tmp_path)
    receipt.unlink()
    with pytest.raises(FileNotFoundError, match="autorisation.json"):
        entry.reproduction_paths(tmp_path, require_economic=False)


def test_new_window_capture_uses_own_fingerprint_calendar_and_evidence(monkeypatch, tmp_path):
    import exchange_calendars as xc
    import pandas as pd

    from course_research import model_studies as study

    cfg = {
        "end": "2024-12-31", "test_start": "2022-01-01",
        "horizon": 20, "vix_lag": 1, "ewma_decay": .94,
    }
    plan = json.loads((ROOT / "results/protocole.json").read_text())["model_studies"]
    config = tmp_path / "configs/experiment.json"
    config.parent.mkdir()
    config.write_text(json.dumps(cfg))
    protocol = tmp_path / "results/protocole.json"
    protocol.parent.mkdir()
    protocol.write_text(json.dumps({"model_studies": plan}))
    raw = tmp_path / "raw"
    raw.mkdir()
    calendar = xc.get_calendar("XNYS", start="2021-08-02", end=cfg["end"])
    days = calendar.sessions_in_range("2021-08-02", cfg["end"])
    (raw / "SP500.csv").write_text(
        "observation_date,SP500\n" + "".join(f"{date:%Y-%m-%d},{200 + i}\n" for i, date in enumerate(days))
    )
    (raw / "VIX_History.csv").write_text(
        "DATE,CLOSE\n" + "".join(f"{date:%m/%d/%Y},{14 + i % 11}\n" for i, date in enumerate(days))
    )
    (raw / "VIXCLS_crosscheck.csv").write_text(
        "observation_date,VIXCLS\n" + "".join(f"{date:%Y-%m-%d},{14 + i % 11}\n" for i, date in enumerate(days))
    )
    fingerprints = {name: sha256((raw / name).read_bytes()).hexdigest() for name in entry.RAW}
    permit = tmp_path / "receipt.json"
    permit.write_text(json.dumps({
        "scope": plan["permission_scope"], "permission_reference": "Cas technique inventé",
        "source": "fixture quotidienne XNYS", "sha256": fingerprints,
    }))

    def forbid_archive(*args, **kwargs):
        pytest.fail("La nouvelle capture ne peut dépendre de l’archive précédente.")

    start = int(days.searchsorted(pd.Timestamp(cfg["test_start"])))
    keys = [(days[i], days[i + 20], (i - start) % 20 == 0) for i in range(start, len(days) - 20)]
    serial = [f"{date:%Y-%m-%d},{end:%Y-%m-%d},{int(selected)}\n" for date, end, selected in keys]
    principal = [row for row, (_, _, selected) in zip(serial, keys, strict=True) if selected]
    calls = []

    def observe(panel, folds, predictions, actual_cfg, actual_plan):
        calls.append(True)
        assert actual_cfg == cfg and actual_plan == plan
        assert panel.index.equals(days)
        assert [(d, e, m) for d, e, m in zip(predictions.index, predictions.label_end, predictions.main)] == keys
        assert all(train.label_end.lt(cut).all() for _, cut, train, _ in folds)
        return {"source": "doublure de calcul"}

    monkeypatch.setattr(entry, "ROOT", tmp_path)
    monkeypatch.setattr(entry, "archived", forbid_archive)
    monkeypatch.setattr(study, "compare_training_windows", observe)
    result = entry.window_study_new_capture(raw, permit)
    assert result["mode"] == "ETUDE_FENETRES_NOUVELLE_CAPTURE"
    assert result["source"] == "fixture quotidienne XNYS"
    assert result["capture"]["sha256"] == fingerprints
    assert result["config_sha256"] == sha256(config.read_bytes()).hexdigest()
    assert result["protocole_sha256"] == sha256(protocol.read_bytes()).hexdigest()
    assert result["grilles"] == {
        "n_daily": len(serial), "n_main": len(principal),
        "daily_sha256": sha256("".join(serial).encode("ascii")).hexdigest(),
        "main_sha256": sha256("".join(principal).encode("ascii")).hexdigest(),
    }
    assert result["resultats"] == {"source": "doublure de calcul"}
    (raw / "SP500.csv").write_text("fichier altéré")
    monkeypatch.setattr(entry, "load", lambda *args: pytest.fail("Lecture avant contrôle d’empreinte"))
    with pytest.raises(ValueError, match="empreintes de la capture attendue"):
        entry.window_study_new_capture(raw, permit)
    assert calls == [True]
