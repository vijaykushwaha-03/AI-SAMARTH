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
    """Normalize and load CSV files with comprehensive error handling."""
    try:
        initialize_database()
        csvs = list(RAW_DIR.glob("*.csv"))
        if not csvs:
            print("No CSVs in data/raw; run catalog_sync or seed_samples first.")
            return

        loaded_count = 0
        with sqlite3.connect(DB_PATH) as conn:
            for p in csvs:
                try:
                    # Try multiple encodings
                    df = None
                    for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
                        try:
                            df = pd.read_csv(p, encoding=encoding)
                            print(f"Successfully read {p.name} with {encoding} encoding")
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if df is None:
                        print(f"Skip {p.name}: Could not decode with any encoding")
                        continue

                    # Clean column names
                    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
                    table = infer_table_name(p)

                    if table == "unknown_raw":
                        print(f"Skipping {p.name} (unknown schema)")
                        continue

                    # Validate data before loading
                    if df.empty:
                        print(f"Skip {p.name}: Empty dataframe")
                        continue

                    # Load to database
                    df.to_sql(table, conn, if_exists="append", index=False)
                    loaded_count += 1
                    print(f"✅ Loaded {len(df)} rows from {p.name} -> {table}")
                    
                except Exception as e:
                    print(f"❌ Error processing {p.name}: {e}")
                    continue

        print(f"Normalization complete: {loaded_count} files loaded successfully")
        
    except Exception as e:
        print(f"❌ Fatal error in normalize_and_load: {e}")
        raise


if __name__ == "__main__":
    normalize_and_load()
