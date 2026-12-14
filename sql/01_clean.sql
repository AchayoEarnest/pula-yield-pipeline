-- One output row per raw row: tidy and type, but drop nothing.
CREATE OR REPLACE TABLE stg_crop AS
SELECT
    _row_num,
    tidy(State_Name)                      AS state_name,
    tidy(District_Name)                   AS district_name,
    TRY_CAST(trim(Crop_Year) AS INTEGER)  AS crop_year,
    tidy(Season)                          AS season,
    tidy(Crop)                            AS crop,
    TRY_CAST(trim(Area) AS DOUBLE)        AS area_ha,
    TRY_CAST(trim(Production) AS DOUBLE)  AS production
FROM raw_crop;
