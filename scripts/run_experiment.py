"""Entry point for validation-only selection and retrospective evaluation."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from volatility_ml.pipeline import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("select", "test"))
    args = parser.parse_args()
    result = run(ROOT, args.phase)
    keys = ("selected", "validation") if args.phase == "select" else ("n_main", "n_daily", "main_contrasts", "primary_interval")
    print(json.dumps({key: result[key] for key in keys}, indent=2))
