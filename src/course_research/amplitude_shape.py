"""One fixed paired comparison on the exact historical SPX calendar."""

import numpy as np
import pandas as pd

from course_research.evidence import aggregate_differences, fold_dates, key_proof
from volatility_ml.data import annual_folds
from volatility_ml.models import estimator, fit_log_model, fit_multiplier, forecast_log, metrics, qlike
from volatility_ml.pipeline import MODEL_SPECS, circular_interval


WINDOW = 20
ALPHA = 100
FEATURE = "amplitude_shape20"
BASELINE = "ridge_direct_h1_vix"
CHALLENGER = "ridge_direct_h1_vix_shape"
EXTERNAL = "vix_calibrated"
SCOPE = "spx_amplitude_shape_educational_ml"


def amplitude_shape(returns):
    """Ratio of mean absolute daily return to root mean square on 20 sessions."""
    finite_returns = returns.where(np.isfinite(returns))
    mean_absolute = finite_returns.abs().rolling(WINDOW).mean()
    mean_square = finite_returns.pow(2).rolling(WINDOW).mean()
    return mean_absolute.div(np.sqrt(mean_square.where(mean_square > 0))).rename(FEATURE)


def paired_folds(panel, cfg, receipt):
    """Check all eligible rows and the historical origin proof before any fit."""
    if not panel.index.is_unique or not panel.index.is_monotonic_increasing:
        raise ValueError("Le calendrier de comparaison doit être trié et unique.")
    if cfg["horizon"] != WINDOW:
        raise ValueError("La comparaison est définie sur Y20.")
    if not receipt:
        raise ValueError("L’attestation des clés historiques est nécessaire.")

    start, end = cfg["test_start"], cfg["end"]
    panel = panel.assign(**{FEATURE: amplitude_shape(panel.r)})
    folds = list(annual_folds(panel, start, end, WINDOW, spacing=1))
    principal = {
        date
        for _, _, _, sample in annual_folds(panel, start, end, WINDOW)
        for date in sample.index
    }
    if not folds:
        raise ValueError("Aucune fenêtre annuelle appariée.")

    parts, audits, training_keys = [], [], {}
    for year, cut, train, daily in folds:
        if not (train.label_end < cut).all():
            raise ValueError(f"Cibles d’apprentissage non mûres en {year}.")
        if not (np.isfinite(train[FEATURE]).all() and np.isfinite(daily[FEATURE]).all()):
            raise ValueError(f"La variable d’amplitude ferait perdre des lignes en {year}.")
        audit = dict(year=year, fit_cut=cut.date().isoformat(),
                     max_train_label_end=train.label_end.max().date().isoformat(),
                     n_train=len(train), n_daily=len(daily))
        audits.append(audit)
        training_keys[str(year)] = key_proof(train[["label_end"]].assign(main=False))["daily_sha256"]
        parts.append(daily[["label_end"]].assign(main=daily.index.isin(principal)))
    evaluation_keys = pd.concat(parts)
    keys = key_proof(evaluation_keys)
    if keys != receipt["keys"] or fold_dates(audits) != receipt["annual_folds"]:
        raise ValueError("Les origines, maturités ou fenêtres diffèrent de l’attestation historique.")
    return folds, evaluation_keys.main, keys, audits, training_keys


def _scores(frame):
    return {
        name: metrics(frame.y, frame[name], frame.ewma)
        for name in (BASELINE, CHALLENGER, EXTERNAL)
    }


def _paired_summary(main, cfg):
    difference = pd.Series(
        qlike(main.y, main[BASELINE]) - qlike(main.y, main[CHALLENGER]),
        index=main.index,
    )
    years = difference.index.year
    annual = difference.groupby(years).agg(["size", "mean"])
    return {
        "reference": BASELINE,
        "challenger": CHALLENGER,
        "n": len(difference),
        "mean": float(difference.mean()),
        "interval": circular_interval(
            difference.to_numpy(), cfg["bootstrap_block"], cfg["bootstrap_draws"], cfg["seed"]
        ),
        "positive": int(difference.gt(0).sum()),
        "negative": int(difference.lt(0).sum()),
        "annual": [
            {"year": int(year), "n": int(row["size"]), "mean": float(row["mean"])}
            for year, row in annual.iterrows()
        ],
        "without_year": [
            {"year": int(year), "n": int((years != year).sum()),
             "mean": float(difference.loc[years != year].mean())}
            for year in annual.index if (years != year).any()
        ],
        "unfavorable_dates": difference.index[difference.lt(0)].strftime("%Y-%m-%d").tolist(),
    }


def compare_amplitude_shape(panel, cfg, receipt, *, references=None):
    """Run the reference first and reject drift before training the augmented Ridge."""
    folds, principal, keys, audits, train_keys = paired_folds(panel, cfg, receipt)
    family, columns, hybrid = MODEL_SPECS[BASELINE]
    parts = []
    for _, _, train, daily in folds:
        prediction = daily[["y", "ewma"]].copy()
        scale = fit_multiplier(train.y, train.vix_variance)
        prediction[EXTERNAL] = daily.vix_variance * scale
        model = estimator(family, ALPHA, cfg["seed"])
        fitted, smearing = fit_log_model(model, train, columns, hybrid=hybrid)
        prediction[BASELINE] = forecast_log(fitted, smearing, daily, columns, hybrid=hybrid)
        parts.append(prediction)
    predictions = pd.concat(parts)
    if references is not None:
        for sample, rows in (("main_metrics", predictions.loc[principal]), ("daily_metrics", predictions)):
            actual = {name: metrics(rows.y, rows[name], rows.ewma) for name in (BASELINE, EXTERNAL)}
            expected = {name: references[sample][name] for name in actual}
            drift = aggregate_differences(expected, actual, sample)
            if drift:
                raise ValueError(f"Référence recalculée différente de l’archive : {', '.join(drift)}")
    features = [*columns, FEATURE]
    candidates = []
    for _, _, train, daily in folds:
        model = estimator(family, ALPHA, cfg["seed"])
        fitted, smearing = fit_log_model(model, train, features, hybrid=hybrid)
        candidates.append(pd.Series(forecast_log(fitted, smearing, daily, features, hybrid=hybrid), index=daily.index))
    candidate = pd.concat(candidates)
    if not candidate.index.equals(predictions.index):
        raise ValueError("Les prédictions enrichies et leurs références ne sont pas appariées.")
    predictions[CHALLENGER] = candidate
    main = predictions.loc[principal]
    return {
        "fits": 2 * len(folds),
        "keys": keys,
        "annual_folds": audits,
        "training_key_sha256": train_keys,
        "main_metrics": _scores(main),
        "daily_metrics": _scores(predictions),
        "primary": _paired_summary(main, cfg),
        "daily_gain": float(np.mean(
            qlike(predictions.y, predictions[BASELINE]) - qlike(predictions.y, predictions[CHALLENGER])
        )),
    }
