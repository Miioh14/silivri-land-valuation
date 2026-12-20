"""Distances to OSM features (run locally with internet, then store results locally – the app never calls OSM)."""
import osmnx as ox, geopandas as gpd, pandas as pd
pts = pd.read_csv('data/training_data.csv'); g = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts.lon, pts.lat), crs=4326).to_crs(32635)
place = 'Silivri, Istanbul, Turkey'
tags = {'schools': {'amenity':'school'}, 'hospitals': {'amenity':['hospital','clinic']}, 'parks': {'leisure':'park'},
        'main_roads': {'highway':['motorway','trunk','primary']}, 'transport': {'public_transport':'platform'}, 'coast': {'natural':'coastline'}}
for name, t in tags.items():
    f = ox.features_from_place(place, t).to_crs(32635); u = f.geometry.union_all()
    g[f'dist_{name}_m'] = g.geometry.distance(u)
g.drop(columns='geometry').to_csv('data/osm_features.csv', index=False)
