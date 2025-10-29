from pathlib import Path

from app.config import RAW_DIR


CROP_CSV = """year,admin_id,crop,production_tonnes,yield_kg_per_ha
2019,1,Wheat,1200,3200
2020,1,Wheat,1400,3300
2021,1,Rice,900,2800
"""

RAINFALL_CSV = """year,month,admin_id,rainfall_mm,anomaly_mm
2019,6,1,210,-5
2019,7,1,320,15
2020,6,1,190,-10
"""


def write_sample_csvs() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / "crop_sample.csv").write_text(CROP_CSV, encoding="utf-8")
    (RAW_DIR / "rainfall_sample.csv").write_text(RAINFALL_CSV, encoding="utf-8")
    print(f"Wrote sample CSVs to {RAW_DIR}")


if __name__ == "__main__":
    write_sample_csvs()

