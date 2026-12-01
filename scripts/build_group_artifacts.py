"""Publish original figures and aggregate evidence from the audited course study."""
import argparse
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
DATA = ROOT / "docs" / "resultats_groupe.json"
NAVY, TEAL, ORANGE, GRAY = "#162a3d", "#007669", "#ac4921", "#526779"
NAMES = {
    "rv20": "RV20", "ewma": "EWMA", "ewma_calibrated": "EWMA recalibrée",
    "garch": "GARCH(1,1)", "vix_raw": "VIX converti", "vix_calibrated": "VIX recalibré",
    "ridge_h0": "Ridge H0 hybride", "ridge_h0_vix": "Ridge H0 + VIX",
    "ridge_no_signed": "H1 sans signe, sans VIX", "ridge_h1": "Ridge H1 hybride",
    "ridge_h1_vix": "Ridge H1 + VIX hybride", "ridge_direct_h1_vix": "Ridge H1 + VIX direct",
    "ols_h1_vix": "OLS H1 + VIX", "rf_h1_vix": "Forêt H1 + VIX", "hgb_h1_vix": "Boosting H1 + VIX",
}
FEATURES = {
    "log_rv5": "Amplitude 5 j", "log_rv20": "Amplitude 20 j", "log_rv60": "Amplitude 60 j",
    "downside20": "Part négative 20 j", "signed5": "Mouvement signé 5 j",
    "log_vix_lag1": "VIX retardé",
}
CONTRASTS = {
    "GARCH_vs_EWMA": "EWMA − GARCH", "VIX_increment": "H1 − (H1 + VIX)",
    "Ridge_direct_vs_VIX_calibrated": "VIX recal. − Ridge direct",
}
DEV = "Développement · 1 200 origines quotidiennes, labels mûrs fin 2021"
TEST = "Pseudo-test 2022–2026 · 61 origines espacées · archives du cours"


def read(path):
    return json.loads((ROOT / path).read_text())


