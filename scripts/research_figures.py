"""Model diagnostics and the H13 transfer from local, completed records."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/figures"
PURPLE, TEAL, ORANGE, DARK, GRAY = "#604982", "#008477", "#ac4528", "#203541", "#526773"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "font.size": 11, "text.color": DARK, "axes.labelcolor": DARK})


def save(fig, target):
    fig.savefig(OUT / target, facecolor="white", dpi=180, bbox_inches="tight")
    plt.close(fig)


x = json.loads((ROOT / "results/evaluation.json").read_text())
aux = json.loads((ROOT / "results/development_extension/summary.json").read_text())
predictions = pd.read_csv(ROOT / "results/predictions_local.csv", parse_dates=["origin"], float_precision="round_trip")
main = predictions.loc[predictions.main].copy()
core_models = {"EWMA brute": "ewma", "GARCH(1,1)": "garch", "Ridge historique": "ridge_h1",
               "Ridge direct + VIX": "ridge_direct_h1_vix", "Forêt + VIX": "rf_h1_vix",
               "VIX recalibré": "vix_calibrated", "Boosting + VIX": "hgb_h1_vix"}
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.1), layout="constrained")
rows = []
for title, key in core_models.items():
    record = x["main_metrics"][key]
    rows.append((title, record["QLIKE"], record["ann_MAE_pp"]))
for ax, idx, label in [(axes[0], 1, "QLIKE moyenne"), (axes[1], 2, "Erreur absolue (points de vol. ann.)")]:
    items = sorted(rows, key=lambda row: row[idx])
    vals = [row[idx] for row in items]
    colors = [TEAL if row[0] == "GARCH(1,1)" else PURPLE if row[0] == "EWMA brute" else "#658898" for row in items]
    ax.barh([row[0] for row in items], vals, color=colors)
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals)*1.25)
    for i, val in enumerate(vals):
        ax.text(val+max(vals)*.026,i,f"{val:.3f}" if idx==1 else f"{val:.2f}",va="center",fontsize=10)
    ax.set_xlabel(label + " · plus bas = mieux")
save(fig, "05_diapo_deux_metriques.png")

fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.0), layout="constrained")
days = np.arange(252)
for half_life, color in [(5, TEAL), (60, PURPLE)]:
    weights = np.exp2(-days / half_life)
    axes[0].plot(days, np.cumsum(weights / weights.sum()), color=color, lw=2, label=f"Demi-vie {half_life}")
axes[0].set(xlabel="Nombre de retards inclus (0 = séance courante)", ylabel="Poids cumulé",
            title="H13 : quel passé pèse dans la mémoire ?")
axes[0].legend(frameon=False)
yearly = pd.DataFrame(aux["annual"]).T
labels = list(yearly.index)
places = np.arange(len(labels))
for col, text, shift, color in [("v0_minus_va", "Amplitudes", -.16, TEAL), ("va_minus_vas", "Signes après amplitudes", .16, PURPLE)]:
    axes[1].bar(places+shift, yearly[col], width=.30, color=color, label=text)
axes[1].set_xticks(places, labels)
axes[1].axhline(0, lw=1, color=GRAY)
axes[1].set(ylabel="Diminution de QLIKE", title="Développement : ablations après ancre VIX")
axes[1].legend(frameon=False, loc="best")
save(fig, "06_memoires_et_ablation_developpement.png")

model_data = pd.DataFrame([f["garch"] | {"year": f["year"]} for f in x["annual_fit_audit"]])
fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.9), layout="constrained")
# Illustrative impulse using archived coefficients for the first pseudo-test year.
fit = model_data.iloc[0]
target = fit.omega / (1 - fit.alpha - fit.beta)
horizon = np.arange(1,21)
# Keep the two curves at the same initial level to isolate the assumed evolution.
initial = 3 * target
garch_path = target + (initial - target) * (fit.alpha + fit.beta) ** (horizon-1)
axes[0].plot(horizon, np.repeat(initial / target,20), label="EWMA", color=PURPLE, lw=2)
axes[0].plot(horizon, garch_path / target, label="GARCH", color=TEAL, lw=2)
axes[0].axhline(1, color=GRAY, lw=1, ls="--")
axes[0].set(xlabel="Horizon, en séances", ylabel="Variance / niveau long GARCH",
            title="Scénario illustratif à premier pas égal")
axes[0].legend(frameon=False)
for col, label, color in [("y","Réalisation",GRAY),("ewma","EWMA",PURPLE),("garch","GARCH",TEAL)]:
    axes[1].plot(main.origin, 100*np.sqrt(252*main[col]), color=color, lw=1.5, label=label)
axes[1].set(ylabel="Volatilité annualisée (%)", title="Prévisions et réalisations, test historique")
axes[1].legend(frameon=False)
save(fig, "07_ewma_garch_horizon_et_test.png")
