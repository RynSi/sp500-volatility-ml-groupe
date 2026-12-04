"""Verify the allocation, calendar and ledger with small algebraic references."""

from copy import deepcopy
from hashlib import sha256
import json

import exchange_calendars as xc
import numpy as np
import pandas as pd
import pytest
from scipy.optimize import minimize

import run
from course_research import multi_asset, multi_asset_input
from course_research.evidence import key_proof
from course_research.portfolio import PRIMARY_BASE, PRIMARY_CHALLENGER


@pytest.mark.parametrize("scale", [1.0, 0.0001])
def test_optimizer_checks_the_interior_and_binding_edges(scale):
    lower = np.array([.30, .20, .05])
    upper = np.array([.70, .60, .20])
    covariance = np.array([[4, -.30, .15], [-.30, 1, .10], [.15, .10, 2]])
    independent = minimize(
        lambda w: w @ covariance @ w, [.60, .30, .10], method="SLSQP",
        jac=lambda w: 2 * covariance @ w, bounds=list(zip(lower, upper)),
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
        options={"ftol": 1e-13},
    )
    assert independent.success
    result = multi_asset.minimum_variance(covariance * scale, lower, upper)
    np.testing.assert_allclose(result, independent.x, atol=1e-7, rtol=0)
    assert result.sum() == pytest.approx(1)
    assert result[0] == pytest.approx(.30)
    interior = multi_asset.minimum_variance(np.diag([1., 1., 3.]), lower, upper)
    np.testing.assert_allclose(interior, [3/7, 3/7, 1/7])
    with pytest.raises(ValueError, match="non définie positive"):
        multi_asset.minimum_variance(np.ones((3, 3)), lower, upper)


def test_opening_and_final_trades_charge_the_same_self_financing_fee():
    dates = pd.bdate_range("2001-01-02", periods=2)
    factors = pd.DataFrame([[2., 1., 1.], [1., 1., 1.]], index=dates)
    weights = {dates[0]: np.array([.60, .30, .10]), dates[1]: np.array([.30, .60, .10])}
    path = multi_asset.execution_path(factors, weights, 5)
    rate = .0005
    wealth_after_first_buy = 1 / (1 + rate)
    first_mark = wealth_after_first_buy * 1.60
    assert path.wealth.iloc[0] == pytest.approx(first_mark)
    assert path.cost.iloc[0] == pytest.approx(rate * wealth_after_first_buy)
    current = np.array([1.2, .30, .10]) * wealth_after_first_buy
    target = weights[dates[1]]
    # The first asset sells and the other two buy on the second opening.
    signs = np.array([-1., 1., 1.])
    only_rebalance_fee = rate * np.dot(signs, first_mark * target - current) / (1 + rate * signs @ target)
    before_sale = first_mark - only_rebalance_fee
    assert path.cost.iloc[-1] == pytest.approx(only_rebalance_fee + rate * before_sale)
    assert path.wealth.iloc[-1] == pytest.approx(before_sale * (1 - rate))
    free = multi_asset.execution_path(factors, weights, 0)
    assert free.wealth.iloc[-1] == pytest.approx(1.60)
    assert free.cost.sum() == 0


def test_prices_and_distributions_keep_the_same_split_basis():
    days = pd.to_datetime(["2026-08-31", "2026-09-01", "2026-09-02"])
    quotes = pd.DataFrame({
        "date": days, "open": [100, 50, 51], "close": [102, 51, 52],
        "divCash": [.60, .2529, 0.], "splitFactor": [1., 2., 1.],
        "adjOpen": [-1, -1, -1],
    })
    issuer = {"ex_date": "2026-09-01", "per_share_usd": .252886}
    out = multi_asset_input.normalize_quotes(quotes.to_csv(index=False).encode(), "BND", days, issuer)
    np.testing.assert_allclose(out.BND_open, [50, 50, 51])
    np.testing.assert_allclose(out.BND_close, [51, 51, 52])
    np.testing.assert_allclose(out.BND_distribution, [.30, .252886, 0.])
    quotes.loc[1, "divCash"] = .9
    with pytest.raises(ValueError, match="registre Vanguard"):
        multi_asset_input.normalize_quotes(quotes.to_csv(index=False).encode(), "BND", days, issuer)


