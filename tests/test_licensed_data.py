"""Offline checks for the authorised institutional snapshot loader."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from course_research import licensed_data

# Tuesday 4 July 2023 was closed. Monday 3 July was an early-close session.
DATES = ("2023-06-30", "2023-07-03", "2023-07-05", "2023-07-06")
HEADER = "date,spx,vix9d,vix,vix3m,vix6m,vix1y"
ROWS = [
    "2023-06-30,100,15,16,17,18,19",
    "2023-07-03,101,15,16,,18,19",
    "2023-07-05,99,15,16,17,18,19",
    "2023-07-06,102,15,16,17,18,19",
]


def csv_bytes(rows=ROWS, header=HEADER):
    return ("\n".join([header, *rows]) + "\n").encode()


def make_manifest(folder, raw=None, **changes):
    raw = csv_bytes() if raw is None else raw
    specification = {
        "schema_version": 1,
        "scope": "spx_term_structure_educational_ml",
        "permission_reference": "Invented institutional permission, synthetic tests only",
        "source": "Fictitious provider",
        "market_start": DATES[0],
        "market_end": DATES[-1],
        "snapshot_published_at_utc": "2023-07-07T08:30:00Z",
        "file": "approved.csv",
        "sha256": sha256(raw).hexdigest(),
        "url": "https://data.example.org/approved.csv",
        **changes,
    }
    manifest = folder / "manifest.json"
    manifest.write_text(json.dumps(specification))
    return manifest, folder / "approved.csv", raw


def deny_network(*args):
    pytest.fail("No network access expected")


def test_local_input_is_read_exactly_and_keeps_curve_gap(tmp_path, monkeypatch):
    manifest, local, raw = make_manifest(tmp_path)
    local.write_bytes(raw)
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    prices, audit = licensed_data.load_licensed(manifest, DATES[2], acquire=True)
    assert prices.index.strftime("%Y-%m-%d").to_list() == list(DATES[:3])
    assert prices.columns.to_list() == list(licensed_data.COLUMNS)
    assert pd.isna(prices.loc["2023-07-03", "vix3m"])
    assert prices.loc["2023-07-05", "vix3m"] == 17
    assert audit["missing"] == {"spx": 0, "vix9d": 0, "vix": 0, "vix3m": 1, "vix6m": 0, "vix1y": 0}
    assert audit["sessions"] == 3 and audit["market_end"] == DATES[-1]
    assert audit["manifest_sha256"] == sha256(manifest.read_bytes()).hexdigest()
    assert audit["snapshot_published_at_utc"] == "2023-07-07T08:30:00Z"
    assert audit["download_received_at_utc"] is None
    assert not audit["historical_availability_confirmed"]


def test_missing_snapshot_does_not_download_by_default(tmp_path, monkeypatch):
    manifest, local, _ = make_manifest(tmp_path)
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    with pytest.raises(FileNotFoundError, match="Licensed CSV absent"):
        licensed_data.load_licensed(manifest, DATES[-1])
    assert not local.exists()


def test_explicit_download_publishes_only_valid_snapshot(tmp_path, monkeypatch):
    manifest, local, raw = make_manifest(tmp_path)
    fetched = []

    def fixture_download(url):
        fetched.append(url)
        assert not local.exists()
        return raw

    monkeypatch.setattr(licensed_data, "_download", fixture_download)
    _, audit = licensed_data.load_licensed(manifest, DATES[-1], acquire=True)
    assert fetched == ["https://data.example.org/approved.csv"]
    assert local.read_bytes() == raw
    assert audit["download_received_at_utc"].endswith("+00:00")
    assert audit["snapshot_published_at_utc"] == "2023-07-07T08:30:00Z"
    assert audit["download_published"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["approved.csv", "manifest.json"]


@pytest.mark.parametrize(("payload", "message"), [
    (b"Change of bytes", "SHA256 differs"),
    (csv_bytes(header=HEADER + ",unexpected"), "CSV header"),
    (csv_bytes(rows=[ROWS[0], ROWS[2], ROWS[3]]), "every XNYS session"),
    (csv_bytes(rows=[ROWS[0], ROWS[1], ROWS[1], ROWS[3]]), "unique and ascending"),
    (csv_bytes(rows=[ROWS[0], ROWS[2], ROWS[1], ROWS[3]]), "unique and ascending"),
    (csv_bytes(rows=[ROWS[0], ROWS[1], ROWS[2].replace("07-05", "07-04"), ROWS[2], ROWS[3]]), "every XNYS session"),
    (csv_bytes(rows=[ROWS[0], ROWS[1].replace("101,", ","), *ROWS[2:]]), "column spx"),
    (csv_bytes(rows=[ROWS[0], ROWS[1].replace("101,", "-1,"), *ROWS[2:]]), "column spx"),
    (csv_bytes(rows=[ROWS[0], ROWS[1].replace("101,", "inf,"), *ROWS[2:]]), "column spx"),
    (csv_bytes(rows=[ROWS[0], ROWS[1].replace("16,,", "16,NaN,"), *ROWS[2:]]), "column vix3m"),
    (csv_bytes(rows=[ROWS[0], ROWS[1] + ",unexpected", *ROWS[2:]]), "overlong row"),
    (csv_bytes(rows=[ROWS[0], *ROWS[1:3], ROWS[3].replace("07-06", "07-07")]), "declared market range"),
])
def test_bad_download_never_publishes(tmp_path, monkeypatch, payload, message):
    # For the SHA case the payload intentionally differs from the declared file.
    manifest, local, _ = make_manifest(tmp_path, None if message == "SHA256 differs" else payload)
    monkeypatch.setattr(licensed_data, "_download", lambda url: payload)
    with pytest.raises(ValueError, match=message):
        licensed_data.load_licensed(manifest, DATES[-1], acquire=True)
    assert not local.exists()


@pytest.mark.parametrize(("field", "value", "message"), [
    ("scope", "view_only", "permission scope"),
    ("permission_reference", " ", "permission_reference"),
    ("file", "../quote.csv", "simple filename"),
    ("sha256", "abc", "exact lowercase SHA256"),
    ("schema_version", True, "schema version"),
    ("url", "http://data.example.org/raw.csv", "HTTPS"),
    ("url", "https://user:pass@data.example.org/raw.csv", "credentials"),
    ("url", "https://data.example.org/raw.csv?token=example", "query"),
    ("url", "https://fred.stlouisfed.org/graph/fredgraph.csv", "excluded"),
    ("url", "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", "excluded"),
    ("snapshot_published_at_utc", "2023-07-07T08:30:00+02:00", "in UTC"),
    ("snapshot_published_at_utc", "2023-07-03T08:30:00Z", "after the last market date"),
])
def test_invalid_manifest_is_rejected_before_fetch(tmp_path, monkeypatch, field, value, message):
    manifest, local, _ = make_manifest(tmp_path, **{field: value})
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    with pytest.raises(ValueError, match=message):
        licensed_data.load_licensed(manifest, DATES[-1], acquire=True)
    assert not local.exists()


def test_existing_bad_file_never_overwritten(tmp_path, monkeypatch):
    manifest, local, _ = make_manifest(tmp_path)
    local.write_bytes(b"existing")
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    with pytest.raises(ValueError, match="SHA256 differs"):
        licensed_data.load_licensed(manifest, DATES[-1], acquire=True)
    assert local.read_bytes() == b"existing"


def test_cutoff_cannot_silently_exceed_coverage(tmp_path, monkeypatch):
    manifest, _, _ = make_manifest(tmp_path)
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    with pytest.raises(ValueError, match="outside the declared market range"):
        licensed_data.load_licensed(manifest, "2023-07-07", acquire=True)


def test_string_acquisition_switch_cannot_enable_network(tmp_path, monkeypatch):
    manifest, local, _ = make_manifest(tmp_path)
    monkeypatch.setattr(licensed_data, "_download", deny_network)
    with pytest.raises(TypeError, match="acquire must be a boolean"):
        licensed_data.load_licensed(manifest, DATES[-1], acquire="false")
    assert not local.exists()


def test_institutional_redirect_is_rejected():
    with pytest.raises(ValueError, match="URL redirected"):
        licensed_data._NoRedirect().redirect_request(
            None, None, 302, "Found", {}, "https://cdn-api.cboe.com/file.csv"
        )


def test_publish_retains_file_that_appears_during_download(tmp_path, monkeypatch):
    manifest, local, raw = make_manifest(tmp_path)

    def collision(url):
        local.write_bytes(b"competing writer")
        return raw

    monkeypatch.setattr(licensed_data, "_download", collision)
    with pytest.raises(ValueError, match="published concurrently"):
        licensed_data.load_licensed(manifest, DATES[-1], acquire=True)
    assert local.read_bytes() == b"competing writer"
