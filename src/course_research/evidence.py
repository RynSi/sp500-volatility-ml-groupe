"""Audit and report the fixed historical SPX experiment."""
from hashlib import sha256
from math import fsum, isclose

import pandas as pd

# Applied only to aggregates. Dates, counts and key fingerprints must agree exactly.
REL_TOL = 1e-8
ABS_TOL = 1e-12
VARIANCE_ABS_TOL = 1e-14


def key_proof(predictions):
    """Fingerprint the ordered keys, using ISO dates and an explicit main flag."""
    dates = predictions.index
    ends = pd.DatetimeIndex(predictions.label_end)
    main = predictions.main
    if (
        dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing
        or ends.hasnans or (ends <= dates).any()
        or not pd.api.types.is_bool_dtype(main) or main.isna().any()
    ):
        raise ValueError("Origines, maturités ou indicateurs principaux invalides.")
    rows = [
        f"{date:%Y-%m-%d},{end:%Y-%m-%d},{int(selected)}\n"
        for date, end, selected in zip(dates, ends, main)
    ]
    principal = [row for row, selected in zip(rows, main) if selected]
    return {
        "n_daily": len(rows),
        "n_main": len(principal),
        "daily_sha256": sha256("".join(rows).encode("ascii")).hexdigest(),
        "main_sha256": sha256("".join(principal).encode("ascii")).hexdigest(),
    }


def fold_dates(folds):
    """Public version of the annual training audit, limited to dates and counts."""
    fields = ("year", "fit_cut", "max_train_label_end", "n_train", "n_daily")
    return [{field: fold[field] for field in fields} for fold in folds]


def explain_origin(calendar, origin, label_end, fold, cfg):
    """Trace one real or attested row without returning any observations."""
    t = calendar.get_loc(pd.Timestamp(origin))
    horizon, lag = cfg["horizon"], cfg["vix_lag"]
    if t < max(60, lag) or t + horizon >= len(calendar):
        raise ValueError("Calendrier incomplet pour la lecture de la ligne.")
    if calendar[t + horizon] != pd.Timestamp(label_end):
        raise ValueError("La maturité ne correspond pas à la vingtième séance.")
    return {
        "origin": f"{calendar[t]:%Y-%m-%d}",
        "retours_5": f"{calendar[t - 4]:%Y-%m-%d} → {calendar[t]:%Y-%m-%d}",
        "retours_20": f"{calendar[t - 19]:%Y-%m-%d} → {calendar[t]:%Y-%m-%d}",
        "retours_60": f"{calendar[t - 59]:%Y-%m-%d} → {calendar[t]:%Y-%m-%d}",
        "cloture_initiale_r60": f"{calendar[t - 60]:%Y-%m-%d}",
        "vix_observe": f"{calendar[t - lag]:%Y-%m-%d}",
        "cible_debut": f"{calendar[t + 1]:%Y-%m-%d}",
        "cible_fin": f"{calendar[t + horizon]:%Y-%m-%d}",
        "coupure_annuelle": fold["fit_cut"],
        "derniere_maturite_train": fold["max_train_label_end"],
    }


def aggregate_differences(expected, actual, path=""):
    """Identify divergent JSON leaves. Float tolerance never applies to dates or counts."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        if expected.keys() != actual.keys():
            return [path or "champs"]
        return [
            difference
            for key, value in expected.items()
            for difference in aggregate_differences(value, actual[key], f"{path}.{key}")
        ]
    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            return [path]
        return [
            difference
            for index, (left, right) in enumerate(zip(expected, actual))
            for difference in aggregate_differences(left, right, f"{path}[{index}]")
        ]
    if type(expected) is float and type(actual) in (float, int):
        tolerance = VARIANCE_ABS_TOL if path.endswith((".MAE", ".RMSE")) else ABS_TOL
        return [] if isclose(expected, actual, rel_tol=REL_TOL, abs_tol=tolerance) else [path]
    return [] if type(expected) is type(actual) and expected == actual else [path]


def check_reproduction(history, key_receipt, selection, summary, keys, paired):
    """Separate a completed evaluation from a documented match to the archive."""
    differences = aggregate_differences(
        {"selected": history["selected"], "validation": history["validation"]}, selection, "selection"
    )
    expected_main = history["main"]
    differences += aggregate_differences(
        expected_main, {field:summary[field] for field in expected_main if field in summary}, "evaluation"
    )
    # The VIX block-3 interval is part of the frozen main test. The direct
    # comparison was documented in the later review, on the same prediction rows.
    required_pairs = ("VIX_increment", "Ridge_direct_vs_VIX_calibrated")
    for contrast in required_pairs:
        if contrast not in paired:
            differences.append(f"appariement.{contrast}")
            continue
        original = history["paired"][contrast]
        differences += aggregate_differences(
            {key:original[key] for key in ("mean", "n", "positive", "negative", "yearly")}
            | {"interval": original["intervals"][str(history["forecast_design"]["bootstrap_block"])]},
            paired[contrast], f"appariement.{contrast}",
        )
    differences += [f"appariement.{contrast}" for contrast in sorted(paired.keys() - set(required_pairs))]
    folds = fold_dates(summary["annual_fit_audit"])
    if not all(row["max_train_label_end"] < row["fit_cut"] for row in folds):
        differences.append("maturite_train")
    if key_receipt is not None:
        if keys != key_receipt.get("keys"):
            differences.append("cles_ordonnees")
        if folds != key_receipt.get("annual_folds"):
            differences.append("coupures_et_maturites_annuelles")
    if differences:
        status = "CALCUL_TERMINE_ECART_ARCHIVE"
    elif key_receipt is None:
        status = "CALCUL_TERMINE_CLES_NON_ATTESTEES"
    else:
        status = "REPRODUCTION_VERIFIEE"
    return {
        "status": status, "differences": differences,
        "reference_cles": "attestee" if key_receipt else "absente",
        "tolerances": {"relative": REL_TOL, "absolue": ABS_TOL, "absolue_MAE_RMSE": VARIANCE_ABS_TOL},
        "cles": keys, "apprentissages": folds,
    }


STABILITY_LABELS = {
    "vix": "VIX ajouté au Ridge hybride",
    "signed": "Mémoire signée ajoutée",
    "direct": "Ridge direct face au VIX recalibré",
}


def stability(main, direct_by_year):
    """Date-weighted annual and leave-one-year-out means from annual aggregates."""
    ordered = sorted(main["primary_by_year"])
    counts = [main["primary_by_year"][year]["dates"] for year in ordered]
    if set(ordered) != set(direct_by_year) or len(ordered) < 2:
        raise ValueError("Années non appariées pour le diagnostic.")
    if any(n <= 0 for n in counts) or sum(counts) != main["n_main"]:
        raise ValueError("Effectifs incohérents pour le diagnostic.")
    series = {
        "vix": [main["primary_by_year"][year]["primary_vix"] for year in ordered],
        "signed": [main["primary_by_year"][year]["signed_on_downside"] for year in ordered],
        "direct": [direct_by_year[year] for year in ordered],
    }
    rows = [{"annee": year, "n": counts[i], **{col: values[i] for col, values in series.items()}}
            for i, year in enumerate(ordered)]

    def weighted(indices):
        total = sum(counts[i] for i in indices)
        return {"n": total, **{
            col: fsum(counts[i] * values[i] for i in indices) / total
            for col, values in series.items()
        }}

    indices = range(len(ordered))
    excluded = [{"annee": year, **weighted([i for i in indices if i != j])}
                for j, year in enumerate(ordered)]
    return {"annual": rows, "without_year": excluded, "full": weighted(indices)}
