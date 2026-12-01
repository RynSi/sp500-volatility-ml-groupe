"""Post-audit: educational diagnostics, paired uncertainty and corrected H4."""
import json
from pathlib import Path
from platform import python_version, system, machine
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
from scipy import stats
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from course_research.extension import AMPLITUDES, SIGNS, attach_h13, h4_equal
from volatility_ml.data import H1, annual_folds, digest, load, make_panel
from volatility_ml.models import estimator, fit_log_model, forecast_log, qlike
from volatility_ml.pipeline import circular_interval, read_run, write_json

K = 10
MODELS = {
    "GARCH_vs_EWMA": ("ewma", "garch"),
    "VIX_increment": ("ridge_h1", "ridge_h1_vix"),
    "Ridge_direct_vs_VIX_calibrated": ("vix_calibrated", "ridge_direct_h1_vix"),
}


def read_predictions(file):
    return pd.read_csv(file, index_col="origin", parse_dates=["origin", "label_end"],
                       float_precision="round_trip")


def lag_autocorrelation(values, lag):
    centered = np.asarray(values, dtype=float) - np.mean(values)
    return float((centered[lag:] @ centered[:-lag]) / (centered @ centered))


def portmanteau(values, lags=K):
    n = len(values)
    if lags < 1 or n <= lags:
        raise ValueError("Portmanteau needs more observations than lags")
    corr = [lag_autocorrelation(values, lag) for lag in range(1, lags + 1)]
    statistic = n * (n + 2) * sum(v*v / (n-k) for k, v in enumerate(corr, 1))
    return dict(n=n, lags=lags, statistic=statistic, p_asymptotic=float(stats.chi2.sf(statistic,lags)))


def arch_lm(returns, lags=K):
    residuals = np.asarray(returns, dtype=float) - np.mean(returns)
    squares = np.square(residuals)
    windows = np.lib.stride_tricks.sliding_window_view(squares, lags + 1)
    target = windows[:, -1]
    regressors = np.column_stack([np.ones(len(windows)), windows[:, :-1]])
    coefficients = np.linalg.lstsq(regressors, target, rcond=None)[0]
    residual = target - regressors @ coefficients
    r_squared = max(0., 1 - np.dot(residual,residual) / np.sum(np.square(target-target.mean())))
    statistic = len(target) * r_squared
    return dict(n=len(target), lags=lags, statistic=float(statistic), r_squared=float(r_squared),
                p_asymptotic=float(stats.chi2.sf(statistic,lags)))


def losses_and_intervals(main, seed, draws):
    output = {}
    for key, (baseline, challenger) in MODELS.items():
        difference = qlike(main.y, main[baseline]) - qlike(main.y, main[challenger])
        output[key] = dict(baseline=baseline, challenger=challenger, n=len(main),
            mean=float(difference.mean()), median=float(np.median(difference)),
            positive=int((difference>0).sum()), negative=int((difference<0).sum()),
            yearly={str(y):float(difference[main.index.year==y].mean()) for y in sorted(main.index.year.unique())},
            intervals={str(l):circular_interval(difference,l,draws,seed) for l in (2,3,6)})
    return output


