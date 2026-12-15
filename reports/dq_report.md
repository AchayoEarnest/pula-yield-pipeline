# Data quality report

| Check | Category | Severity | Failing rows | Action |
|---|---|---|---:|---|
| missing_key | completeness | block | 0 | stop |
| unparseable_number | valid values | block | 0 | stop |
| year_range | valid values | block | 0 | stop |
| unknown_season | valid values | block | 0 | stop |
| fact_key_unique | uniqueness | block | 0 | stop |
| invalid_area | valid values | warn | 0 | exclude |
| negative_production | valid values | warn | 0 | exclude |
| duplicate_key | uniqueness | warn | 0 | exclude |
| padded_text | consistency | warn | 246,091 | fix |
| missing_production | completeness | warn | 3,730 | flag |
| zero_production | plausibility | warn | 3,523 | flag |
| non_tonne_unit | consistency | warn | 9,763 | flag |
| aggregate_crop | consistency | warn | 880 | flag |
| yield_outlier | plausibility | warn | 1,368 | flag |
| state_area_spike | consistency | warn | 285 | flag |
| implausible_cereal_yield | plausibility | warn | 7 | flag |
| short_series | completeness | warn | 69,739 | flag |

## missing_key
Rule: State, district, year, season and crop are present. Action: stop. A row with no key belongs to no series.

No failing rows.

## unparseable_number
Rule: Non-empty numbers parse as numbers. Action: stop. Suggests the sender changed the format.

No failing rows.

## year_range
Rule: Year is between 1990 and this year. Action: stop. Out-of-range years mean the file is wrong or shifted.

No failing rows.

## unknown_season
Rule: Season is a known label. Action: stop. A new label needs a mapping decision first.

No failing rows.

## fact_key_unique
Rule: One fact row per district, year, season and crop. Action: stop. Also enforced by the primary key.

No failing rows.

## invalid_area
Rule: Area is present and above zero. Action: exclude. Yield is undefined.

No failing rows.

## negative_production
Rule: Production is not negative. Action: exclude. Physically impossible.

No failing rows.

## duplicate_key
Rule: One source row per key after tidying. Action: exclude. Exact copies are removed; conflicting values cannot be chosen between.

No failing rows.

## padded_text
Rule: Text has no leading or trailing spaces. Action: fix. Unambiguous, and splits series if left.

- state_name=Andaman And Nicobar Islands, district_name=Nicobars, crop_year=2000, season=Kharif, crop=Arecanut, area_ha=1254.0, production=2000.0
- state_name=Andaman And Nicobar Islands, district_name=Nicobars, crop_year=2000, season=Kharif, crop=Other Kharif Pulses, area_ha=2.0, production=1.0
- state_name=Andaman And Nicobar Islands, district_name=Nicobars, crop_year=2000, season=Kharif, crop=Rice, area_ha=102.0, production=321.0

## missing_production
Rule: Production is reported. Action: flag. Unknown is not zero.

- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2001, season=Whole Year, crop=Sweet Potato, area_ha=35.0, production=None, yield=None
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2002, season=Whole Year, crop=Dry Chillies, area_ha=3.0, production=None, yield=None
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2008, season=Kharif, crop=Arhar/Tur, area_ha=1.0, production=None, yield=None

## zero_production
Rule: Planted area has some production. Action: flag. Could be total crop failure or a blank entered as 0.

- state_name=Himachal Pradesh, district_name=Kangra, crop_year=1999, season=Kharif, crop=Arhar/Tur, area_ha=2.0, production=0.0, yield=0.0
- state_name=Kerala, district_name=Wayanad, crop_year=2002, season=Whole Year, crop=Bhindi, area_ha=5.0, production=0.0, yield=0.0
- state_name=Kerala, district_name=Wayanad, crop_year=2002, season=Whole Year, crop=Bitter Gourd, area_ha=133.0, production=0.0, yield=0.0

## non_tonne_unit
Rule: Production is in tonnes. Action: flag. Nuts and bales cannot be compared with tonnes.

- state_name=Himachal Pradesh, district_name=Kangra, crop_year=1998, season=Whole Year, crop=Cotton(Lint), area_ha=29.0, production=15.0, yield=0.5172413793103449
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2001, season=Kharif, crop=Cotton(Lint), area_ha=17.0, production=10.0, yield=0.5882352941176471
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2002, season=Kharif, crop=Cotton(Lint), area_ha=15.0, production=9.0, yield=0.6

