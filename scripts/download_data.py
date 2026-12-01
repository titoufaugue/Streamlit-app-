"""Télécharge les réponses 2025 et 2026 puis les convertit en Parquet.

Usage : uv run python scripts/download_data.py [--force]
"""
import argparse
import time

from soai import config, data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download again even if present")
    args = parser.parse_args()

    for year in config.YEARS:
        t0 = time.time()
        print(f"[{year}] downloading…", flush=True)
        path = data.download(year, force=args.force)
        if args.force and data.parquet_path(year).exists():
            data.parquet_path(year).unlink()
        print(f"[{year}] converting to Parquet…", flush=True)
        df = data.load_survey(year)
        size = path.stat().st_size / 1e6
        print(f"[{year}] OK: {df.shape[0]:,} rows × {df.shape[1]} columns "
              f"(CSV {size:.0f} MB, {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
