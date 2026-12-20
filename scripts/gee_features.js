// Google Earth Engine Code Editor. Exports the 7 remote-sensing layers once as a 30 m GeoTIFF (EPSG:32635).
// The app reads app/gee_layers.npz (a compressed copy of this raster) and never calls Earth Engine at run time.
// Upload (id, lat, lon) of the sample points as an asset (x column = lon, y column = lat) to get the study-area extent.
var pts = ee.FeatureCollection('projects/sound-psyche-518215-d8/assets/value_points');
var region = pts.geometry().bounds().buffer(1500);
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').filterBounds(region)
  .filterDate('2026-09-01','2026-12-15').filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE',20)).median();
var dem = ee.Image('USGS/SRTMGL1_003');
var viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG').sort('system:time_start', false).limit(6).select('avg_rad').mean();
var bu = ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/2020').select('built_surface');
var names = ['ndvi','ndbi','mndwi','viirs','elevation','slope','built_s'];
var stack = ee.Image.cat([
  s2.normalizedDifference(['B8','B4']), s2.normalizedDifference(['B11','B8']), s2.normalizedDifference(['B3','B11']),
  viirs, dem, ee.Terrain.slope(dem), bu]).rename(names);
var smooth = stack.reduceNeighborhood(ee.Reducer.mean(), ee.Kernel.circle(100,'meters')).rename(names).float();  // mean in a 100 m circle
Export.image.toDrive({image: smooth, description: 'gee_layers_30m', region: region.bounds(),
  scale: 30, crs: 'EPSG:32635', fileFormat: 'GeoTIFF', maxPixels: 1e9});
Map.addLayer(s2.clip(region), {bands:['B4','B3','B2'], min:0, max:3000}, 'Sentinel-2 RGB median Sep-Dec 2026');
