# Geospatial findings

## Matching
- 650 of 652 crop-data districts were matched to a boundary polygon (570 exact, 49 by a reviewed rename table, 31 by strict fuzzy match).
- 2 were left unmatched on purpose: Karbi Anglong and Warangal, because each was split into several districts.
- 85 of the 735 boundary polygons have no district in the crop data. These are mostly districts created after the data was collected (1997-2015).

## Rice layer, 2010-2014
- 573 of 735 polygons have a rice yield (tonnes per hectare); the rest are grey on the map.
- 77 matched districts have no usable rice records in these years, mostly places that do not grow rice. 85 polygons have no crop-data district at all.
- 64 polygons rest on a single year of data, so their value is less reliable. The `n_years` column in the GeoPackage shows this.
- The 2010-2014 window follows the assignment; the crop data runs to 2015.

## Crop area against land area (`reports/area_check.csv`)
- 335 of 34,821 district-seasons report more crop area than the district's land area. 56 districts are affected.
- Most of the large cases are districts that were later split into smaller ones (for example Mahbubnagar, Karimnagar, Medak, Firozepur, Durg, Raipur). The crop data describes the old, larger district, while the boundary file shows today's smaller polygon with the same name. I believe this explains most flags, but I have not checked each district.
- Mahe (Puducherry) reports about 16 times its land area in 2000. The territory is tiny, so this looks like a data error. I have not investigated further.
- A ratio slightly above 1 can be legitimate (two crops on one plot in a season).

## Limits
- Boundaries are today's, simplified, from geoBoundaries. Crop data covers 1997-2015, so renamed and split districts do not line up exactly.
- Land areas come from simplified polygons, so they are approximate.
- The rename table was drafted with AI help and only partly verified (see the README).
