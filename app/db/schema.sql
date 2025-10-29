PRAGMA foreign_keys = ON;

-- Administrative units
CREATE TABLE IF NOT EXISTS admin_units (
    admin_id INTEGER PRIMARY KEY,
    admin_type TEXT NOT NULL CHECK (admin_type IN ('country','state','district','subdivision')),
    name TEXT NOT NULL,
    parent_id INTEGER REFERENCES admin_units(admin_id) ON DELETE SET NULL,
    std_code TEXT
);

-- Raw name mappings to canonical admin_ids
CREATE TABLE IF NOT EXISTS admin_mappings (
    raw_name TEXT NOT NULL,
    admin_id INTEGER NOT NULL REFERENCES admin_units(admin_id),
    source TEXT NOT NULL,
    confidence REAL NOT NULL DEFAULT 0.0
);
CREATE INDEX IF NOT EXISTS idx_admin_mappings_raw ON admin_mappings(raw_name);

-- Source metadata for citations
CREATE TABLE IF NOT EXISTS sources (
    source_id INTEGER PRIMARY KEY,
    dataset_id TEXT NOT NULL,
    resource_id TEXT,
    url TEXT,
    retrieved_at TEXT NOT NULL
);

-- Crop production facts
CREATE TABLE IF NOT EXISTS crop_production (
    year INTEGER NOT NULL,
    admin_id INTEGER NOT NULL REFERENCES admin_units(admin_id),
    crop TEXT NOT NULL,
    area_ha REAL,
    production_tonnes REAL,
    yield_kg_per_ha REAL,
    source_id INTEGER REFERENCES sources(source_id)
);
CREATE INDEX IF NOT EXISTS idx_crop_prod_admin_year ON crop_production(admin_id, year);
CREATE INDEX IF NOT EXISTS idx_crop_prod_crop ON crop_production(crop);

-- Rainfall aggregates (monthly)
CREATE TABLE IF NOT EXISTS rainfall (
    year INTEGER NOT NULL,
    month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    admin_id INTEGER NOT NULL REFERENCES admin_units(admin_id),
    rainfall_mm REAL,
    anomaly_mm REAL,
    source_id INTEGER REFERENCES sources(source_id)
);
CREATE INDEX IF NOT EXISTS idx_rainfall_admin_ym ON rainfall(admin_id, year, month);
