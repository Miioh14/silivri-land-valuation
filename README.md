**Course:** CME434 Geographic Information Systems, Karabük University

**Students:** Mohammad Shhada (2110213634), Mubarak Arafat Mubarak Mutahar (2210213628), Abdallah Ghaith (2210213523)

**Supervisor:** Dr. Öğr. Üyesi Sohaib K. M. Abujayyab
**Hosted app:** [silivri-land-valuation.streamlit.app](https://silivri-land-valuation.streamlit.app/)

**DOI:** [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25439423.svg)](https://doi.org/10.5281/zenodo.25439423)


## Contents
- `app/` – standalone Streamlit decision-support app (`streamlit run app/app.py`); no GEE or Google API calls at runtime.
- `scripts/` – dataset build, model training/SHAP/Moran's I/LISA, base model + 30 m grid, GEE (`gee_features.js`) and OSM feature scripts.
- `data/` – `training_data.csv` (model variables only), `value_points.gpkg`, `value_points_public.csv`. No İlan No, URLs or seller data.
- `outputs/` – model comparison, SHAP, LISA map, 30 m land-value and price-index rasters.
- `data_dictionary.md`

## Method (summary)
~300 manually collected sahibinden.com "Satılık Arsa" listings (Silivri, Nov–Dec 2026; no scraping), unit price = price/m². Random Forest, XGBoost and LightGBM tuned with spatial block cross-validation (3 km blocks); SHAP; Moran's I and LISA; 30 m grid prediction; price index (median = 100).

## Known limitations
Coordinates were entered manually; part of them is outside/inaccurate (see `coord_check`). GEE/OSM features are provided as scripts and not yet in model v1. Metro/park scenarios are approximated by distance-to-centre.

## Run
```
pip install -r requirements.txt
streamlit run app/app.py
```
