"""Offline workflow contracts: atomic snapshots, notebook scope and small diagnostics."""
from datetime import datetime
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pytest
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


download = load_script("download_data")
notebooks = load_script("check_notebooks")


def test_snapshot_publishes_all_files_and_receipts(tmp_path):
    sources = {"a.csv": ("fixture:a", ("date", "value")),
               "b.csv": ("fixture:b", ("date", "value"))}
    payloads = {"fixture:a": b"\xef\xbb\xbfdate,value\n2020-01-02,1.25\n",
                "fixture:b": b"date,value,other\n2020-01-02,2.50,x\n"}
    out = tmp_path / "capture"

    def read(url):
        assert not out.exists(), "A partial snapshot must never become visible"
        return payloads[url]

    download.publish_snapshot(out, sources=sources, read=read)
    record = json.loads((out / "download.json").read_text())
    assert record["status"] == "complete"
    assert set(p.name for p in out.iterdir()) == {*sources, "download.json"}
    for name, (url, _) in sources.items():
        assert (out / name).read_bytes() == payloads[url]
        receipt = record["files"][name]
        assert receipt["sha256"] == sha256(payloads[url]).hexdigest()
        assert receipt["size_bytes"] == len(payloads[url])
        assert receipt["url"] == url
        assert datetime.fromisoformat(receipt["received_at_utc"]).utcoffset().total_seconds() == 0
    assert not list(tmp_path.glob(".capture-*"))


@pytest.mark.parametrize("bad", [b"<html>Unavailable</html>", b"date,value\n", b"wrong,column\n1,2\n",
                                 b"date,value\n" + b"x" * 10_000_000])
def test_bad_second_file_never_publishes_a_partial_snapshot(tmp_path, bad):
    sources = {"a.csv": ("fixture:a", ("date", "value")),
               "b.csv": ("fixture:b", ("date", "value"))}
    out = tmp_path / "capture"
    with pytest.raises(ValueError):
        download.publish_snapshot(out, sources=sources,
                                  read=lambda url: b"date,value\n2020-01-02,1\n" if url.endswith("a") else bad)
    assert not out.exists()
    assert list(tmp_path.iterdir()) == []


def test_retrieval_error_never_publishes_and_preserves_siblings(tmp_path):
    sibling = tmp_path / "archived"
    sibling.write_text("retain me")
    calls = []

    def read(url):
        calls.append(url)
        if len(calls) == 2:
            raise OSError("offline fixture failure")
        return b"date,value\n2020-01-02,1\n"

    sources = {"a.csv": ("fixture:a", ("date", "value")),
               "b.csv": ("fixture:b", ("date", "value"))}
    with pytest.raises(OSError, match="fixture failure"):
        download.publish_snapshot(tmp_path / "capture", sources=sources, read=read)
    assert sibling.read_text() == "retain me"
    assert list(tmp_path.iterdir()) == [sibling]


def test_existing_destination_is_unchanged_without_fetch(tmp_path):
    out = tmp_path / "capture"
    out.mkdir()
    archived = out / "existing.csv"
    archived.write_bytes(b"original")

    def never_read(_):
        pytest.fail("Existing archives must be rejected before retrieval")

    with pytest.raises(FileExistsError):
        download.publish_snapshot(out, read=never_read)
    assert list(out.iterdir()) == [archived]
    assert archived.read_bytes() == b"original"


def test_shared_notebook_selection_never_includes_model_chapters(tmp_path):
    folder = tmp_path / "notebooks"
    folder.mkdir()
    for name in ("00_shared.ipynb", "01_data.ipynb", "02_models.ipynb", "example.ipynb"):
        (folder / name).write_text("{}")
    assert [p.name for p in notebooks.select_chapters(tmp_path, shared=True)] == ["00_shared.ipynb"]
    assert [p.name for p in notebooks.select_chapters(tmp_path)] == [
        "00_shared.ipynb", "01_data.ipynb", "02_models.ipynb"]
    (folder / "00_shared.ipynb").unlink()
    with pytest.raises(FileNotFoundError, match="00_"):
        notebooks.select_chapters(tmp_path, shared=True)


def test_kernel_transport_is_explicitly_local(tmp_path):
    tcp = notebooks.kernel_options(tmp_path, "chapter", "tcp")
    assert tcp["transport"] == "tcp" and tcp["ip"] == "127.0.0.1"
    ipc = notebooks.kernel_options(tmp_path, "chapter", "ipc")
    assert ipc["transport"] == "ipc" and ipc["ip"] == str(tmp_path / "sock")
    with pytest.raises(ValueError):
        notebooks.kernel_options(tmp_path, "chapter", "remote")


def test_portmanteau_matches_small_manual_reference():
    audit = load_script("audit_scientifique")
    values = np.array([-.7, .2, .8, -.3, 1.1, -.4, .5, -.8])
    centered = values - values.mean()
    rho = [sum(centered[t] * centered[t-k] for t in range(k, len(values))) /
           sum(v*v for v in centered) for k in (1, 2)]
    expected = len(values) * (len(values) + 2) * sum(r*r / (len(values)-k)
                                                 for k, r in enumerate(rho, 1))
    actual = audit.portmanteau(values, lags=2)
    assert actual["n"] == 8 and actual["lags"] == 2
    assert actual["statistic"] == pytest.approx(expected)
    assert actual["p_asymptotic"] == pytest.approx(chi2.sf(expected, 2))
    with pytest.raises(ValueError):
        audit.portmanteau(values[:2], lags=2)


def test_arch_lm_matches_small_independent_regression():
    audit = load_script("audit_scientifique")
    returns = np.array([-.4, .2, .9, -.1, .6, -.8, .3, -.5, .7, -.2])
    squared = (returns - returns.mean()) ** 2
    y = squared[2:]
    design = np.array([[1., squared[t-1], squared[t-2]] for t in range(2, len(returns))])
    beta = np.linalg.solve(design.T @ design, design.T @ y)
    residuals = y - design @ beta
    expected_r2 = 1 - sum(residuals**2) / sum((y-y.mean())**2)
    result = audit.arch_lm(returns, lags=2)
    assert result["n"] == 8 and result["lags"] == 2
    assert result["r_squared"] == pytest.approx(expected_r2)
    assert result["statistic"] == pytest.approx(8 * expected_r2)
    assert result["p_asymptotic"] == pytest.approx(chi2.sf(8 * expected_r2, 2))
