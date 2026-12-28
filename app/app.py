"""CME434 – GIS and ML-Based Land Parcel Valuation, Silivri (Istanbul). Standalone Streamlit app."""
import json, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, joblib, folium, streamlit as st
from streamlit_folium import st_folium
import core, ui

HERE = Path(__file__).parent
TITLE = "A GIS and ML-Based Land Parcel Valuation System for Decision Support"
MEMBERS = ["Mohammad Shhada · 2110213634", "Mubarak Arafat Mubarak Mutahar · 2210213628", "Abdallah Ghaith · 2210213523"]
SUPERVISOR = "Dr. Öğr. Üyesi Sohaib K. M. Abujayyab"

st.set_page_config(page_title="Silivri Land Value", page_icon="🗺️", layout="wide")
ui.inject()

LEADS = {
    "Predict": "Describe the parcel, then click anywhere on the map. The model returns a price per m² for that exact spot.",
    "Fair price": "Enter a location, the parcel details and the asking price. We compare it with the model estimate and show where it falls.",
    "Search": "Filter the 300 collected listings by budget, area, zoning and value class, then download the result.",
    "Scenarios": "Change the zoning rights or the distance to transport and see how the estimated price moves.",
    "Price index": "A 30 m map of relative land value for one reference parcel. 100 is the median across Silivri.",
    "Upload & retrain": "Add new listings, check them, and retrain the model. The table below shows how the score changes.",
}

def header(page):
    ui.header(TITLE, LEADS[page], page)

def footer():
    st.markdown('<div class="disc">Guidance only – not an official appraisal. Prices are asking prices from public listings.</div>', unsafe_allow_html=True)

@st.cache_resource
def load_state():
    hist = json.load(open(HERE / "model_history.json"))
    data = pd.read_csv(HERE / "train_current.csv")
    if core.OSM_AVAILABLE and not set(core.OSM_FEATS) <= set(data.columns):
        data = core.add_features(data)            # OSM columns for a training table saved before the OSM layers existed
    try:
        model = joblib.load(HERE / "model.joblib")
        ok = list(getattr(model, "feature_names_in_", [])) == core.FEATS
    except Exception:           # saved with another library version
        model, ok = None, False
    if not ok:                  # model trained on another feature set (e.g. 23 features, OSM layers added later) -> rebuild
        cv = core.spatial_cv(data); model = core.train(data)
        hist = hist + [dict(version=f"v{len(hist)+1}", trained=dt.datetime.now().isoformat(timespec="seconds"), n=cv["n"],
                            R2=round(cv["R2"], 3), RMSE=round(cv["RMSE"]), algo=core.ALGO)]
        try: joblib.dump(model, HERE / "model.joblib"); json.dump(hist, open(HERE / "model_history.json", "w"), indent=1); data.to_csv(HERE / "train_current.csv", index=False)
        except OSError: pass
    return model, hist, data
if "model" not in st.session_state:
    m, h, d = load_state(); st.session_state.update(model=m, hist=h, data=d)
model, hist, data = st.session_state.model, st.session_state.hist, st.session_state.data
q = data.unit_tl_m2.quantile([1/3, 2/3]).values
data = data.assign(value_class=[core.value_class(u, q) for u in data.unit_tl_m2])

PAGES = ["Predict", "Fair price", "Search", "Scenarios", "Price index", "Upload & retrain"]
ui.sidebar(hist, MEMBERS, SUPERVISOR, TITLE)
page = st.sidebar.radio("Menu", PAGES, label_visibility="collapsed")
ui.sidebar_foot(hist, MEMBERS, SUPERVISOR)

def parcel_inputs(key):
    c = st.columns(5)
    m2 = c[0].number_input("Area m²", 50, 12000, 500, key=key+"m2")
    imar = c[1].selectbox("İmar", ["Villa", "Konut", "Ticari + Konut", "Tarla", "Bağ & Bahçe"], key=key+"im")
    kaks = c[2].number_input("Kaks", 0.0, 3.0, 0.5, 0.05, key=key+"k")
    gab = c[3].number_input("Gabari m", 0.0, 40.0, 6.5, 0.5, key=key+"g")
    hs = c[4].checkbox("Hisseli tapu", key=key+"h")
    return m2, imar, kaks, gab, hs

def latlon(key, la=41.10, lo=28.25):
    c = st.columns(2)
    return (c[0].number_input("Latitude", 41.0, 41.7, la, 0.001, format="%.5f", key=key+"la"),
            c[1].number_input("Longitude", 27.8, 28.6, lo, 0.001, format="%.5f", key=key+"lo"))

def predict_one(lat, lon, m2, imar, kaks, gab, hs=False, dist_shift=0.0, transport_m=None):
    f = core.row_features(lat, lon, m2, imar, kaks, gab, int(hs))
    f["dist_centre_km"] = (f.dist_centre_km + dist_shift).clip(lower=0)
    if transport_m is not None and "dist_transport_m" in f: f["dist_transport_m"] = transport_m   # what-if: a new stop at this distance
    return float(core.predict(model, f)[0])

