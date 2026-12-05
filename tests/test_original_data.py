"""Verification-only tests for the original SPX archive entry point."""
from copy import deepcopy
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
    with pytest.raises(ValueError, match="capture d'origine"):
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
