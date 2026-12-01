"""One standalone extension. Read no test result and use outcomes ending in 2021."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from course_research.extension import AMPLITUDES, SIGNS, anchored_forecast, attach_h13, h4_equal
from volatility_ml.data import H1, annual_folds, digest, load, make_panel
from volatility_ml.garch import fit_garch
from volatility_ml.models import estimator, fit_log_model, forecast_log, qlike
from volatility_ml.pipeline import garch_vector, write_json

OUT = ROOT / "results/development_extension"
config_path = ROOT / "configs/experiment.json"
proof = ROOT / "research/DEVELOPMENT_EXTENSION_PROTOCOL.md"
cfg = json.loads(config_path.read_text())
end = pd.Timestamp(cfg["test_start"]) - pd.Timedelta(days=1)
assert end == pd.Timestamp("2021-12-31") and proof.is_file()
if OUT.exists():
    raise FileExistsError("This exploratory record already exists")
prices, input_audit = load(ROOT / "data/raw", end.strftime("%Y-%m-%d"))
panel = make_panel(prices, cfg)
enriched = attach_h13(panel)
assert enriched.index.max() <= end
selected = json.loads((ROOT / "results/selection.json").read_text())
assert selected["fingerprint"]["raw"] == input_audit["sha256"]
records, fits = [], []
with threadpool_limits(limits=1):
    for year, cut, train, valid in annual_folds(enriched, cfg["validation_start"], end, cfg["horizon"]):
        extended = AMPLITUDES + SIGNS
        if not np.isfinite(valid[extended]).all().all():
            raise ValueError("H13 warmup insufficient for pre-announced origins")
        train = train.dropna(subset=extended)
        assert train.label_end.max() < cut and valid.label_end.max() <= end
        v0, scale0 = anchored_forecast(train, valid, [])
        va, scalea = anchored_forecast(train, valid, AMPLITUDES)
        vs, scales = anchored_forecast(train, valid, extended)
        ridge, retransformation = fit_log_model(estimator("ridge", selected["selected"]["ridge"], cfg["seed"]), train, H1)
        h1 = forecast_log(ridge, retransformation, valid, H1)
        past = enriched.r.dropna()
        calibration = fit_garch(past.loc[past.index < cut])
        history = past.loc[:valid.index[-1]]
        garch = pd.Series(garch_vector(history.to_numpy(), calibration, cfg["horizon"]), index=history.index).loc[valid.index]
        h4 = h4_equal(valid.ewma, h1, garch)
        batch = pd.DataFrame({"year": year, "label_end": valid.label_end, "y": valid.y, "v0": v0,
                              "va": va, "vas": vs, "ewma": valid.ewma, "ridge_h1": h1,
                              "garch": garch, "h4_transposed": h4}, index=valid.index)
        for col in ("v0", "va", "vas", "ewma", "ridge_h1", "garch", "h4_transposed"):
            batch[f"loss_{col}"] = qlike(batch.y, batch[col])
        records.append(batch)
        fits.append(dict(year=year, fit_cut=cut.date().isoformat(), max_train_end=train.label_end.max().date().isoformat(),
                         training_rows=len(train), evaluation_rows=len(valid), vix_scale=[scale0, scalea, scales],
                         fitted_models=["VA", "VAS", "Ridge H1", "GARCH"]))
results = pd.concat(records)
assert len(results) == 37 and sum(len(f["fitted_models"]) for f in fits) == 12
results["v0_minus_vas"] = results.loss_v0 - results.loss_vas
results["v0_minus_va"] = results.loss_v0 - results.loss_va
results["va_minus_vas"] = results.loss_va - results.loss_vas
columns = results.columns[results.columns.str.startswith("loss_") | results.columns.str.contains("_minus_")]
summary = {
    "scope": "exploratory development only; no 2022–2026 pseudo-test touched",
    "n": len(results), "fit_count": 12, "first": results.index[0].date().isoformat(),
    "last": results.index[-1].date().isoformat(), "max_label_end": results.label_end.max().date().isoformat(),
    "mean": results[columns].mean().to_dict(), "annual": results.groupby("year")[columns].mean().to_dict(orient="index"),
    "fits": fits, "protocol_sha256": digest(proof), "datum_sha256": input_audit["sha256"],
    "source_sha256": {file.name: digest(file) for file in (
        Path(__file__), ROOT / "src/course_research/extension.py", ROOT / "src/course_research/h13_memory.py")},
}
OUT.mkdir(parents=True, exist_ok=False)
results.to_csv(OUT / "paired_local.csv", index_label="origin")
write_json(OUT / "summary.json", summary)
print(json.dumps(summary, indent=2))
