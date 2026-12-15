-- Drop in dependency order so the model can be rebuilt safely.
DROP TABLE IF EXISTS fact_crop_yield;
DROP TABLE IF EXISTS dim_district;
DROP TABLE IF EXISTS dim_season;
DROP TABLE IF EXISTS dim_crop;

-- Rows that cannot be used, each with exactly one reason.
CREATE OR REPLACE TABLE rejected AS
WITH checked AS (
    SELECT *, CASE
        WHEN state_name IS NULL OR district_name IS NULL OR crop_year IS NULL
             OR season IS NULL OR crop IS NULL THEN 'missing_key'
        WHEN area_ha IS NULL OR area_ha <= 0 THEN 'invalid_area'
        WHEN production < 0 THEN 'negative_production'
    END AS reason
    FROM stg_crop
), ranked AS (
    SELECT *,
        row_number() OVER (PARTITION BY state_name, district_name, crop_year, season, crop
                           ORDER BY _row_num) AS copy_no,
        count(DISTINCT (area_ha, coalesce(production, -1)))
            OVER (PARTITION BY state_name, district_name, crop_year, season, crop) AS versions
    FROM checked WHERE reason IS NULL
)
SELECT _row_num, reason FROM checked WHERE reason IS NOT NULL
UNION ALL
SELECT _row_num, 'conflicting_duplicate' FROM ranked WHERE versions > 1
UNION ALL
SELECT _row_num, 'exact_duplicate' FROM ranked WHERE versions = 1 AND copy_no > 1;

CREATE OR REPLACE TEMP TABLE accepted AS
SELECT s.* FROM stg_crop s ANTI JOIN rejected r USING (_row_num);

-- IDs are hashes of the natural key, so they stay the same across reloads.
CREATE TABLE dim_district (
    district_id   VARCHAR PRIMARY KEY,
    state_name    VARCHAR NOT NULL,
    district_name VARCHAR NOT NULL,
    UNIQUE (state_name, district_name));
INSERT INTO dim_district
SELECT DISTINCT md5(state_name || '|' || district_name), state_name, district_name
FROM accepted ORDER BY 2, 3;

CREATE TABLE dim_season (season VARCHAR PRIMARY KEY);
INSERT INTO dim_season SELECT DISTINCT season FROM accepted ORDER BY 1;

-- Assumption to confirm: these crops are not reported in tonnes.
CREATE TABLE dim_crop (
    crop            VARCHAR PRIMARY KEY,
    production_unit VARCHAR NOT NULL,
    is_aggregate    BOOLEAN NOT NULL);
INSERT INTO dim_crop
SELECT DISTINCT crop,
    CASE WHEN crop = 'Coconut' THEN 'nuts'
         WHEN crop = 'Cotton(Lint)' THEN 'bales (170 kg)'
         WHEN crop IN ('Jute', 'Mesta', 'Jute & Mesta') THEN 'bales (180 kg)'
         ELSE 'tonnes' END,
    crop IN ('Total Foodgrain', 'Oilseeds Total', 'Pulses Total')
FROM accepted ORDER BY 1;

CREATE TABLE fact_crop_yield (
    district_id VARCHAR NOT NULL REFERENCES dim_district(district_id),
    crop_year   INTEGER NOT NULL,
    season      VARCHAR NOT NULL REFERENCES dim_season(season),
    crop        VARCHAR NOT NULL REFERENCES dim_crop(crop),
    area_ha     DOUBLE  NOT NULL CHECK (area_ha > 0),
    production  DOUBLE  CHECK (production >= 0),
    yield       DOUBLE,
    yield_unit  VARCHAR NOT NULL,
    PRIMARY KEY (district_id, crop_year, season, crop));
INSERT INTO fact_crop_yield
SELECT md5(a.state_name || '|' || a.district_name), a.crop_year, a.season, a.crop,
       a.area_ha, a.production, a.production / a.area_ha, c.production_unit || '/ha'
FROM accepted a JOIN dim_crop c USING (crop)
ORDER BY 1, 2, 3, 4;
