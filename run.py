"""Read the original SPX archive or reproduce it with exactly the authorised files."""
import argparse
import json
from pathlib import Path
import tempfile
import sys

from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from course_research.licensed_data import _download, _institution_url, load_licensed
from volatility_ml.data import RAW, digest, load, make_panel
from volatility_ml.pipeline import predict_folds, select, summarize

SCOPE = "historical_spx_educational_ml"


def archived():
    """Aggregate historical results; this never trains a model."""
    return json.loads((ROOT / "results/historique.json").read_text())


def curve_protocol():
    return {**archived()["forecast_design"], **json.loads((ROOT / "results/protocole.json").read_text())}


def capture_status(directory=None):
    """Match exact supplier bytes. Inspect neither observations nor credentials."""
    if directory is not None:
        candidates = [Path(directory)]
    else:
        candidates = [ROOT / "data/raw", ROOT.parent / "sp500-volatility-ml/data/raw"]
    fingerprints = archived()["provenance"]["frozen"]["raw"]
    checked = []
    for path in candidates:
        missing = [name for name in RAW if not (path / name).is_file()]
        changed = [name for name in RAW if (path / name).is_file()
                   and digest(path / name) != fingerprints[name]]
        if not missing and not changed:
            return {"status": "CAPTURE_ORIGINALE_VERIFIEE", "directory": path, "checked": list(RAW)}
        checked.append({"directory": str(path), "missing": missing, "different_sha256": changed})
    return {"status": "CAPTURE_ORIGINALE_INDISPONIBLE", "details": checked}


def _permission(path):
    if path is None:
        raise ValueError("Fournir le reçu institutionnel documentant le droit d'utiliser les trois séries.")
    permit = json.loads(Path(path).read_text())
    if not isinstance(permit, dict) or permit.get("scope") != SCOPE:
        raise ValueError(f"Le reçu doit couvrir {SCOPE}.")
    if not isinstance(permit.get("permission_reference"), str) or not permit["permission_reference"].strip():
        raise ValueError("Le reçu doit identifier la référence de l'autorisation écrite.")
    if permit.get("sha256") != archived()["provenance"]["frozen"]["raw"]:
        raise ValueError("Le reçu ne correspond pas à la capture d'origine.")
    return permit


def _acquire_exact(destination, urls):
    if not isinstance(urls, dict) or set(urls) != set(RAW):
        raise ValueError("Le reçu doit référencer les trois URL institutionnelles autorisées.")
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError("Choisir un nouveau répertoire pour l'archive institutionnelle.")
    approved = {name: _institution_url(url) for name, url in urls.items()}
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp) / "capture"
        staging.mkdir()
        for name, url in approved.items():
            body = _download(url)
            if len(body) > 12 * 1024 * 1024:
                raise ValueError(f"Taille inattendue de {name}")
            (staging / name).write_bytes(body)
        status = capture_status(staging)
        if status["status"] != "CAPTURE_ORIGINALE_VERIFIEE":
            raise ValueError("Les fichiers de l'institution ne sont pas la capture d'origine.")
        staging.rename(destination)


def reproduction(directory=None, *, permission=None, acquire=False):
    """Recompute the original benchmark only under the documented data permission."""
    permit = _permission(permission)
    status = capture_status(directory)
    if status["status"] != "CAPTURE_ORIGINALE_VERIFIEE" and acquire:
        if directory is None:
            raise ValueError("L'acquisition exige un répertoire de destination explicite.")
        _acquire_exact(directory, permit.get("urls"))
        status = capture_status(directory)
    if status["status"] != "CAPTURE_ORIGINALE_VERIFIEE":
        raise FileNotFoundError("Les trois fichiers locaux ne correspondent pas aux empreintes originales.")
    configuration_file = ROOT / "configs/experiment.json"
    if digest(configuration_file) != archived()["provenance"]["frozen"]["config"]:
        raise ValueError("La configuration historique a été modifiée.")
    cfg = json.loads(configuration_file.read_text())
    prices, audit = load(status["directory"], cfg["end"])
    panel = make_panel(prices, cfg)
    with threadpool_limits(limits=1):
        chosen = select(cfg, panel)
        if chosen["selected"] != archived()["selected"]:
            raise ValueError("La sélection diffère de la version archivée.")
        predictions, folds = predict_folds(cfg, panel, chosen["selected"])
        summary = summarize(cfg, predictions, folds)
    if summary["n_main"] != archived()["main"]["n_main"]:
        raise ValueError("Le nombre d'origines principales diffère de l'archive.")
    return {"mode": "RECALCUL_SUR_CAPTURE_ORIGINALE", "inputs": audit, "selection": chosen,
            "evaluation": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--donnees", type=Path)
    parser.add_argument("--courbe", type=Path, help="Manifest of an authorised five-maturity SPX capture.")
    parser.add_argument("--recalculer", action="store_true")
    parser.add_argument("--autorisation", type=Path)
    parser.add_argument("--acquerir", action="store_true", help="Acquire the exact authorised institutional files.")
    args = parser.parse_args()
    if args.courbe:
        if args.recalculer or args.autorisation or args.donnees:
            parser.error("--courbe et la reproduction historique sont deux parcours distincts")
        from course_research.curve import compare_curve

        cfg = curve_protocol()
        prices, evidence = load_licensed(args.courbe, cfg["end"], acquire=args.acquerir)
        with threadpool_limits(limits=1):
            evidence_curve = compare_curve(prices, cfg)
        print(json.dumps({"mode": "COURBE_REELLE_EXPLORATOIRE", "sha256": evidence["sha256"],
                          "curve": evidence_curve}, ensure_ascii=False, indent=2, allow_nan=False))
        return
    if args.acquerir and not args.recalculer:
        parser.error("--acquerir exige --recalculer et --autorisation")
    if args.recalculer:
        result = reproduction(args.donnees, permission=args.autorisation, acquire=args.acquerir)
        result = {"mode": result["mode"], "evaluation": result["evaluation"]["main_metrics"]}
    else:
        hist = archived()
        result = {"mode": "RESULTATS_HISTORIQUES_ARCHIVES", "data": capture_status(args.donnees),
                  "main_qlike": {k:m["QLIKE"] for k, m in hist["main"]["main_metrics"].items()}}
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
