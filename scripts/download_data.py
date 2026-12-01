"""Acquire public-source CSVs locally and publish the snapshot only when complete."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "SP500.csv": (
        "https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500&cosd=2016-01-01&coed=2026-11-30",
        ("observation_date", "SP500"),
    ),
    "VIXCLS_crosscheck.csv": (
        "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS&cosd=2016-01-01&coed=2026-11-30",
        ("observation_date", "VIXCLS"),
    ),
    "VIX_History.csv": (
        "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
        ("DATE", "CLOSE"),
    ),
}


def get_csv(url):
    with urlopen(url, timeout=30) as response:
        return response.read(10_000_001)


def publish_snapshot(out, sources=SOURCES, read=get_csv):
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"Destination déjà présente : {out}. Choisissez un nouveau dossier.")
    out.parent.mkdir(parents=True, exist_ok=True)
    # A same-filesystem rename publishes a complete directory after all checks.
    with TemporaryDirectory(prefix=".capture-", dir=out.parent) as temp:
        staging = Path(temp) / "snapshot"
        staging.mkdir()
        files = {}
        for name, (url, required) in sources.items():
            body = read(url)
            if len(body) > 10_000_000:
                raise ValueError(f"Taille inattendue : {name}")
            reader = csv.reader(StringIO(body.decode("utf-8-sig"), newline=""))
            columns = next(reader, [])
            if not set(required).issubset(columns) or next(reader, None) is None:
                raise ValueError(f"CSV vide ou schéma inattendu : {name}")
            (staging / name).write_bytes(body)
            files[name] = {
                "url": url,
                "received_at_utc": datetime.now(timezone.utc).isoformat(),
                "sha256": sha256(body).hexdigest(),
                "size_bytes": len(body),
            }
        record = {"status": "complete", "files": files}
        (staging / "download.json").write_text(json.dumps(record, indent=2) + "\n")
        if out.exists():
            raise FileExistsError(f"Une autre capture existe : {out}")
        staging.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data/raw",
                        help="Archive de réception. L'expérience utilise data/raw.")
    args = parser.parse_args()
    publish_snapshot(args.out)


if __name__ == "__main__":
    main()
