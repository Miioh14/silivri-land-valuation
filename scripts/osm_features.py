"""OSM accessibility features -> 30 m distance rasters stored locally (the app never calls OSM).

Run ONCE on a computer with internet, from the repository root:

    pip install osmnx geopandas rasterio scipy
    python scripts/osm_features.py

What it does
  1. Downloads six OSM feature classes for the study-area bounding box (grid of app/gee_layers.npz + 3 km margin)
     and caches them in data/osm_raw/*.gpkg (re-runs are offline; delete the folder to refresh).
  2. Rasterises each class on the SAME 30 m grid as the Earth Engine layers and computes the Euclidean distance
     to the nearest feature (metres, EPSG:32635).
  3. Writes app/osm_layers.npz (uint16 metres, 6 layers) and data/osm_features.csv (value at every training point).

After it has run, `core.py` detects app/osm_layers.npz automatically and the model uses 29 features
(23 + 6 OSM). Then run:  python scripts/train.py  and  python scripts/make_base.py
"""
import sys, json, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'osm_raw'
OUT = ROOT / 'app' / 'osm_layers.npz'
CRS = 32635
MARGIN_M = 3000          # features just outside the grid still count for cells near its edge
MAX_M = 65535            # uint16 ceiling (65 km, far beyond the study area)

# feature name -> OSM tag filter (osmnx syntax; keys are OR-ed)
CLASSES = {
    'dist_schools_m':    {'amenity': 'school'},
    'dist_hospitals_m':  {'amenity': ['hospital', 'clinic']},
    'dist_parks_m':      {'leisure': 'park'},
    'dist_main_roads_m': {'highway': ['motorway', 'trunk', 'primary']},
    'dist_transport_m':  {'public_transport': ['platform', 'station'], 'highway': 'bus_stop', 'railway': ['station', 'halt']},
    'dist_coast_m':      {'natural': 'coastline'},
}


def grid():
    """Same grid as the Earth Engine layers: origin = (x_min, y_max, resolution), shape (rows, cols)."""
    z = np.load(ROOT / 'app' / 'gee_layers.npz')
    x0, y1, res = (float(v) for v in z['origin'])
    _, rows, cols = z['layers'].shape
    return x0, y1, res, rows, cols


def download(name, tags, bounds_wgs84):
    """OSM features of one class as a GeoDataFrame in EPSG:32635 (cached in data/osm_raw/)."""
    import geopandas as gpd
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / f'{name}.gpkg'
    if f.exists():
        return gpd.read_file(f).to_crs(CRS)
    import osmnx as ox
    w, s, e, n = bounds_wgs84
    g = ox.features_from_bbox(bbox=(w, s, e, n), tags=tags)     # osmnx >= 2.0: (left, bottom, right, top)
    g = g[g.geometry.notna() & ~g.geometry.is_empty][['geometry']].reset_index(drop=True)
    if g.empty:
        raise SystemExit(f'OSM returned no features for {name} {tags}: check the connection / tags, nothing was written.')
    g.set_crs(4326, allow_override=True).to_file(f, driver='GPKG')
    return g.set_crs(4326, allow_override=True).to_crs(CRS)


def distance_layer(geoms, x0, y1, res, rows, cols, margin_cells):
    """Distance (m) from every grid cell centre to the nearest rasterised feature."""
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    from scipy.ndimage import distance_transform_edt
    R, C = rows + 2 * margin_cells, cols + 2 * margin_cells
    tr = from_origin(x0 - margin_cells * res, y1 + margin_cells * res, res, res)
    mask = rasterize(((g, 1) for g in geoms if g is not None and not g.is_empty), out_shape=(R, C), transform=tr,
                     fill=0, all_touched=True, dtype='uint8').astype(bool)
    if not mask.any():
        raise SystemExit('No feature falls on the grid.')
    d = distance_transform_edt(~mask, sampling=res)
    return d[margin_cells:margin_cells + rows, margin_cells:margin_cells + cols]


def main():
    import pandas as pd
    from pyproj import Transformer
    x0, y1, res, rows, cols = grid()
    inv = Transformer.from_crs(CRS, 4326, always_xy=True)
    w, s = inv.transform(x0 - MARGIN_M, y1 - rows * res - MARGIN_M)
    e, n = inv.transform(x0 + cols * res + MARGIN_M, y1 + MARGIN_M)
    margin_cells = int(MARGIN_M / res)
    layers, names = [], list(CLASSES)
    for name, tags in CLASSES.items():
        g = download(name, tags, (w, s, e, n))
        d = distance_layer(g.geometry.values, x0, y1, res, rows, cols, margin_cells)
        layers.append(np.clip(np.rint(d), 0, MAX_M).astype('uint16'))
        print(f'{name:18s} features={len(g):5d}  median dist on grid={np.median(d):7.0f} m  max={d.max():7.0f} m')
    L = np.stack(layers)
    np.savez_compressed(OUT, layers=L, origin=np.array([x0, y1, res]), names=np.array(names),
                        source='OpenStreetMap contributors (ODbL)', date=dt.date.today().isoformat())
    print(f'wrote {OUT.relative_to(ROOT)}  {OUT.stat().st_size/1e6:.1f} MB')
    # value at each training point (same sampling as the app)
    sys.path.insert(0, str(ROOT / 'app'))
    import core
    t = pd.read_csv(ROOT / 'data' / 'training_data.csv')
    x, y = core._T.transform(t.lon.values, t.lat.values)
    v = core.sample_osm(x, y, force_reload=True)
    out = t[['lat', 'lon']].copy()
    for k in names: out[k] = v[k]
    out.to_csv(ROOT / 'data' / 'osm_features.csv', index=False)
    print(out[names].describe().round(0).to_string())


if __name__ == '__main__':
    main()