@pytest.fixture
def technical_inputs(tmp_path, monkeypatch):
    cfg_bytes = (run.ROOT / "configs/multi_asset.json").read_bytes()
    cfg = json.loads(cfg_bytes)
    history = {"forecast_design": {"end": "2026-11-30"}}
    calendar = xc.get_calendar("XNYS", start=cfg["first_input"], end=history["forecast_design"]["end"])
    days = calendar.sessions
    first = days.get_loc("2022-01-03")
    last = days.get_loc(cfg["last_input"])
    forecast = pd.DataFrame({
        "label_end": days[first + 20:-2],
        "main": ((np.arange(len(days[first:-22]))) % 20 == 0),
        PRIMARY_BASE: .03**2, PRIMARY_CHALLENGER: .001**2,
    }, index=days[first:-22].rename("origin"))
    assert forecast.main.sum() == 61
    price_dates = days[:last + 1].rename("date")
    index = np.arange(len(price_dates))
    raw = {}
    for j, asset in enumerate(cfg["assets"], start=1):
        closes = 100 + np.sin(index / (3 + j)) * 4 + .02 * index
        raw[asset] = pd.DataFrame({
            "open": closes - .01 * j, "close": closes,
            "divCash": np.where(index % (20 + j) == 0, .05, 0.), "splitFactor": 1.,
        }, index=price_dates)
    raw["BND"].loc[cfg["verified_bnd_distribution"]["ex_date"], "divCash"] = .2529

    def save(frame, name):
        path = tmp_path / name
        frame.to_csv(path)
        return {"source": "cas de test indépendant des marchés", "path": name,
                "sha256": sha256(path.read_bytes()).hexdigest()}
    receipt = {"keys": key_proof(forecast), "source_sha256": {}}
    manifest = {
        "scope": multi_asset_input.SCOPE, "price_contract": multi_asset_input.CONTRACT,
        "config_sha256": sha256(cfg_bytes).hexdigest(),
        "rights": dict.fromkeys(("forecasts", "market_data", "derived_aggregates"), "référence technique"),
        "forecasts": save(forecast, "forecasts.csv"),
        "prices": {asset: save(frame, f"{asset}.csv") for asset, frame in raw.items()},
    }
    receipt["source_sha256"]["predictions_local.csv"] = manifest["forecasts"]["sha256"]
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/multi_asset.json").write_bytes(cfg_bytes)
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "archived", lambda: history)
    monkeypatch.setattr(run, "archived_keys", lambda _: receipt)
    return path, manifest, raw, cfg, save


def test_cli_and_notebook_entry_share_the_complete_path(technical_inputs, monkeypatch, capsys):
    path, _, _, cfg, _ = technical_inputs
    result = run.multi_asset_study(path)
    assert result["comparison"]["decision"]["n_changed"] > 0
    assert result["proofs"]["n_sessions"] == 1476
    assert result["comparison"]["decision"]["first_open"] == "2022-01-05"
    assert result["comparison"]["decision"]["last_open"] == "2026-11-16"
    assert set(result["comparison"]["economic"]["primary"]["annual_bps"]) == set(map(str, range(2022, 2027)))
    assert "private_first_decision" not in result["comparison"]
    example = run.multi_asset_study(path, show_first=True)["comparison"]["private_first_decision"]
    assert sum(example[PRIMARY_BASE]["weights"].values()) == pytest.approx(1)
    monkeypatch.setattr("sys.argv", ["run.py", "--multi-actifs", str(path)])
    assert run.main() == 0
    assert json.loads(capsys.readouterr().out) == result

    history = run.archived()
    forecasts, prices, sessions, _ = multi_asset_input.load_multi_asset_inputs(
        path, (run.ROOT / "configs/multi_asset.json").read_bytes(), history, run.archived_keys(history),
    )
    identical = forecasts.assign(**{PRIMARY_CHALLENGER: forecasts[PRIMARY_BASE]})
    def forbid(*args, **kwargs):
        pytest.fail("Identical decisions must stop before the return ledger.")
    monkeypatch.setattr(multi_asset, "execution_path", forbid)
    equal = multi_asset.compare_allocations(identical, prices, sessions, cfg)
    assert equal["status"] == "MEMES_DECISIONS"
    assert equal["economic"] is None


def test_missing_rights_changed_bytes_and_a_missing_session_are_refused(technical_inputs):
    path, manifest, raw, _, save = technical_inputs
    with pytest.raises(FileNotFoundError, match="Manifeste local introuvable"):
        run.multi_asset_study(path.with_name("absent.json"))
    bad = deepcopy(manifest)
    bad["rights"].pop("market_data")
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="références d’usage"):
        run.multi_asset_study(path)
    bad = deepcopy(manifest)
    bad["prices"]["SPY"]["sha256"] = "0" * 64
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="empreinte"):
        run.multi_asset_study(path)
    bad["prices"]["SPY"] = save(raw["SPY"].drop(raw["SPY"].index[800]), "SPY.csv")
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="dates manquantes"):
        run.multi_asset_study(path)
