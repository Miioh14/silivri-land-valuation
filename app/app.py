"""CME434 – GIS and ML-Based Land Parcel Valuation, Silivri (Istanbul). Standalone Streamlit app."""
import json, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd, joblib, folium, streamlit as st
from streamlit_folium import st_folium
import core

HERE = Path(__file__).parent
TITLE = "A GIS and ML-Based Land Parcel Valuation System for Decision Support"
MEMBERS = ["Mohammad Shhada · 2110213634", "Mubarak Arafat Mubarak Mutahar · 2210213628", "Abdallah Ghaith · 2210213523"]
SUPERVISOR = "Dr. Öğr. Üyesi Sohaib K. M. Abujayyab"

st.set_page_config(page_title="Parcel Valuation · Silivri", page_icon="🗺️", layout="wide")
st.markdown("""
<style>
#MainMenu, footer, header [data-testid="stToolbar"] {visibility:hidden}
.block-container {padding-top:1rem; max-width:1250px}
.hero {background:linear-gradient(120deg,#0f2b46 0%,#1d5c8a 100%); color:#fff; padding:18px 26px; border-radius:14px; margin-bottom:14px}
.hero h1 {font-size:1.35rem; margin:0 0 4px 0; font-weight:700; color:#fff}
.hero .sub {font-size:.82rem; opacity:.85}
.chips span {display:inline-block; background:rgba(255,255,255,.14); border-radius:999px; padding:2px 11px; margin:6px 6px 0 0; font-size:.76rem}
.disc {font-size:.72rem; color:#8a97a6; text-align:center; margin-top:18px}
[data-testid="stMetric"] {background:#f4f8fb; border:1px solid #e1eaf1; border-radius:12px; padding:12px 16px}
[data-testid="stMetricValue"] {font-size:1.5rem; color:#0f2b46}
[data-testid="stMetricLabel"] {color:#5d6f80}
section[data-testid="stSidebar"] {background:#f1f5f9}
section[data-testid="stSidebar"] * {color:#0f2b46}
.stApp {background:#ffffff}
</style>""", unsafe_allow_html=True)

def header(page):
    chips = "".join(f"<span>{m}</span>" for m in MEMBERS)
    st.markdown(f"""<div class="hero"><h1>{TITLE}</h1>
      <div class="sub">CME434 Geographic Information Systems · Karabük University · Supervisor: {SUPERVISOR}</div>
      <div class="chips">{chips}</div></div>""", unsafe_allow_html=True)
    st.markdown(f"### {page}")

def footer():
    st.markdown('<div class="disc">Guidance only – not an official appraisal.</div>', unsafe_allow_html=True)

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

PAGES = ["📍  Predict", "⚖️  Fair price", "🔎  Search", "🧪  Scenarios", "🌡️  Price index", "⬆️  Upload & retrain"]
page = st.sidebar.radio("Menu", PAGES, label_visibility="collapsed")
st.sidebar.markdown(f"**Model {hist[-1]['version']}** · {hist[-1]['trained'][:10]}  \nR² {hist[-1]['R2']} · RMSE {hist[-1]['RMSE']:.0f} · n {hist[-1]['n']}")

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

if page == PAGES[0]:
    header("Click the map to predict")
    m2, imar, kaks, gab, hs = parcel_inputs("a")
    mp = folium.Map([41.10, 28.20], zoom_start=10, tiles="OpenStreetMap")
    for _, r in data.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=4, color=COL[r.value_class], fill=True, fill_opacity=.8, weight=1,
            popup=f"{r.unit_tl_m2:,.0f} TL/m² · {r.m2:.0f} m² · {r.imar_durumu}").add_to(mp)
    out = st_folium(mp, height=520, width=None, returned_objects=["last_clicked"])
    if out and out.get("last_clicked"):
        lat, lon = out["last_clicked"]["lat"], out["last_clicked"]["lng"]; p = predict_one(lat, lon, m2, imar, kaks, gab, hs)
        c = st.columns(3); c[0].metric("Unit price", f"{p:,.0f} TL/m²"); c[1].metric("Total", f"{p*m2:,.0f} TL"); c[2].metric("Location", f"{lat:.4f}, {lon:.4f}")
        near = data.assign(km=np.hypot(data.lat - lat, data.lon - lon) * 100).nsmallest(5, "km")
        st.dataframe(near[["unit_tl_m2", "m2", "imar_durumu", "km"]].round(1).rename(columns={"unit_tl_m2": "TL/m²", "km": "km away"}), hide_index=True)
    footer()

elif page == PAGES[1]:
    header("Is the asking price fair?")
    lat, lon = latlon("b"); ask = st.number_input("Asking price (TL)", 100000, 500_000_000, 5_000_000, 50_000)
    m2, imar, kaks, gab, hs = parcel_inputs("b")
    p = predict_one(lat, lon, m2, imar, kaks, gab, hs); cls = core.fair_price_class(ask / m2, p)
    c = st.columns(3); c[0].metric("Model price", f"{p:,.0f} TL/m²"); c[1].metric("Asking price", f"{ask/m2:,.0f} TL/m²")
    c[2].metric("Verdict (±15 %)", {"Underpriced": "🟢 Underpriced", "Fair": "🔵 Fair", "Overpriced": "🔴 Overpriced"}[cls])
    footer()

