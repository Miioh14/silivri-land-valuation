// Run in the Google Earth Engine Code Editor (your own account). Export -> CSV, then merge by lat/lon.
// 1) Upload value_points.gpkg-derived table (lat, lon, id) as an asset, or paste points below.
var pts = ee.FeatureCollection('users/YOUR_USER/value_points');           // TODO: your asset
var aoi = pts.geometry().bounds().buffer(3000);
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(aoi)
  .filterDate('2026-09-01','2026-12-15').filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE',20)).median();
var ndvi = s2.normalizedDifference(['B8','B4']).rename('ndvi');
var ndbi = s2.normalizedDifference(['B11','B8']).rename('ndbi');
var mndwi = s2.normalizedDifference(['B3','B11']).rename('mndwi');
var viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG').filterDate('2026-06-01','2026-12-01').select('avg_rad').mean().rename('viirs');
var dem = ee.Image('USGS/SRTMGL1_003'); var elev = dem.rename('elevation'); var slope = ee.Terrain.slope(dem).rename('slope');
var lc = ee.ImageCollection('ESA/WorldCover/v200').first().rename('landcover');
var bu = ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/2020').rename('built_s');
var stack = ndvi.addBands([ndbi,mndwi,viirs,elev,slope,lc,bu]);
var out = stack.reduceRegions({collection: pts, reducer: ee.Reducer.mean(), scale: 30});
Export.table.toDrive({collection: out, description: 'gee_features', fileFormat: 'CSV'});
// Sentinel-2 RGB figure for the report (annotate the date):
Map.addLayer(s2.clip(aoi), {bands:['B4','B3','B2'], min:0, max:3000}, 'Sentinel-2 RGB (Sep-Dec 2026 median)');