def export_aggregates():
    # The audited hashes are checked before any extraction from the local panel.
    sys.path.insert(0, str(ROOT / "src"))
    from audit_scientifique import lag_autocorrelation
    from volatility_ml.data import digest
    from volatility_ml.pipeline import read_run

    cfg, panel, input_audit, fingerprint = read_run(ROOT)
    evidence = read("results/audit_scientifique.json")
    evaluation = read("results/evaluation.json")
    selection = read("results/selection.json")
    extension = read("results/development_extension/summary.json")
    if not fingerprint == evidence["inputs"]["frozen"] == evaluation["fingerprint"] == selection["fingerprint"]:
        raise ValueError("Source fingerprints differ from archived evaluation")
    for key, path in (("selection", "results/selection.json"), ("evaluation", "results/evaluation.json"),
                      ("extension_summary", "results/development_extension/summary.json")):
        if digest(ROOT / path) != evidence["inputs"][key]:
            raise ValueError(f"{key} differs from audited archive")
    end = f"{int(cfg['test_start'][:4]) - 1}-12-31"
    dev = panel.loc[panel.common & panel.label_end.le(end)]
    if len(dev) != evidence["development"]["n"]:
        raise ValueError("Development sample changed")
    r = dev.r.to_numpy()
    z = (r - r.mean()) / r.std(ddof=1)
    counts, edges = np.histogram(z, bins=np.linspace(-8, 8, 49))
    probabilities = np.linspace(0.01, 0.99, 49)
    export = {
        "provenance": {**evidence["inputs"], "audit_results": digest(ROOT / "results/audit_scientifique.json")},
        "runtime_audit": evidence["environment"],
        "input_audit": input_audit,
        "forecast_design": cfg,
        "main": {k: evaluation[k] for k in ("n_main", "n_daily", "main_start", "main_end",
                                            "main_metrics", "main_contrasts", "primary_by_year", "primary_by_regime")},
        "validation": selection["validation"],
        "selected": selection["selected"],
        "development": {**evidence["development"], "distribution": {
            "histogram_counts": counts.tolist(), "bounds": edges.tolist(),
            "omitted_from_histogram": int(len(z) - counts.sum()),
            "normal_quantiles": stats.norm.ppf(probabilities).tolist(),
            "observed_quantiles": np.quantile(z, probabilities).tolist(),
        }, "autocorrelation": {
            "return": [lag_autocorrelation(r, k) for k in range(1, 21)],
            "squared": [lag_autocorrelation(r ** 2, k) for k in range(1, 21)]},
            "spearman": {col: float(dev[col].corr(np.log(dev.y), method="spearman")) for col in FEATURES}},
        "paired": evidence["paired"],
        "h4_corrected": evidence["h4_corrected"],
        "h13_extension": {k: extension[k] for k in ("n", "first", "last", "max_label_end", "fit_count", "mean", "annual")},
    }
    # The input audit has only aggregate sample counts/dates, including the official VIX cross-check.
    DATA.write_text(json.dumps(export, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    return export


def plot(title, scope, size=(8.8, 4.65), columns=1):
    fig, axes = plt.subplots(1, columns, figsize=size, layout="constrained")
    fig.suptitle(title, x=0.02, ha="left", fontsize=17, fontweight="bold", color=NAVY)
    fig.supxlabel(scope, x=0.02, ha="left", fontsize=9, color=GRAY)
    return fig, axes


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.16)
    plt.close(fig)


def development_plots(dev):
    dist = dev["distribution"]
    fig, (a, b) = plot("Les chocs importants dépassent le repère gaussien", DEV, (8.8, 3.8), 2)
    edges = np.array(dist["bounds"])
    a.bar(edges[:-1], dist["histogram_counts"], width=np.diff(edges), align="edge", color=TEAL)
    a.set(xlabel="Rendement centré-réduit", ylabel="Nombre", title=f"Histogramme (±8 σ, {dist['omitted_from_histogram']} hors cadre)")
    b.scatter(dist["normal_quantiles"], dist["observed_quantiles"], color=TEAL, s=15)
    b.plot([-2.6, 2.6], [-2.6, 2.6], linestyle="--", color=GRAY, linewidth=1)
    b.set(xlabel="Quantiles d’une normale", ylabel="Quantiles des rendements", title="QQ-plot (centiles 1 à 99)")
    save(fig, "01_distribution")

    fig, ax = plot("Les grands mouvements se regroupent dans le temps", DEV, (8.8, 3.9))
    k = np.arange(1, 21)
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.bar(k-0.18, dev["autocorrelation"]["return"], 0.36, label="Rendement signé", color=GRAY)
    ax.bar(k+0.18, dev["autocorrelation"]["squared"], 0.36, label="Rendement au carré", color=TEAL)
    ax.set(xlabel="Retard en séances", ylabel="Autocorrélation", xticks=[1, 5, 10, 15, 20])
    ax.legend(frameon=False, ncol=2)
    save(fig, "02_dependance")

    fig, ax = plot("Ce que chaque variable raconte, prise séparément", DEV, (8.8, 3.9))
    for j, (key, val) in enumerate(dev["spearman"].items()):
        ax.barh(j, val, color=TEAL if val >= 0 else ORANGE)
        ax.text(val + (0.015 if val >= 0 else -0.015), j, f"{val:+.2f}", va="center",
                ha="left" if val >= 0 else "right", color=NAVY, fontsize=9)
    ax.set(yticks=list(range(len(FEATURES))), yticklabels=[FEATURES[k] for k in dev["spearman"]],
           xlim=(-0.55, 0.95), xlabel="Corrélation de rang avec la log-variance future")
    ax.axvline(0, color=GRAY, lw=0.8)
    ax.invert_yaxis()
    save(fig, "03_features")


def main_plots(agg):
    metrics = agg["main"]["main_metrics"]
    keys = sorted(metrics, key=lambda x: metrics[x]["QLIKE"])
    focus = {"ewma", "garch", "vix_calibrated", "ridge_h1_vix", "ridge_direct_h1_vix"}
    fig, ax = plot("Classement selon la perte QLIKE", TEST, (8.8, 6.6))
    for i, key in enumerate(keys):
        val = metrics[key]["QLIKE"]
        ax.barh(i, val, color=TEAL if key in focus else "#c1cdd4", height=0.63)
        ax.text(val + 0.004, i, f"{val:.3f}", va="center", color=NAVY, fontsize=8)
    ax.set(yticks=range(len(keys)), yticklabels=[NAMES[k] for k in keys], xlabel="QLIKE moyenne · plus bas = mieux",
           xlim=(0, max(v["QLIKE"] for v in metrics.values())*1.14))
    ax.invert_yaxis()
    save(fig, "04_classement")

    fig, ax = plot("Le meilleur modèle dépend de la perte retenue", TEST, (8.8, 4.4))
    labels = {"ewma":"EWMA", "garch":"GARCH", "vix_calibrated":"VIX recalibré",
              "ridge_direct_h1_vix":"Ridge direct", "rf_h1_vix":"Forêt"}
    offsets = {"ridge_direct_h1_vix":(-8, 13), "vix_calibrated":(-13, -17), "garch":(8, 11), "rf_h1_vix":(11, -7)}
    for key, met in metrics.items():
        ax.scatter(met["QLIKE"], met["ann_MAE_pp"], c=TEAL if key in labels else "#a5b7c3", alpha=0.9)
        if key in labels:
            dx, dy = offsets.get(key, (7, 4))
            ax.annotate(labels[key], (met["QLIKE"], met["ann_MAE_pp"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=9, ha="right" if dx < 0 else "left", color=NAVY,
                        arrowprops={"arrowstyle":"-", "color":"#9aabb7", "lw":0.65})
    ax.set(xlabel="QLIKE moyenne", ylabel="MAE de volatilité annualisée (points)", xlim=(0.17, None), ylim=(4.12, None))
    save(fig, "05_compromis")

    fig, ax = plot("Trois contrastes appariés et sensibilité aux blocs", TEST, (8.8, 4.2))
    bounds = (2, 3, 6)
    for i, key in enumerate(CONTRASTS):
        row = agg["paired"][key]
        for j, block in enumerate(bounds):
            low, high = row["intervals"][str(block)]
            offset = i+(j-1)*0.18
            color = TEAL if block==3 else "#9aabb7"
            ax.plot([low, high], [offset, offset], color=color, lw=2.3 if block==3 else 1.15)
        ax.scatter(row["mean"], i, color=NAVY, zorder=3, s=28)
    ax.axvline(0, color=ORANGE, ls="--", lw=1)
    ax.set(yticks=range(len(CONTRASTS)), yticklabels=list(CONTRASTS.values()),
           xlabel="Perte de la référence − perte du challenger · positif = gain (blocs 2, 3 en vert, 6)")
    ax.invert_yaxis()
    save(fig, "06_ecarts_apparies")


def extension_plots(agg):
    fig, ax = plot("Les amplitudes résistent mieux que les signes", "Extension de développement 2019–2021 · 37 origines appariées", (8.8, 3.7))
    rows = agg["h13_extension"]["annual"]
    x = np.arange(len(rows))
    ax.bar(x-0.16, [v["v0_minus_va"] for v in rows.values()], 0.32, color=TEAL, label="Apport des amplitudes")
    ax.bar(x+0.16, [v["va_minus_vas"] for v in rows.values()], 0.32, color=ORANGE, label="Apport additionnel des signes")
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.set(xticks=x, xticklabels=list(rows), ylabel="Gain moyen de QLIKE")
    ax.legend(frameon=False, loc="upper left")
    save(fig, "07_memoires")

    fig, axs = plot("Les huit réglages évalués avant le pseudo-test", "Validation chronologique 2019–2021 · 37 origines · concentration des choix volontaire", (8.8, 3.7), 3)
    titles = {"ridge":"Ridge · alpha", "rf":"Forêt · observations par feuille", "hgb":"Boosting · feuilles max."}
    for ax, (family, rows) in zip(axs, agg["validation"].items()):
        x = np.arange(len(rows))
        ax.bar(x, [v["mean_qlike"] for v in rows],
               color=[TEAL if v["parameter"] == agg["selected"][family] else "#a5b7c3" for v in rows], width=0.58)
        ax.set(xticks=x, xticklabels=[v["parameter"] for v in rows], title=titles[family], ylim=(0, 2.1))
    axs[0].set_ylabel("QLIKE moyenne")
    save(fig, "08_selection")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-local-archive", action="store_true", help="Update the aggregate export using local inputs.")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    agg = export_aggregates() if args.from_local_archive else read("docs/resultats_groupe.json")
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10, "text.color":NAVY,
                         "axes.labelcolor":NAVY, "axes.spines.top":False, "axes.spines.right":False,
                         "axes.titleweight":"normal", "axes.titlecolor":NAVY, "xtick.color":GRAY, "ytick.color":NAVY})
    development_plots(agg["development"])
    main_plots(agg)
    extension_plots(agg)
    print(f"Eight figures in {OUT}")


if __name__ == "__main__":
    main()
