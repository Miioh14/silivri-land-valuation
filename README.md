**Course:** CME434 Geographic Information Systems, Karabük University

**Students:** Mohammad Shhada (2110213634), Mubarak Arafat Mubarak Mutahar (2210213628), Abdallah Ghaith (2210213523)

**Supervisor:** Dr. Öğr. Üyesi Sohaib K. M. Abujayyab
**Hosted app:** [silivri-land-valuation.streamlit.app](https://silivri-land-valuation.streamlit.app/)

**DOI:** [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25439423.svg)](https://doi.org/10.5281/zenodo.25439423)


## Contents
- `app/` – standalone Streamlit decision-support app (`streamlit run app/app.py`); no GEE, OSM or Google API calls at runtime.
- `app/gee_layers.npz`, `app/osm_layers.npz` – Earth Engine and OpenStreetMap feature layers at 30 m, stored locally.
- `scripts/` – dataset build, model training/SHAP/Moran's I/LISA, base model + 30 m grid, GEE (`gee_features.js`) and OSM (`osm_features.py`) feature scripts.
- `data/` – `training_data.csv` (model variables only), `regression_dataset.csv` (29 features), `osm_features.csv`, `value_points.gpkg`/`.shp`, `value_points_public.csv`. No İlan No, URLs or seller data.
- `outputs/` – model comparison, SHAP, LISA map, 30 m land-value and price-index rasters.
- `data_dictionary.md`

## Method (summary)
~300 manually collected sahibinden.com "Satılık Arsa" listings (Silivri, Nov–Dec 2026; no scraping), unit price = price/m². 29 features: listing details, 7 Google Earth Engine layers (NDVI, NDBI, MNDWI, VIIRS, elevation, slope, built-up) and 6 OpenStreetMap distances (schools, hospitals, parks, main roads, transport, coast). Random Forest, XGBoost and LightGBM tuned with spatial block cross-validation (3 km blocks); the deployed model is XGBoost (R² 0.72, RMSE about 5,300 TL/m²). SHAP; Moran's I and LISA; 30 m grid prediction; price index (median = 100).

## Known limitations
Coordinates were entered manually; 146 of 300 are neighbourhood-level (see `coord_check`), so the maps describe neighbourhood-scale patterns, not individual parcels. Prices are asking prices. The Earth Engine and OSM features are in the model (29 features) but did not measurably improve accuracy. OSM distances are Euclidean and OSM tagging is incomplete in places. OSM data © OpenStreetMap contributors (ODbL).

## Run
```
pip install -r requirements.txt
streamlit run app/app.py
```
To rebuild the OSM layers and retrain: `pip install -r requirements-full.txt`, then `python scripts/osm_features.py`, `python scripts/train.py`, `python scripts/make_base.py`.
