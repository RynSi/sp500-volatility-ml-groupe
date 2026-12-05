"""Accounting and complete economic route verified on algebraic fixtures only."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import exchange_calendars as xc
import numpy as np
import pandas as pd
import pytest

from course_research.evidence import key_proof
from course_research.portfolio import FORECASTS, portfolio_comparison, rebalance, simulate
from course_research.portfolio_input import EXECUTION_CONTRACT, SCOPE, load_portfolio_inputs
from course_research.spy_cash_capture import rebuild_spy_cash

ROOT = Path(__file__).resolve().parents[1]


def test_rebuild_cash_capture_keeps_sessions_without_fixing_and_credits_next_distribution():
    quotes = (b"date,open,divCash,splitFactor\n"
              b"2024-01-02,100,0,1\n2024-01-03,99,1,1\n2024-01-04,101,0,1\n")
    series = ["2024-01-02", "2024-01-04"]

    def captured(key, values):
        return json.dumps({"refRates": [
            {"effectiveDate": day, key: value} for day, value in zip(series, values)
        ]}).encode()

    levels, rates = captured("index", [1, 1 + .05 * 2 / 360]), captured("percentRate", [5, 5])
    built, report = rebuild_spy_cash(quotes, levels, rates, series[0], series[-1])
    output = pd.read_csv(BytesIO(built))
    assert output.session.tolist() == ["2024-01-02", "2024-01-03", "2024-01-04"]
    assert output.spy_gross.iloc[0] == 1
    assert output.cash_gross.iloc[0] == pytest.approx(1 + .05 / 360)
    assert output.cash_gross.iloc[:2].prod() == pytest.approx(1 + .05 * 2 / 360)
    assert report["missing_fixing_sessions_bridged"] == 1
    assert pd.isna(output.spy_gross.iloc[-1])
    with pytest.raises(ValueError, match="complètes"):
        rebuild_spy_cash(quotes.replace(b"2024-01-03,99,1,1\n", b""), levels, rates, *series)


def test_exact_buy_and_sell_cost_targets_and_self_financing():
    risky, cash, trade, fee = rebalance(0, 1, .5, .01)
    assert risky + cash == pytest.approx(1 / 1.005)
    assert risky / (risky + cash) == pytest.approx(.5)
    assert fee == pytest.approx(.01 * trade)
    stock, money, trade, fee = rebalance(.6, .4, .3, .01)
    assert stock + money == pytest.approx((1 - .01 * .6) / (1 - .01 * .3))
    assert stock / (stock + money) == pytest.approx(.3)
    assert stock + money + fee == pytest.approx(1)


def test_drift_no_rebalance_and_cost_of_final_liquidation():
    dates = pd.bdate_range("2001-01-03", periods=2)
    returns = pd.DataFrame({"spy_gross": [1.1, .9], "cash_gross": [1.0, 1.0]}, index=dates)
    allocation = pd.Series([.5], index=dates[:1])
    path = simulate(returns, allocation, 0)
    np.testing.assert_allclose(path.wealth, [1.05, .995], atol=1e-14)
    assert path.exposure.iloc[1] == pytest.approx(.55 / 1.05)
    assert path.trades.sum() == 2  # Entry and terminal liquidation, no mid-block trade.
    with_cost = simulate(returns, allocation, .01)
    assert with_cost.wealth.iloc[-1] == pytest.approx((.5 + .5 * 1.1 * .9 * .99) / 1.005)
    assert (1 + with_cost.net_return).prod() == pytest.approx(with_cost.wealth.iloc[-1])


@pytest.fixture
def study_fixture():
    first, end = "2001-01-02", "2001-07-31"
    dates = xc.get_calendar("XNYS", start=first, end=end).sessions_in_range(first, end)
    candidates = dates[20:91]
    forecasts = pd.DataFrame({name: 0.0004 for name in FORECASTS}, index=candidates)
    forecasts["label_end"] = dates[40:111]
    forecasts["main"] = np.arange(len(candidates)) % 20 == 0
    forecasts["stress"] = np.arange(len(candidates)) % 2 == 0
    phase = np.arange(len(dates))
    market = pd.DataFrame({"open_usd": 1 + phase / 1000, "spy_gross": 1 + .02 * np.cos(phase),
                           "cash_gross": 1.0001}, index=dates)
    cfg = json.loads((ROOT / "configs/portfolio.json").read_text())
    cfg["static_calibration_sessions"] = 10
    cfg["bootstrap"]["draws"] = 40
    history = {"input_audit": {"start": first}, "forecast_design": {"end": end}}
    return forecasts, market, dates, cfg, history


def test_common_support_and_zero_gain_for_identical_models(study_fixture):
    forecasts, market, dates, cfg, _ = study_fixture
    result = portfolio_comparison(forecasts, market, dates, cfg)
    assert result["opening"] == dates[22].date().isoformat()
    assert result["liquidation"] == dates[102].date().isoformat()
    assert result["origins"] == 4
    assert result["primary"]["n_sessions"] == 80
    assert result["primary"]["gain_ce_ann"] == 0
    assert result["primary"]["interval_descriptive"] == [0, 0]
    assert all(row["gain_ce_ann"] == 0 for row in result["sensitivity"])
    assert result["metrics"]["buy_hold"]["trades"] == 2
    assert result["metrics"]["constant"]["annual_turnover"] > 0
    assert result["metrics"]["ridge_direct_h1_vix"]["mean_exposure"] < 1

    local = portfolio_comparison(forecasts, market, dates, cfg, show_first=True)
    first = local.pop("private_first_decision")["buy_hold"]
    fee = cfg["primary"]["fee_bps"] / 10_000
    expected_cost = fee / (1 + fee)
    assert first["target_weight"] == 1
    assert first["opening_fee"] == pytest.approx(expected_cost)
    assert first["net_block"] == pytest.approx((1 - expected_cost) * market.spy_gross.iloc[22:42].prod() - 1)
    assert local == result

    with pytest.raises(ValueError, match="cotations ou facteurs"):
        portfolio_comparison(forecasts, market.drop(dates[102]), dates, cfg)
    with pytest.raises(ValueError, match="une origine"):
        portfolio_comparison(forecasts.drop(dates[30]), market, dates, cfg)


def test_manifest_and_complete_cli_service_use_no_refit(study_fixture, monkeypatch, tmp_path, capsys):
    import matplotlib.pyplot as plt
    import run as entry

    signal, market, _, cfg, history = study_fixture
    forecasts = tmp_path / "forecast.csv"
    execution = tmp_path / "execution.csv"
    signal.rename_axis("origin").to_csv(forecasts)
    market.rename_axis("session").to_csv(execution)
    (tmp_path / "configs").mkdir()
    configuration_file = tmp_path / "configs/portfolio.json"
    cfg_bytes = json.dumps(cfg).encode()
    configuration_file.write_bytes(cfg_bytes)

    def specification(path):
        return {"source": "fixture algébrique", "path": path.name, "sha256": sha256(path.read_bytes()).hexdigest()}

    receipt = {"source_sha256": {"predictions_local.csv": specification(forecasts)["sha256"]},
               "keys": key_proof(signal)}
    manifest = {
        "scope": SCOPE,
        "rights": dict.fromkeys(("forecasts", "spy_execution", "cash", "derived_aggregates"), "fixture"),
        "config_sha256": sha256(cfg_bytes).hexdigest(),
        "execution_contract": EXECUTION_CONTRACT,
        "cash_definition": "Facteur algébrique déterministe de test",
        "forecasts": specification(forecasts),
        "execution": specification(execution),
    }
    path = tmp_path / "manifest.json"
    invalid = deepcopy(manifest)
    invalid["rights"].pop("cash")
    path.write_text(json.dumps(invalid))
    with pytest.raises(ValueError, match="droits locaux"):
        load_portfolio_inputs(path, cfg_bytes, history, receipt)
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="configuration"):
        load_portfolio_inputs(path, cfg_bytes + b" ", history, receipt)
    monkeypatch.setattr(entry, "ROOT", tmp_path)
    monkeypatch.setattr(entry, "archived", lambda: history)
    monkeypatch.setattr(entry, "archived_keys", lambda *_: receipt)
    monkeypatch.setattr(entry, "select", lambda *a: pytest.fail("Fit interdit dans le portefeuille"))
    monkeypatch.setattr(entry, "predict_folds", lambda *a: pytest.fail("Prévisions archivées exigées"))
    result = entry.portfolio_study(path)
    assert result["mode"] == "PORTEFEUILLE_EXPLORATOIRE_SPY_CASH"
    assert result["portfolio"]["primary"]["gain_ce_ann"] == 0
    assert "path" not in json.dumps(result)
    monkeypatch.setattr(sys, "argv", ["run.py", "--portefeuille", str(path)])
    assert entry.main() == 0
    cli = json.loads(capsys.readouterr().out)
    assert cli == result

    notebook = json.loads((ROOT / "projet.ipynb").read_text())
    cells = {cell["id"]: cell for cell in notebook["cells"]}
    tables = []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plt, "show", lambda: None)
    namespace = {
        "entrees_economiques": {"spy_cash": path},
        "options_economiques": {"multi_asset": "multi_asset_20261205/manifest.json"},
        "portfolio_study": entry.portfolio_study,
        "AFFICHER_VALEURS_LOCALES": False,
        "dossier": None,
        "comparaison": None,
        "display": tables.append,
        "pd": pd,
        "plt": plt,
        "Path": Path,
        "json": json,
    }
    for cell_id in ("portefeuille-economique", "lecture-portefeuilles-20261205"):
        exec(compile("".join(cells[cell_id]["source"]), f"projet.ipynb:{cell_id}", "exec"), namespace)
    plt.close(namespace["fig"])
    assert cli == namespace["portefeuille_resultat"]
    assert [row[0] for row in namespace["contrastes_ce"]] == ["SPY–cash"]
    metrics = cli["portfolio"]["metrics"]["vix_calibrated"]
    displayed = tables[-1].loc["VIX recalibré"]
    assert displayed["Rendement net cumulé (%)"] == pytest.approx(round(100 * metrics["cumulative"], 3))
    assert displayed["Volatilité annualisée (%)"] == pytest.approx(round(100 * metrics["volatility"], 3))
    assert displayed["Équivalent certain annuel (%)"] == pytest.approx(round(100 * metrics["annual_ce"], 3))
    capsys.readouterr()

    path.unlink()
    with pytest.raises(SystemExit) as stopped:
        entry.main()
    captured = capsys.readouterr()
    assert stopped.value.code == 2
    assert captured.out == ""
    assert "Comparaison économique interrompue" in captured.err
