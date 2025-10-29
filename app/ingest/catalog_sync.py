from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from app.config import RAW_DIR, DATA_GOV_API_KEY, CKAN_BASE_URL
from app.db.init_db import initialize_database
from app.config import DB_PATH, ALLOWLIST
from app.ingest.ckan_client import CKANClient
import sqlite3


def _looks_like_csv(res: Dict) -> bool:
    fmt = str(res.get("format", "")).lower()
    mt = str(res.get("mimetype", "")).lower()
    url = str(res.get("url", "")).lower()
    return (
        fmt == "csv" or
        mt in {"text/csv", "application/csv"} or
        url.endswith(".csv")
    )


def choose_csv_resources(package: Dict) -> List[Dict]:
    resources = package.get("result", {}).get("resources", [])
    csvs = [r for r in resources if _looks_like_csv(r)]
    return csvs[:4]


def record_source(conn: sqlite3.Connection, dataset_id: str, resource_id: str, url: str) -> int:
    now = datetime.utcnow().isoformat()
    cur = conn.execute(
        "INSERT INTO sources(dataset_id, resource_id, url, retrieved_at) VALUES (?,?,?,?)",
        (dataset_id, resource_id, url, now),
    )
    return cur.lastrowid


def run_catalog_sync() -> None:
    initialize_database()
    client = CKANClient(api_base=CKAN_BASE_URL, api_key=DATA_GOV_API_KEY)

    searches = [ALLOWLIST.crop_production_search, ALLOWLIST.rainfall_search]
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    downloaded = 0
    with sqlite3.connect(DB_PATH) as conn:
        for q in searches:
            try:
                search = client.search_datasets(q, rows=5)
            except Exception as e:
                print(
                    "CKAN search failed. You can set CKAN_BASE_URL in .env to a working CKAN (e.g., https://demo.ckan.org/api/3) or drop CSVs into data/raw and rerun normalize.\n"
                    f"Current CKAN_BASE_URL: {CKAN_BASE_URL}\nError: {e}"
                )
                return

            results = search.get("result", {}).get("results", [])
            if not results:
                print(f"No datasets found for query: '{q}'")
                continue

            for pkg in results:
                pkg_full = client.get_package(pkg.get("id"))
                csv_resources = choose_csv_resources(pkg_full)
                if not csv_resources:
                    print(f"No CSV resources for dataset: {pkg.get('title','')}")
                    continue
                for res in csv_resources:
                    url = res.get("url")
                    res_id = res.get("id", "")
                    fname = f"{pkg.get('id','pkg')}_{res_id or 'res'}.csv"
                    dest = RAW_DIR / fname
                    if not dest.exists():
                        try:
                            client.download_resource(url, str(dest))
                            downloaded += 1
                        except Exception as e:
                            print(f"Failed download {url}: {e}")
                            continue
                    record_source(conn, pkg.get("id", ""), res_id, url)

    if downloaded == 0:
        print("No CSVs downloaded. You can seed sample data with: python -m app.ingest.seed_samples")


if __name__ == "__main__":
    run_catalog_sync()
    print(f"Synced raw files to: {RAW_DIR}")
