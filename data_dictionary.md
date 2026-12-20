# Data dictionary (model v1)

Target: `unit_tl_m2 = fiyat_tl / m2` (TL per m²). Model is fitted on log(unit_tl_m2).

| Variable | Type | Source | Description |
|---|---|---|---|
| lat, lon | float | listing map (manual) | WGS84 parcel location; quality flag `coord_check` (VERIFIED / NEEDS_FIX / CHECK_FAR_FROM_MAHALLE) |
| x, y | float | derived | EPSG:32635 (UTM 35N) metres |
| m2, log_m2 | float | listing | parcel area and its log |
| imar_villa/konut/tarla/ticari/bag | 0/1 | listing (İmar Durumu) | zoning dummies |
| kaks_emsal, gabari | float | listing | floor-area ratio / height limit; `*_missing` flags when not stated |
| tapu_hisseli | 0/1 | listing | shared title deed |
| kimden_owner | 0/1 | listing | 1 = seller is the owner |
| listing_age_days | int | derived | days between listing date and 2026-12-20 |
| dist_centre_km | float | derived | distance to approx. Silivri centre (41.074 N, 28.248 E) |
| fiyat_tl, unit_tl_m2 | float | listing / derived | asking price and label |

Planned (scripts provided, run by the team): NDVI, NDBI, MNDWI, VIIRS, elevation, slope, land cover, built-up (`scripts/gee_features.js`, Sentinel-2 SR Harmonized 10–20 m, SRTM 30 m, VIIRS 463 m, ESA WorldCover 10 m, GHSL 100 m) and OSM distances to schools, hospitals, parks, main roads, transport, coast (`scripts/osm_features.py`).
Raw listing records, İlan No and URLs are **not** included in this repository.
Reviewed by Abdallah Ghaith
Reviewed by Mubarak Arafat Mubarak Mutahar