COL = {"Low": "#2c7bb6", "Medium": "#e0a100", "High": "#d7191c"}
LEGEND = ('<div class="legend"><span><i style="background:#2c7bb6"></i>Low (under 80)</span>'
          '<span><i style="background:#e0a100"></i>Medium (80–120)</span><span><i style="background:#d7191c"></i>High (over 120)</span></div>')
TILES = "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
ATTR = "© OpenStreetMap contributors © CARTO"

if page == "Predict":
    header(page)
    ui.section("Describe the parcel", 1)
    m2, imar, kaks, gab, hs = parcel_inputs("a")
    ui.section("Click the map to value a location", 2)
    mp = folium.Map([41.10, 28.20], zoom_start=10, tiles=TILES, attr=ATTR)
    for _, r in data.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=4, color=COL[r.value_class], fill=True, fill_opacity=.8, weight=1,
            popup=f"{r.unit_tl_m2:,.0f} TL/m² · {r.m2:.0f} m² · {r.imar_durumu}").add_to(mp)
    out = st_folium(mp, height=520, width=None, returned_objects=["last_clicked"])
    st.markdown(f'<div class="legend"><span>Dots are the 300 listings, coloured by value class:</span></div>' + LEGEND, unsafe_allow_html=True)
    if out and out.get("last_clicked"):
        lat, lon = out["last_clicked"]["lat"], out["last_clicked"]["lng"]; p = predict_one(lat, lon, m2, imar, kaks, gab, hs)
        ui.section("Result", 3)
        ui.valuation(p, p * m2, lat, lon)
        near = data.assign(km=np.hypot(data.lat - lat, data.lon - lon) * 100).nsmallest(5, "km")
        ui.section("Five nearest listings")
        st.dataframe(near[["unit_tl_m2", "m2", "imar_durumu", "km"]].round(1).rename(columns={"unit_tl_m2": "TL/m²", "km": "km away"}), hide_index=True)
        rec = pd.DataFrame([dict(lat=round(lat, 5), lon=round(lon, 5), m2=m2, imar=imar, kaks=kaks, gabari=gab, unit_tl_m2=round(p), total_tl=round(p * m2))])
        st.download_button("Save this valuation (CSV)", rec.to_csv(index=False).encode("utf-8-sig"), "valuation.csv")
    else:
        ui.empty("No location selected yet", "Click a point on the map above. The estimate appears here with the nearest listings.")
    footer()

elif page == "Fair price":
    header(page)
    ui.section("Location", 1)
    lat, lon = latlon("b")
    ui.section("Parcel and asking price", 2)
    ask = st.number_input("Asking price (TL)", 100000, 500_000_000, 5_000_000, 50_000)
    m2, imar, kaks, gab, hs = parcel_inputs("b")
    p = predict_one(lat, lon, m2, imar, kaks, gab, hs); cls = core.fair_price_class(ask / m2, p)
    ui.section("Verdict", 3)
    ui.verdict(cls, ask / m2, p)
    c = st.columns(3)
    c[0].markdown(ui.stat("Model price", f"{p:,.0f}", unit="TL/m²"), unsafe_allow_html=True)
    c[1].markdown(ui.stat("Asking price", f"{ask/m2:,.0f}", unit="TL/m²"), unsafe_allow_html=True)
    c[2].markdown(ui.stat("Difference on the total", f"{ask - p*m2:+,.0f}", unit="TL", sub="asking minus model"), unsafe_allow_html=True)
    footer()

elif page == "Search":
    header(page)
    ui.section("Filters")
    c = st.columns(4)
    bmax = c[0].number_input("Max budget (TL)", 0, 1_000_000_000, 20_000_000, 500_000)
    amin, amax = c[1].slider("Area m²", 50, 12000, (200, 3000))
    imars = c[2].multiselect("İmar", sorted(data.imar_durumu.dropna().unique()))
    vcl = c[3].multiselect("Value class", ["Low", "Medium", "High"])
    r = data[(data.fiyat_tl <= bmax) & data.m2.between(amin, amax)]
    if imars: r = r[r.imar_durumu.isin(imars)]
    if vcl: r = r[r.value_class.isin(vcl)]
    cols = ["lat", "lon", "m2", "fiyat_tl", "unit_tl_m2", "imar_durumu", "value_class"]
    ui.section("Results")
    k = st.columns(3)
    k[0].markdown(ui.stat("Listings found", f"{len(r)}", sub=f"of {len(data)}"), unsafe_allow_html=True)
    k[1].markdown(ui.stat("Median price", f"{r.unit_tl_m2.median():,.0f}" if len(r) else "–", unit="TL/m²"), unsafe_allow_html=True)
    k[2].markdown(ui.stat("Median area", f"{r.m2.median():,.0f}" if len(r) else "–", unit="m²"), unsafe_allow_html=True)
    if len(r):
        st.dataframe(r[cols].round(4), hide_index=True, height=420)
        st.download_button("Download results (CSV)", r[cols].to_csv(index=False).encode("utf-8-sig"), "search_results.csv")
    else:
        ui.empty("No listing matches these filters", "Raise the budget or widen the area range.", "search")
    footer()