## aggregate_crop
Rule: Row is a single crop, not a subtotal. Action: flag. Subtotals double count their parts.

- state_name=Gujarat, district_name=Surat, crop_year=1997, season=Whole Year, crop=Pulses Total, area_ha=28500.0, production=188.0, yield=0.006596491228070175
- state_name=Gujarat, district_name=Surat, crop_year=1998, season=Whole Year, crop=Oilseeds Total, area_ha=22800.0, production=30600.0, yield=1.3421052631578947
- state_name=Gujarat, district_name=Surat, crop_year=1998, season=Whole Year, crop=Pulses Total, area_ha=30300.0, production=30300.0, yield=1.0

## yield_outlier
Rule: Yield is under 5x above and 10x below its series median. Action: flag. Likely a unit or typing error, but real failures exist, so nothing is deleted.

- state_name=Himachal Pradesh, district_name=Kangra, crop_year=2010, season=Whole Year, crop=Sugarcane, area_ha=340.0, production=4913.0, yield=14.45
- state_name=Kerala, district_name=Wayanad, crop_year=1997, season=Whole Year, crop=Coconut, area_ha=5278.0, production=13000.0, yield=2.4630541871921183
- state_name=Kerala, district_name=Wayanad, crop_year=2010, season=Whole Year, crop=Sugarcane, area_ha=2.47, production=17.6, yield=7.125506072874494

## state_area_spike
Rule: A state's area for a crop and season is within 5x of normal. Action: flag. A whole state moving at once points to a loading error.

- state_name=Tamil Nadu, district_name=Tuticorin, crop_year=1998, season=Kharif, crop=Small Millets, area_ha=1200.0, production=1000.0, yield=0.8333333333333334
- state_name=Madhya Pradesh, district_name=Khargone, crop_year=2002, season=Whole Year, crop=Turmeric, area_ha=178680.0, production=121715.0, yield=0.6811898365793597
- state_name=Madhya Pradesh, district_name=Khargone, crop_year=2013, season=Rabi, crop=Moong(Green Gram), area_ha=22.0, production=5.0, yield=0.22727272727272727

## implausible_cereal_yield
Rule: Rice and wheat yield at most 10 t/ha. Action: flag. Catches series that are consistently wrong, which a median cannot.

- state_name=Jharkhand, district_name=Pakur, crop_year=2002, season=Autumn, crop=Rice, area_ha=61.81, production=649.45, yield=10.50719948228442
- state_name=Sikkim, district_name=East District, crop_year=2004, season=Kharif, crop=Rice, area_ha=630.0, production=9570.0, yield=15.19047619047619
- state_name=Jharkhand, district_name=Lohardaga, crop_year=2006, season=Autumn, crop=Rice, area_ha=12417.07, production=130064.67, yield=10.474666728946524

## short_series
Rule: Series has at least 10 years of yields. Action: flag. Too little history to set a trigger.

- state_name=Himachal Pradesh, district_name=Kangra, crop_year=1998, season=Kharif, crop=Potato, area_ha=122.0, production=567.0, yield=4.647540983606557
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=1998, season=Kharif, crop=Soyabean, area_ha=66.0, production=70.0, yield=1.0606060606060606
- state_name=Himachal Pradesh, district_name=Kangra, crop_year=1998, season=Rabi, crop=Coriander, area_ha=1.0, production=1.0, yield=1.0

## The three issues that would most distort pricing
Figures come from the 1997-2015 file and should be re-checked if the data changes.

1. **Missing production (3,730 rows).** Without production we cannot calculate a yield, so the row cannot help set a trigger. Treating the gap as zero would invent crop failures. Decision: keep the row with a NULL yield, flag it, and hold it out of pricing until the source explains the gaps.
2. **Zero production (3,523 rows).** A zero may be a real total loss or a blank entered as 0. 86% of them fall in 2002 and 2003, mostly in minor crops, which looks more like missing data than weather. Left in, they would make risk look far higher. Decision: hold them out of pricing and ask the source. This could hide some real losses, so pricing should test the effect of including them.
3. **Non-tonne units (9,763 rows).** Cotton, jute and mesta are in bales and coconut is in nuts (an assumption to confirm), so their yields cannot be compared with tonnes. Decision: flag them and keep each in its own unit. Bales could be converted with confirmed weights; coconut cannot, so it should be priced separately. Conversion is not done yet.

