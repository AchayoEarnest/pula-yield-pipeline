"""Data quality checks. Each check is a query that returns the failing rows.

block: any failing row stops the run. warn: recorded, then fixed, flagged or excluded.
"""
from dataclasses import dataclass

# Judgement calls. Review these against the report.
HIGH_FACTOR = 5         # yield this many times above its series median
LOW_FACTOR = 10         # yield this many times below it (low yields can be real droughts)
MIN_YEARS = 5           # history needed before a median means anything
SPIKE_MIN_HA = 100_000  # ignore area jumps in very small state totals
MAX_CEREAL_YIELD = 10   # t/ha, rice and wheat

FACT = ("SELECT f.*, d.state_name, d.district_name FROM fact_crop_yield f "
        "JOIN dim_district d USING (district_id)")
SERIES = f"""SELECT *, median(yield) OVER s AS med_yield, count(yield) OVER s AS n_years
    FROM ({FACT}) WINDOW s AS (PARTITION BY district_id, season, crop)"""


@dataclass(frozen=True)
class Check:
    id: str
    category: str
    rule: str
    severity: str           # "block" or "warn"
    action: str             # fix, exclude, flag or stop
    why: str
    sql: str
    flag: bool = False      # sql returns fact rows to tag
    hold: bool = False      # tagged rows are kept out of pricing


CHECKS = [
    Check("missing_key", "completeness", "State, district, year, season and crop are present",
          "block", "stop", "A row with no key belongs to no series.",
          "SELECT * FROM stg_crop WHERE state_name IS NULL OR district_name IS NULL "
          "OR crop_year IS NULL OR season IS NULL OR crop IS NULL"),
    Check("unparseable_number", "valid values", "Non-empty numbers parse as numbers",
          "block", "stop", "Suggests the sender changed the format.",
          "SELECT s.* FROM stg_crop s JOIN raw_crop r USING (_row_num) WHERE "
          "(nullif(trim(r.Area), '') IS NOT NULL AND s.area_ha IS NULL) OR "
          "(nullif(trim(r.Production), '') IS NOT NULL AND s.production IS NULL)"),
    Check("year_range", "valid values", "Year is between 1990 and this year", "block", "stop",
          "Out-of-range years mean the file is wrong or shifted.",
          "SELECT * FROM stg_crop WHERE crop_year < 1990 OR crop_year > year(current_date)"),
    Check("unknown_season", "valid values", "Season is a known label", "block", "stop",
          "A new label needs a mapping decision first.",
          "SELECT * FROM stg_crop WHERE season NOT IN "
          "('Kharif','Rabi','Whole Year','Summer','Winter','Autumn')"),
    Check("fact_key_unique", "uniqueness", "One fact row per district, year, season and crop",
          "block", "stop", "Also enforced by the primary key.",
          "SELECT district_id, crop_year, season, crop, count(*) AS n FROM fact_crop_yield "
          "GROUP BY ALL HAVING count(*) > 1"),
    Check("invalid_area", "valid values", "Area is present and above zero", "warn", "exclude",
          "Yield is undefined.", "SELECT * FROM stg_crop WHERE area_ha IS NULL OR area_ha <= 0"),
    Check("negative_production", "valid values", "Production is not negative", "warn", "exclude",
          "Physically impossible.", "SELECT * FROM stg_crop WHERE production < 0"),
    Check("duplicate_key", "uniqueness", "One source row per key after tidying", "warn",
          "exclude", "Exact copies are removed; conflicting values cannot be chosen between.",
          "SELECT s.* FROM stg_crop s JOIN rejected r USING (_row_num) WHERE r.reason LIKE '%duplicate'"),
    Check("padded_text", "consistency", "Text has no leading or trailing spaces", "warn", "fix",
          "Unambiguous, and splits series if left.",
          "SELECT s.* FROM stg_crop s JOIN raw_crop r USING (_row_num) WHERE r.State_Name <> trim(r.State_Name) "
          "OR r.District_Name <> trim(r.District_Name) OR r.Season <> trim(r.Season) OR r.Crop <> trim(r.Crop)"),
    Check("missing_production", "completeness", "Production is reported", "warn", "flag",
          "Unknown is not zero.", f"SELECT * FROM ({FACT}) WHERE production IS NULL", True, True),
    Check("zero_production", "plausibility", "Planted area has some production", "warn", "flag",
          "Could be total crop failure or a blank entered as 0.",
          f"SELECT * FROM ({FACT}) WHERE production = 0", True, True),
    Check("non_tonne_unit", "consistency", "Production is in tonnes", "warn", "flag",
          "Nuts and bales cannot be compared with tonnes.",
          f"SELECT * FROM ({FACT}) WHERE yield_unit <> 'tonnes/ha'", True),
    Check("aggregate_crop", "consistency", "Row is a single crop, not a subtotal", "warn", "flag",
          "Subtotals double count their parts.",
          f"SELECT * FROM ({FACT}) WHERE crop IN (SELECT crop FROM dim_crop WHERE is_aggregate)", True, True),
    Check("yield_outlier", "plausibility", f"Yield is under {HIGH_FACTOR}x above and {LOW_FACTOR}x below its series median",
          "warn", "flag", "Likely a unit or typing error, but real failures exist, so nothing is deleted.",
          f"SELECT * FROM ({SERIES}) WHERE n_years >= {MIN_YEARS} AND med_yield > 0 AND yield > 0 AND "
          f"(yield > {HIGH_FACTOR} * med_yield OR yield < med_yield / {LOW_FACTOR})", True, True),
    Check("state_area_spike", "consistency", "A state's area for a crop and season is within 5x of normal",
          "warn", "flag", "A whole state moving at once points to a loading error.",
          f"""WITH t AS (SELECT state_name, crop, season, crop_year, sum(area_ha) AS a FROM ({FACT}) GROUP BY ALL),
              m AS (SELECT *, median(a) OVER s AS med, count(*) OVER s AS n FROM t
                    WINDOW s AS (PARTITION BY state_name, crop, season))
              SELECT f.* FROM ({FACT}) f JOIN m USING (state_name, crop, season, crop_year)
              WHERE n >= {MIN_YEARS} AND a > 5 * med AND a > {SPIKE_MIN_HA}""", True, True),
    Check("implausible_cereal_yield", "plausibility", f"Rice and wheat yield at most {MAX_CEREAL_YIELD} t/ha",
          "warn", "flag", "Catches series that are consistently wrong, which a median cannot.",
          f"SELECT * FROM ({FACT}) WHERE crop IN ('Rice','Wheat') AND yield > {MAX_CEREAL_YIELD}", True, True),
    Check("short_series", "completeness", "Series has at least 10 years of yields", "warn", "flag",
          "Too little history to set a trigger.", f"SELECT * FROM ({SERIES}) WHERE n_years < 10", True),
]