elif page == "Scenarios":
    header(page)
    ui.section("Parcel", 1)
    lat, lon = latlon("s"); m2, imar, kaks, gab, hs = parcel_inputs("s")
    ui.section("Change something", 2)
    c = st.columns(3)
    k2 = c[0].number_input("New Kaks", 0.0, 3.0, min(kaks + 0.25, 3.0), 0.05)
    g2 = c[1].number_input("New Gabari m", 0.0, 40.0, gab, 0.5)
    shift = c[2].slider("New metro / park: km closer to centre", 0.0, 10.0, 0.0, 0.5)
    tm = None
    if core.OSM_AVAILABLE:
        cur = float(core.row_features(lat, lon, m2, imar, kaks, gab)["dist_transport_m"].iloc[0])
        tm = st.slider(f"New transport stop: distance to nearest stop (m) – now {cur:,.0f} m", 0, int(max(cur, 100)), int(cur), 50)
    base = predict_one(lat, lon, m2, imar, kaks, gab, hs); sc = predict_one(lat, lon, m2, imar, k2, g2, hs, dist_shift=-shift, transport_m=tm)
    ui.section("Effect on price", 3)
    c = st.columns(3)
    c[0].markdown(ui.stat("Baseline", f"{base:,.0f}", unit="TL/m²"), unsafe_allow_html=True)
    c[1].markdown(ui.stat("Scenario", f"{sc:,.0f}", unit="TL/m²", sub=ui.delta_chip((sc / base - 1) * 100)), unsafe_allow_html=True)
    c[2].markdown(ui.stat("Total change", f"{(sc-base)*m2:+,.0f}", unit="TL"), unsafe_allow_html=True)
    footer()

elif page == "Price index":
    header(page)
    meta = json.load(open(HERE / "overlay_meta.json")); mp = folium.Map([41.15, 28.2], zoom_start=10, tiles=TILES, attr=ATTR)
    folium.raster_layers.ImageOverlay(str(HERE / "price_index_overlay.png"), bounds=meta["bounds"], opacity=0.72).add_to(mp)
    st_folium(mp, height=560, width=None, returned_objects=[])
    st.markdown(LEGEND, unsafe_allow_html=True)
    ui.section("Download the rasters")
    c = st.columns(2)
    for col, f in zip(c, ["price_index_30m.tif", "land_value_30m.tif"]):
        p = HERE.parent / "outputs" / f
        if p.exists(): col.download_button(f"{f}", p.read_bytes(), f)
    footer()

else:
    header(page)
    ui.section("Get the template", 1)
    st.download_button("Download CSV template", pd.DataFrame(columns=core.TEMPLATE_COLS).to_csv(index=False).encode("utf-8-sig"), "upload_template.csv")
    ui.section("Upload your file", 2)
    up = st.file_uploader("CSV or GeoJSON", type=["csv", "geojson", "json"], label_visibility="collapsed")
    if up:
        try:
            if up.name.endswith("csv"): raw = pd.read_csv(up)
            else:
                import geopandas as gpd; g = gpd.read_file(up); raw = pd.DataFrame(g.drop(columns="geometry")); raw["lon"], raw["lat"] = g.geometry.x, g.geometry.y
        except Exception as e: raw = None; st.error(f"Could not read file: {e}")
        if raw is not None:
            clean, errs = core.validate(raw)
            for e in errs: st.error(e)
            if clean is not None and len(clean):
                ui.section("Check and retrain", 3)
                st.success(f"{len(clean)} valid rows"); st.dataframe(clean.head(8), hide_index=True)
                if st.button("Retrain model", type="primary"):
                    base = pd.read_csv(HERE / "train_current.csv"); new = core.add_features(clean)
                    allx = pd.concat([base, new], ignore_index=True)[base.columns.union(new.columns)]
                    before = hist[-1]; cv = core.spatial_cv(allx); m2_ = core.train(allx)
                    meta = dict(version=f"v{len(hist)+1}", trained=dt.datetime.now().isoformat(timespec="seconds"), n=cv["n"], R2=round(cv["R2"], 3), RMSE=round(cv["RMSE"]), algo=core.ALGO)
                    joblib.dump(m2_, HERE / "model.joblib"); hist.append(meta); json.dump(hist, open(HERE / "model_history.json", "w"), indent=1); allx.to_csv(HERE / "train_current.csv", index=False)
                    st.session_state.update(model=m2_, hist=hist, data=allx); load_state.clear()
                    st.table(pd.DataFrame([before, meta])[["version", "trained", "n", "R2", "RMSE"]].assign(stage=["before", "after"]).set_index("stage"))
    ui.section("Model history")
    st.dataframe(pd.DataFrame(hist), hide_index=True)
    footer()