elif page == PAGES[2]:
    header("Search & filter")
    c = st.columns(4)
    bmax = c[0].number_input("Max budget (TL)", 0, 1_000_000_000, 20_000_000, 500_000)
    amin, amax = c[1].slider("Area m²", 50, 12000, (200, 3000))
    imars = c[2].multiselect("İmar", sorted(data.imar_durumu.dropna().unique()))
    vcl = c[3].multiselect("Value class", ["Low", "Medium", "High"])
    r = data[(data.fiyat_tl <= bmax) & data.m2.between(amin, amax)]
    if imars: r = r[r.imar_durumu.isin(imars)]
    if vcl: r = r[r.value_class.isin(vcl)]
    cols = ["lat", "lon", "m2", "fiyat_tl", "unit_tl_m2", "imar_durumu", "value_class"]
    st.markdown(f"**{len(r)}** listings")
    st.dataframe(r[cols].round(4), hide_index=True, height=420)
    st.download_button("⬇️ Download CSV", r[cols].to_csv(index=False).encode("utf-8-sig"), "search_results.csv")
    footer()

elif page == PAGES[3]:
    header("What-if scenarios")
    lat, lon = latlon("s"); m2, imar, kaks, gab, hs = parcel_inputs("s")
    c = st.columns(3)
    k2 = c[0].number_input("New Kaks", 0.0, 3.0, min(kaks + 0.25, 3.0), 0.05)
    g2 = c[1].number_input("New Gabari m", 0.0, 40.0, gab, 0.5)
    shift = c[2].slider("New metro / park: km closer to centre", 0.0, 10.0, 0.0, 0.5)
    tm = None
    if core.OSM_AVAILABLE:
        cur = float(core.row_features(lat, lon, m2, imar, kaks, gab)["dist_transport_m"].iloc[0])
        tm = st.slider(f"New transport stop: distance to nearest stop (m) - now {cur:,.0f} m", 0, int(max(cur, 100)), int(cur), 50)
    base = predict_one(lat, lon, m2, imar, kaks, gab, hs); sc = predict_one(lat, lon, m2, imar, k2, g2, hs, dist_shift=-shift, transport_m=tm)
    c = st.columns(3); c[0].metric("Baseline", f"{base:,.0f} TL/m²"); c[1].metric("Scenario", f"{sc:,.0f} TL/m²", f"{(sc/base-1)*100:+.1f} %"); c[2].metric("Total change", f"{(sc-base)*m2:+,.0f} TL")
    footer()

elif page == PAGES[4]:
    header("Price index (median = 100)")
    meta = json.load(open(HERE / "overlay_meta.json")); mp = folium.Map([41.15, 28.2], zoom_start=10, tiles="OpenStreetMap")
    folium.raster_layers.ImageOverlay(str(HERE / "price_index_overlay.png"), bounds=meta["bounds"], opacity=0.7).add_to(mp)
    mp.get_root().html.add_child(folium.Element('<div style="position:fixed;bottom:28px;left:28px;z-index:9999;background:#fff;padding:10px 14px;'
        'font-size:12px;border-radius:8px;box-shadow:0 1px 6px #0003"><b>Price index</b><br>'
        '<span style="color:#2c7bb6">■</span> &lt; 80 low<br><span style="color:#e0a100">■</span> 80–120 medium<br><span style="color:#d7191c">■</span> &gt; 120 high</div>'))
    st_folium(mp, height=560, width=None, returned_objects=[])
    c = st.columns(2)
    for col, f in zip(c, ["price_index_30m.tif", "land_value_30m.tif"]):
        p = HERE.parent / "outputs" / f
        if p.exists(): col.download_button(f"⬇️ {f}", p.read_bytes(), f)
    footer()

else:
    header("Upload new data & retrain")
    c = st.columns([1, 3])
    c[0].download_button("⬇️ CSV template", pd.DataFrame(columns=core.TEMPLATE_COLS).to_csv(index=False).encode("utf-8-sig"), "upload_template.csv")
    up = c[1].file_uploader("CSV or GeoJSON", type=["csv", "geojson", "json"], label_visibility="collapsed")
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
                st.success(f"{len(clean)} valid rows"); st.dataframe(clean.head(8), hide_index=True)
                if st.button("Retrain model", type="primary"):
                    base = pd.read_csv(HERE / "train_current.csv"); new = core.add_features(clean)
                    allx = pd.concat([base, new], ignore_index=True)[base.columns.union(new.columns)]
                    before = hist[-1]; cv = core.spatial_cv(allx); m2_ = core.train(allx)
                    meta = dict(version=f"v{len(hist)+1}", trained=dt.datetime.now().isoformat(timespec="seconds"), n=cv["n"], R2=round(cv["R2"], 3), RMSE=round(cv["RMSE"]), algo=core.ALGO)
                    joblib.dump(m2_, HERE / "model.joblib"); hist.append(meta); json.dump(hist, open(HERE / "model_history.json", "w"), indent=1); allx.to_csv(HERE / "train_current.csv", index=False)
                    st.session_state.update(model=m2_, hist=hist, data=allx); load_state.clear()
                    st.table(pd.DataFrame([before, meta])[["version", "trained", "n", "R2", "RMSE"]].assign(stage=["before", "after"]).set_index("stage"))
    st.markdown("**Model history**"); st.dataframe(pd.DataFrame(hist), hide_index=True)
    footer()
