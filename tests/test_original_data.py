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