def revised_h4(cfg, past, old):
    end = pd.Timestamp(cfg["test_start"]) - pd.Timedelta(days=1)
    enriched = attach_h13(past)
    revised, timeline = [], []
    for year, cut, train, valid in annual_folds(enriched, cfg["validation_start"], end, cfg["horizon"]):
        train = train.dropna(subset=AMPLITUDES + SIGNS)
        saved = old.loc[old.year == year]
        if not saved.index.equals(valid.index) or train.label_end.max() >= cut:
            raise ValueError("H4 common-origin or maturity check failed")
        np.testing.assert_array_equal(saved.label_end, valid.label_end)
        np.testing.assert_allclose(saved.y, valid.y, rtol=2e-13)
        np.testing.assert_allclose(saved.ewma, valid.ewma, rtol=2e-13)
        # Match the H3 objective on mean squared error, one unit of regularization.
        # sklearn penalizes the sum instead. An n-row fit therefore uses alpha=n.
        ridge, level = fit_log_model(estimator("ridge", len(train), cfg["seed"]), train, H1)
        forecast = forecast_log(ridge, level, valid, H1)
        combo = h4_equal(saved.ewma, forecast, saved.garch)
        losses = pd.DataFrame({"ridge_fixed":qlike(saved.y,forecast), "h4_fixed":qlike(saved.y,combo),
                               "h4_old":saved.loss_h4_transposed, "garch":saved.loss_garch},index=valid.index)
        revised.append(losses)
        timeline.append({"year":year, "n_train":len(train), "alpha_sum_objective":len(train),
                         "cut":cut.date().isoformat(),"maturity":train.label_end.max().date().isoformat()})
    losses = pd.concat(revised)
    if not losses.index.equals(old.index):
        raise ValueError("Corrected H4 origins differ")
    return {"n":len(losses), "fits":len(timeline), "mean":losses.mean().to_dict(),
            "annual":losses.groupby(losses.index.year).mean().to_dict(orient="index"),"fit_contracts":timeline}


def main():
    cfg, panel, audit, fingerprint = read_run(ROOT)
    selection_path = ROOT / "results/selection.json"
    evaluation_path = ROOT / "results/evaluation.json"
    selection = json.loads(selection_path.read_text())
    evaluation = json.loads(evaluation_path.read_text())
    if not selection["fingerprint"] == evaluation["fingerprint"] == fingerprint:
        raise ValueError("Study sources or configuration differ from the frozen evaluation")
    observed = read_predictions(ROOT / "results/predictions_local.csv")
    archived = observed.loc[observed.main]
    if len(archived) != evaluation["n_main"] or not archived.index.is_unique:
        raise ValueError("Paired archived forecasts do not match")
    end = pd.Timestamp(cfg["test_start"]) - pd.Timedelta(days=1)
    development = panel.loc[panel.common & panel.label_end.le(end)]
    returns = development.r.to_numpy()
    print("Diagnostics on development; H4 correction uses three Ridge fits only.")
    prior_prices, _ = load(ROOT / "data/raw", end.strftime("%Y-%m-%d"))
    past = make_panel(prior_prices,cfg)
    old = read_predictions(ROOT / "results/development_extension/paired_local.csv")
    with threadpool_limits(limits=1):
        output = {
            "development": {
                "n":len(development),"first":development.index[0].date().isoformat(),
                "last":development.index[-1].date().isoformat(),"max_label_end":development.label_end.max().date().isoformat(),
                "lb_returns":portmanteau(returns),"lb_squares":portmanteau(returns**2),
                "arch_lm":arch_lm(returns), "skew":float(stats.skew(returns, bias=False)),
                "excess_kurtosis":float(stats.kurtosis(returns, bias=False)),
                "feature_scan":{col:float(development[col].corr(np.log(development.y))) for col in
                    [*H1, "log_vix_lag1"]},
            },
            "paired":losses_and_intervals(archived,cfg["seed"],cfg["bootstrap_draws"]),
            "h4_corrected":revised_h4(cfg,past,old),
            "inputs": {"frozen":fingerprint,"selection":digest(selection_path),"evaluation":digest(evaluation_path),
                       "extension_summary":digest(ROOT/"results/development_extension/summary.json"),
                       "audit_protocol":digest(ROOT/"research/EXAMEN_PREDEPOT.md"), "audit_runner":digest(Path(__file__))},
            "environment": {"python":python_version(),"system":system(),"arch":machine(),
                            "runtime":{n:version(n) for n in ("numpy","pandas","scipy","scikit-learn","exchange-calendars")}},
        }
    write_json(ROOT/"results/audit_scientifique.json",output)
    print(json.dumps({key:output[key] for key in ("development","paired","h4_corrected")},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
