"""Generate development-only EDA and figures from the completed local evaluation."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from volatility_ml.data import H1, VIX
from volatility_ml.pipeline import read_run, write_json

FIGURES = ROOT / "results/figures"
FIGURES.mkdir(parents=True, exist_ok=True)
BLUE, TEAL, RED, GRAY = "#285273", "#008477", "#b94c42", "#4b5e66"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11,
                     "axes.labelcolor": "#253743", "text.color": "#253743"})


def save(fig, filename):
    fig.savefig(FIGURES / filename, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


cfg, panel, audit, fingerprint = read_run(ROOT)
dev = panel.loc[panel.label_end.lt(cfg["test_start"]) & panel.common]
r = 100 * dev.r
summary = {"n": len(dev), "first": dev.index.min().date().isoformat(), "last": dev.index.max().date().isoformat(),
           "skew_returns": float(r.skew()), "excess_kurtosis_returns": float(r.kurt()),
           "correlation_log_rv5_rv60": float(dev.log_rv5.corr(dev.log_rv60)),
           "correlation_vix_rv20": float(dev[VIX].corr(dev.log_rv20)),
           "correlation_vix_targetlog": float(dev[VIX].corr(np.log(dev.y))),
           "acf_lag1_r": float(r.autocorr()), "acf_lag1_r2": float(r.pow(2).autocorr()),
           "acf_lag1_abs_r": float(r.abs().autocorr()),
           "acf_lag1_log_rv20": float(dev.log_rv20.autocorr()),
           "average_y_after_neg": float(dev.loc[r < 0, "y"].mean()),
           "average_y_after_pos": float(dev.loc[r >= 0, "y"].mean())}
write_json(ROOT / "results/eda.json", summary)
fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.8), layout="constrained")
axes[0].hist(r, bins=54, color=BLUE, alpha=.9)
axes[0].set(xlabel="Rendement logarithmique quotidien (%)", ylabel="Nombre de séances", title="Distribution des rendements")
lags = [1, 2, 5, 10, 20]
for s, label, color in [(r, "Rendement", GRAY), (r.pow(2), "Carré", TEAL), (r.abs(), "Valeur absolue", RED)]:
    axes[1].plot(lags, [s.autocorr(lag) for lag in lags], "-o", label=label, color=color)
axes[1].axhline(0, color="gray", lw=.8)
axes[1].set(xlabel="Retard (séances)", ylabel="Autocorrélation", title="Persistance des amplitudes")
axes[1].legend(frameon=False, loc="best")
save(fig, "01_eda_distribution_persistance.png")
fig, ax = plt.subplots(figsize=(7, 5.2), layout="constrained")
column_labels = ["RV 5", "RV 20", "RV 60", "Part baissière", "Mémoire signée", "VIX retardé"]
correlation = dev[H1 + [VIX]].corr()
artist = ax.imshow(correlation, cmap="RdBu", vmin=-1, vmax=1)
ax.set_xticks(range(len(column_labels)), column_labels, rotation=35, ha="right")
ax.set_yticks(range(len(column_labels)), column_labels)
for i in range(len(column_labels)):
    for j in range(len(column_labels)):
        v = correlation.iloc[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if abs(v) > .63 else "#20323e")
fig.colorbar(artist, ax=ax, shrink=.84, label="Corrélation de Pearson")
save(fig, "02_eda_redondance.png")
x = json.loads((ROOT / "results/evaluation.json").read_text())
assert fingerprint == x["fingerprint"]
forecast = pd.read_csv(ROOT / "results/predictions_local.csv", parse_dates=["origin"])
main = forecast.loc[forecast.main]
fig, ax = plt.subplots(figsize=(10.2, 3.8), layout="constrained")
ax.plot(main.origin, 100 * np.sqrt(252*main.y), "-o", ms=2.6, lw=1.2, color=GRAY, label="Réalisé")
ax.plot(main.origin, 100 * np.sqrt(252*main.ridge_h1), lw=1.55, color=BLUE, label="Ridge historique")
ax.plot(main.origin, 100 * np.sqrt(252*main.ridge_h1_vix), lw=1.55, color=TEAL, label="Ridge + VIX")
ax.set(ylabel="Volatilité annualisée (%)", xlabel="Origine de la prévision")
ax.legend(ncols=3, frameon=False, loc="upper right")
save(fig, "03_realise_et_previsions.png")
fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.45), layout="constrained", gridspec_kw={"width_ratios":[1.45, 1]})
names = ["EWMA", "Ridge historique", "Ridge + VIX", "VIX recalibré", "Ridge direct + VIX"]
keys = ["ewma", "ridge_h1", "ridge_h1_vix", "vix_calibrated", "ridge_direct_h1_vix"]
values = [x["main_metrics"][key]["QLIKE"] for key in keys]
axes[0].barh(names, values, color=[GRAY, BLUE, TEAL, "#87a2ab", "#87a2ab"])
axes[0].invert_yaxis()
axes[0].set(xlabel="QLIKE moyenne (plus bas = mieux)", xlim=(0, max(values)*1.24))
for i, val in enumerate(values):
    axes[0].text(val+.005,i,f"{val:.3f}",va="center",fontsize=10)
annual = x["primary_by_year"]
axes[1].bar(list(annual), [v["primary_vix"] for v in annual.values()], color=TEAL)
axes[1].axhline(0, color=GRAY, lw=.8)
axes[1].set(ylabel="Gain de QLIKE en ajoutant VIX")
save(fig, "04_comparaison_et_stabilite.png")
print(json.dumps(summary, indent=2))
