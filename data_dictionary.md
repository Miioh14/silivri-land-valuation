# Data dictionary (v1.1: 29 features, XGBoost)

Target: `unit_tl_m2 = fiyat_tl / m2` (TL per m2). The model is fitted on log(unit_tl_m2).
Files: `data/regression_dataset.csv` (all columns below, one row per listing), `data/value_points.gpkg` / `.shp` (same table as points, WGS84), `data/training_data.csv` (model inputs before feature engineering). Ilan No, URLs and seller data are not included.

| Variable | Type | Source | Description |
|---|---|---|---|
| lat, lon | float | listing map (manual) | WGS84 parcel location; `coord_check` = VERIFIED (position entered by the team, inside the stated neighbourhood) or APPROX_MAHALLE (neighbourhood-level position: OpenStreetMap centroid plus up to 400 m offset) |
| x, y | float | derived | EPSG:32635 (UTM 35N), metres |
| m2, log_m2 | float | listing | parcel area and its log |
| imar_durumu | text | listing | zoning as stated in the ad |
| imar_villa, imar_konut, imar_tarla, imar_ticari, imar_bag | 0/1 | listing (Imar Durumu) | zoning dummies |
| kaks_emsal, gabari | float | listing | floor-area ratio / height limit; `kaks_missing`, `gabari_missing` = 1 when not stated |
| tapu_durumu, tapu_hisseli | text, 0/1 | listing | title-deed type; 1 = shared title |
| kimden, kimden_owner | text, 0/1 | listing | seller type; 1 = owner |
| ilan_tarihi, listing_age_days | date, int | listing, derived | listing date; days from it to 2026-12-20 |
| fiyat_tl, unit_tl_m2 | float | listing / derived | asking price and label |
| dist_centre_km | float | derived | distance to the approximate Silivri centre (41.074 N, 28.248 E) |
| ndvi, ndbi, mndwi | float | Google Earth Engine, Sentinel-2 SR Harmonized (COPERNICUS/S2_SR_HARMONIZED) | spectral indices of the median of scenes with cloud cover < 20 %, 1 Sep - 15 Dec 2026; 10-20 m; mean in a 100 m circle |
| viirs | float | GEE, NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG | night-time radiance (nW/cm2/sr), mean of the latest 6 monthly images; 463 m |
| elevation, slope | float | GEE, USGS/SRTMGL1_003 | elevation (m) and slope (degrees); 30 m |
| built_s | float | GEE, JRC/GHSL/P2023A/GHS_BUILT_S 2020 | built-up surface (m2 per 100 m cell); 100 m |
| dist_schools_m, dist_hospitals_m, dist_parks_m, dist_main_roads_m, dist_transport_m, dist_coast_m | float (m) | OpenStreetMap (ODbL), via `scripts/osm_features.py` | Euclidean distance (EPSG:32635) to the nearest school (`amenity=school`), hospital/clinic, park (`leisure=park`, 0 inside), motorway/trunk/primary road, public-transport stop (`public_transport=platform/station`, `highway=bus_stop`, `railway=station/halt`) and coastline (`natural=coastline`); 30 m grid. |

The seven Earth Engine layers were exported once as a 30 m raster (`scripts/gee_features.js`) and are stored compressed in `app/gee_layers.npz`; the app and `scripts/train.py` read feature values from it, so no Earth Engine call is made at run time. Outside the raster extent the raster median is used.
ESA WorldCover land cover was not used as a feature. The six OSM distances are computed once by `scripts/osm_features.py` on the same 30 m grid, stored in `app/osm_layers.npz` (uint16 metres) and sampled like the Earth Engine layers, so the app makes no OSM call; outside the grid the raster median is used. `data/osm_features.csv` holds the values at the training points.
