"""Verify documentary fingerprints and archived numerical consistency without any fit."""
import json
from pathlib import Path
import sys
import re
from urllib.parse import unquote

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from volatility_ml.models import qlike
from volatility_ml.pipeline import read_run

cfg, panel, audit, fingerprint = read_run(ROOT)
run = json.loads((ROOT / "results/evaluation.json").read_text())
selected = json.loads((ROOT / "results/selection.json").read_text())
assert fingerprint == run["fingerprint"] == selected["fingerprint"]
assert selected["selected"] == run["model_selection"]
assert audit == run["input_audit"]
rows = pd.read_csv(ROOT / "results/predictions_local.csv", parse_dates=["origin", "label_end"], float_precision="round_trip").set_index("origin")
assert rows.index.is_unique and rows.index.is_monotonic_increasing
assert rows.index.isin(panel.index).all()
np.testing.assert_array_equal(rows.label_end, panel.loc[rows.index, "label_end"])
np.testing.assert_allclose(rows.y, panel.loc[rows.index, "y"], rtol=2e-13, atol=1e-18)
assert len(rows) == run["n_daily"]
main = rows.loc[rows.main]
assert len(main) == run["n_main"]
assert (main.label_end.iloc[:-1].to_numpy() <= main.index[1:].to_numpy()).all()
for year in run["annual_fit_audit"]:
    assert year["max_train_label_end"] < year["fit_cut"]
for name, metric in run["main_metrics"].items():
    assert np.isclose(qlike(main.y, main[name]).mean(), metric["QLIKE"], rtol=1e-11)
gain = qlike(main.y, main.ridge_h1) - qlike(main.y, main.ridge_h1_vix)
assert np.isclose(gain.mean(), run["main_contrasts"]["primary_vix"], rtol=1e-11)
for year, values in run["primary_by_year"].items():
    period = main.index.year == int(year)
    assert period.sum() == values["dates"]
    assert np.isclose(gain[period].mean(), values["primary_vix"], rtol=1e-11)
extension_dir = ROOT / "results/development_extension"
extension = json.loads((extension_dir / "summary.json").read_text())
advanced = pd.read_csv(extension_dir / "paired_local.csv", parse_dates=["origin", "label_end"],
                       float_precision="round_trip")
from volatility_ml.data import digest
assert len(advanced) == extension["n"] == 37 and advanced.origin.is_unique
assert advanced.label_end.max() <= pd.Timestamp("2021-12-31") < main.index[0]
assert extension["fit_count"] == 12 and extension["datum_sha256"] == audit["sha256"]
assert extension["protocol_sha256"] == digest(ROOT / "research/DEVELOPMENT_EXTENSION_PROTOCOL.md")
for file in [ROOT / "scripts/run_development_extension.py", ROOT / "src/course_research/extension.py",
             ROOT / "src/course_research/h13_memory.py"]:
    assert extension["source_sha256"][file.name] == digest(file)
for method in ("v0", "va", "vas", "ewma", "ridge_h1", "garch", "h4_transposed"):
    compare = qlike(advanced.y, advanced[method])
    np.testing.assert_allclose(advanced[f"loss_{method}"], compare, rtol=1e-12)
    assert np.isclose(compare.mean(), extension["mean"][f"loss_{method}"], rtol=1e-12)
for year in extension["fits"]:
    assert year["max_train_end"] < year["fit_cut"]
assert len(list((ROOT / "results/figures").glob("*.png"))) == 7

for name in ("README.md", "research/RESULTS.md", "context/CONTINUATION.md"):
    path = ROOT / name
    for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
        if "://" not in target and not target.startswith("#"):
            assert (path.parent / unquote(target.split("#", 1)[0])).exists(), (name, target)
print(json.dumps({"status": "verified", "data_sessions": audit["sessions"], "primary": len(main),
                  "daily": len(rows), "models": len(run["main_metrics"]), "development_extension": len(advanced), "fits_replayed": 0}))
