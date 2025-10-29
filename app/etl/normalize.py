from __future__ import annotations

from pathlib import Path
import sqlite3
import pandas as pd

from app.config import RAW_DIR, DB_PATH
from app.db.init_db import initialize_database


def infer_table_name(csv_path: Path) -> str:
    name = csv_path.stem.lower()
    if "rain" in name:
        return "rainfall"
    if "crop" in name or "product" in name:
        return "crop_production"
    return "unknown_raw"


def normalize_and_load() -> None:
    initialize_database()
    csvs = list(RAW_DIR.glob("*.csv"))
    if not csvs:
        print("No CSVs in data/raw; run catalog_sync first.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        for p in csvs:
            try:
                df = pd.read_csv(p)
            except Exception:
                try:
                    df = pd.read_csv(p, encoding="latin-1")
                except Exception as e:
                    print(f"Skip {p.name}: {e}")
                    continue

            df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
            table = infer_table_name(p)

            if table == "unknown_raw":
                print(f"Skipping {p.name} (unknown schema)")
                continue

            df.to_sql(table, conn, if_exists="append", index=False)
            print(f"Loaded {len(df)} rows from {p.name} -> {table}")


if __name__ == "__main__":
    normalize_and_load()
