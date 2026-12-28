"""Visual layer of the app: design tokens, custom icons and small HTML components.
Nothing in here touches the model or the data; app.py calls these helpers for presentation only."""
import urllib.parse
import streamlit as st

# ---------------------------------------------------------------- icons (24 x 24 grid, 1.75 stroke, round caps)
_I = {
    "logo": '<path d="M4 14 8 5l9-1 3 8-6 8-8-1z"/><path d="m8.6 13.2 2-4.4 4.6-.4 1.4 3.8-2.8 3.6-4.2-.4z"/><circle cx="12.2" cy="12.2" r="1"/>',
    "predict": '<path d="M12 21s6-5.4 6-10a6 6 0 1 0-12 0c0 4.6 6 10 6 10z"/><circle cx="12" cy="11" r="2.2"/><path d="M8 21h8"/>',
    "fair": '<path d="M12 4v16M5 20h14M5 7h14"/><path d="m5 7-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5M10.5 7.8v5.4M7.8 10.5h5.4"/>',
    "scenario": '<path d="M4 8h9M17 8h3M4 16h3M11 16h9"/><circle cx="15" cy="8" r="2"/><circle cx="9" cy="16" r="2"/>',
    "index": '<path d="m12 4 8 4-8 4-8-4z"/><path d="m4 12 8 4 8-4M4 16l8 4 8-4"/>',
    "upload": '<path d="M12 16V5M7.5 9.5 12 5l4.5 4.5M5 19h14"/>',
    "down": '<path d="m6 14 6 5 6-5M12 5v14"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "alert": '<path d="M12 4 3 19h18z"/><path d="M12 10v4.5M12 17v.2"/>',
    "scale": '<path d="M5 12h14"/><path d="m9 8-4 4 4 4M15 8l4 4-4 4"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}

def icon(name, size=20, cls="ic"):
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{_I[name]}</svg>')

def _mask(name):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.75" '
           f'stroke-linecap="round" stroke-linejoin="round">{_I[name]}</svg>')
    return "url(\"data:image/svg+xml," + urllib.parse.quote(svg, safe="") + "\")"

NAV_ICONS = ["predict", "fair", "search", "scenario", "index", "upload"]

# ---------------------------------------------------------------- design tokens
TOKENS = {
    "ground": "#F1F2EE", "surface": "#FAFAF7", "raised": "#FFFFFF", "line": "#D5D8CF", "line-2": "#E4E6DF",
    "ink": "#14201D", "ink-2": "#42504B", "ink-3": "#5A6762",
    "pine": "#0F4A42", "pine-d": "#0A322D", "pine-t": "#E1ECE8", "gold": "#C48A12", "gold-t": "#F6ECD2", "gold-ink": "#7A4E00",
    "low": "#2C7BB6", "mid": "#E0A100", "high": "#D7191C",
    "under": "#1B6A3C", "under-t": "#DDEEE3", "fair": "#1F5F8F", "fair-t": "#DEEAF3", "over": "#A3252A", "over-t": "#F5E0E0",
}

def _css():
    t = "".join(f"--{k}:{v};" for k, v in TOKENS.items())
    nav = "".join(
        f'[data-testid="stSidebar"] [role="radiogroup"]>div:nth-child({i+1}) label p::before{{-webkit-mask-image:{_mask(n)};mask-image:{_mask(n)}}}'
        for i, n in enumerate(NAV_ICONS))
    return """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600&display=swap');
:root{""" + t + """--serif:'Newsreader',Georgia,'Times New Roman',serif;--sans:'IBM Plex Sans',system-ui,-apple-system,'Segoe UI',Arial,sans-serif;--mono:'IBM Plex Mono',ui-monospace,Menlo,Consolas,monospace;
--r:6px;--ease:cubic-bezier(.2,.7,.2,1)}
#MainMenu,footer,[data-testid="stMainMenu"],[data-testid="stMainMenuButton"],[data-testid="stAppDeployButton"],.stDeployButton{display:none!important}
[data-testid="stExpandSidebarButton"]{color:var(--pine)!important;background:var(--raised);border:1px solid var(--line);border-radius:var(--r)}
html,body,.stApp,[data-testid="stAppViewContainer"]{background:var(--ground)!important;color:var(--ink);font-family:var(--sans);font-variant-numeric:tabular-nums}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1180px;padding:1.6rem 2rem 3rem}
.stApp p,.stApp label,.stApp li,.stApp input,.stApp button,.stApp textarea{font-family:var(--sans)}
.stApp h1,.stApp h2,.stApp h3{font-family:var(--serif);color:var(--ink);letter-spacing:-.01em}
a{color:var(--pine)}
/* ---------- sidebar */
[data-testid="stSidebar"]{background:var(--pine-d)!important;border-right:0}
[data-testid="stSidebar"] *{color:#E8F0ED}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding:1.4rem 1rem 1rem}
.brand{display:flex;align-items:center;gap:.7rem;margin:0 0 1.6rem .35rem}
.brand .ic{color:var(--gold);flex:none}
.brand b{font-family:var(--serif);font-weight:500;font-size:1.35rem;line-height:1.05;color:#fff;letter-spacing:-.01em}
.brand i{display:block;font-style:normal;font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:#9DB8B0;margin-top:3px}
[data-testid="stSidebar"] [role="radiogroup"]{gap:2px}
[data-testid="stSidebar"] [role="radiogroup"] label{position:relative;padding:.62rem .8rem;border-radius:var(--r);cursor:pointer;transition:background .16s var(--ease),transform .16s var(--ease);margin:0}
[data-testid="stSidebar"] [role="radiogroup"] label>div>div:first-child{display:none}
[data-testid="stSidebar"] [role="radiogroup"] label p{display:flex;align-items:center;font-size:.98rem;font-weight:500;margin:0;color:#C9DAD4;transition:color .16s}
[data-testid="stSidebar"] [role="radiogroup"] label p::before{content:"";width:20px;height:20px;margin-right:.8rem;flex:none;background-color:currentColor;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;-webkit-mask-size:contain;mask-size:contain;transition:transform .2s var(--ease)}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.07)}
[data-testid="stSidebar"] [role="radiogroup"] label:hover p::before{transform:translateX(2px)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:rgba(255,255,255,.12)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:#fff;font-weight:600}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::after{content:"";position:absolute;left:0;top:9px;bottom:9px;width:3px;border-radius:2px;background:var(--gold)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:focus-visible){outline:2px solid var(--gold);outline-offset:1px}
""" + nav + """
.sidecard{margin:1.6rem .2rem 0;padding:.9rem 1rem;border:1px solid rgba(255,255,255,.16);border-radius:var(--r);font-size:.84rem;line-height:1.5}
.sidecard .k{font-size:.7rem;letter-spacing:.09em;text-transform:uppercase;color:#9DB8B0}
.sidecard .v{font-family:var(--mono);font-size:.82rem;color:#fff}
.sidecard .row{display:flex;justify-content:space-between;gap:.6rem}
.team{margin:1.2rem .35rem 0;font-size:.76rem;line-height:1.55;color:#9DB8B0}
.team b{font-weight:600;color:#C9DAD4}
/* ---------- page header */
.top{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;border-bottom:1px solid var(--line);padding-bottom:.7rem;margin-bottom:1.5rem;font-size:.76rem;letter-spacing:.07em;text-transform:uppercase;color:var(--ink-3)}
.top span:first-child{color:var(--pine);font-weight:600}
.stApp h1.ptitle{font-size:2.7rem;line-height:1.05;font-weight:500;margin:0 0 .55rem;padding:0}
.lead{font-size:1.06rem;line-height:1.55;color:var(--ink-2);max-width:62ch;margin:0 0 1.7rem}
.sec{font-family:var(--sans);font-size:.74rem;font-weight:600;letter-spacing:.09em;text-transform:uppercase;color:var(--ink-3);margin:1.8rem 0 .7rem;display:flex;align-items:center;gap:.6rem}
.sec::after{content:"";flex:1;height:1px;background:var(--line)}
.step{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;background:var(--pine);color:#fff;font-size:.72rem;letter-spacing:0;font-weight:600}
/* ---------- cards */
.card{background:var(--raised);border:1px solid var(--line);border-radius:var(--r);padding:1rem 1.15rem;transition:border-color .18s var(--ease),transform .18s var(--ease),box-shadow .18s var(--ease);animation:rise .32s var(--ease) both}
.card:hover{border-color:var(--pine);transform:translateY(-2px);box-shadow:0 6px 16px -10px rgba(10,50,45,.45)}
.card .k{font-size:.74rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3)}
.card .v{font-family:var(--serif);font-size:2rem;font-weight:500;line-height:1.15;margin-top:.25rem;color:var(--ink)}
.card .v small{font-family:var(--sans);font-size:.9rem;font-weight:500;color:var(--ink-3);margin-left:.3rem}
.card .s{font-size:.84rem;color:var(--ink-2);margin-top:.2rem}
.card.mono .v{font-family:var(--mono);font-size:1.15rem;line-height:1.7;font-weight:500}
.val{position:relative;background:var(--pine);color:#fff;border-radius:var(--r);padding:1.5rem 1.7rem 1.4rem;margin:.4rem 0 1rem;animation:rise .36s var(--ease) both}
.val::before,.val::after{content:"";position:absolute;width:16px;height:16px;border:2px solid var(--gold)}
.val::before{left:9px;top:9px;border-right:0;border-bottom:0}.val::after{right:9px;bottom:9px;border-left:0;border-top:0}
.val .k{font-size:.74rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:#A9C6BD}
.val .big{font-family:var(--serif);font-size:3.6rem;font-weight:500;line-height:1.05;color:#fff;margin:.3rem 0 .2rem}
.val .big small{font-family:var(--sans);font-size:1.1rem;font-weight:500;color:#B9D2CA;margin-left:.45rem}
.val .meta{display:flex;flex-wrap:wrap;gap:.4rem 2rem;margin-top:.9rem;padding-top:.8rem;border-top:1px solid rgba(255,255,255,.18);font-size:.92rem;color:#D9E8E3}
.val .meta span{display:inline-flex;gap:.55rem;align-items:baseline}.val .meta b{font-family:var(--mono);font-weight:500;color:#fff}
.empty{display:flex;gap:1rem;align-items:flex-start;background:var(--surface);border:1px dashed var(--line);border-radius:var(--r);padding:1rem 1.2rem;margin:.6rem 0 1rem;color:var(--ink-2)}
.empty .ic{color:var(--pine);flex:none;margin-top:2px}
.empty b{display:block;color:var(--ink);font-size:1rem;margin-bottom:.1rem}
.verdict{display:flex;gap:1rem;align-items:center;border-radius:var(--r);padding:1.1rem 1.3rem;margin:.2rem 0 1rem;border:1px solid;animation:rise .3s var(--ease) both}
.verdict .ic{flex:none}
.verdict b{display:block;font-family:var(--serif);font-size:1.7rem;font-weight:500;line-height:1.1}
.verdict span{font-size:.95rem}
.verdict.under{background:var(--under-t);border-color:var(--under);color:#0F4025}
.verdict.fair{background:var(--fair-t);border-color:var(--fair);color:#103A57}
.verdict.over{background:var(--over-t);border-color:var(--over);color:#6E161A}
.gauge{position:relative;height:34px;margin:.6rem 0 1.2rem}
.gauge .track{position:absolute;left:0;right:0;top:15px;height:4px;background:var(--line);border-radius:2px}
.gauge .band{position:absolute;top:9px;height:16px;background:var(--fair-t);border:1px solid var(--fair);border-radius:3px}
.gauge .mark{position:absolute;top:2px;width:3px;height:30px;background:var(--ink);transform:translateX(-1.5px);border-radius:2px;transition:left .5s var(--ease)}
.gauge .lab{position:absolute;top:34px;font-size:.72rem;color:var(--ink-3);transform:translateX(-50%);white-space:nowrap}
.chip{display:inline-flex;align-items:center;gap:.3rem;padding:.12rem .55rem;border-radius:999px;font-size:.8rem;font-weight:600;font-family:var(--mono)}
.chip.up{background:var(--under-t);color:#0F4025}.chip.dn{background:var(--over-t);color:#6E161A}.chip.eq{background:var(--line-2);color:var(--ink-2)}
.disc{font-size:.78rem;color:var(--ink-3);margin-top:2.2rem;padding-top:.9rem;border-top:1px solid var(--line)}
.legend{display:flex;flex-wrap:wrap;gap:.4rem 1.2rem;font-size:.84rem;color:var(--ink-2);margin:.3rem 0 .6rem}
.legend i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:.4rem;vertical-align:-1px}
/* ---------- widgets */
.stApp label p,[data-testid="stWidgetLabel"] p{font-size:.84rem;font-weight:600;color:var(--ink-2)}
.stApp input,.stApp [data-baseweb="select"]>div,.stApp [data-baseweb="input"]{background:var(--raised)!important;border-color:var(--line)!important;border-radius:var(--r)!important;color:var(--ink)}
.stApp [data-baseweb="input"]:focus-within,.stApp [data-baseweb="select"]>div:focus-within{border-color:var(--pine)!important;box-shadow:0 0 0 3px rgba(15,74,66,.18)!important}
.stApp button[kind="primary"]{background:var(--pine);border:1px solid var(--pine);color:#fff;font-weight:600;border-radius:var(--r);padding:.55rem 1.3rem;transition:background .15s,transform .12s var(--ease)}
.stApp button[kind="primary"]:hover{background:var(--pine-d);border-color:var(--pine-d)}
.stApp button[kind="primary"]:active,.stApp [data-testid="stDownloadButton"] button:active{transform:scale(.97)}
.stApp [data-testid="stDownloadButton"] button,.stApp button[kind="secondary"]{background:var(--raised);border:1px solid var(--pine);color:var(--pine);font-weight:600;border-radius:var(--r);transition:background .15s,transform .12s var(--ease)}
.stApp [data-testid="stDownloadButton"] button:hover{background:var(--pine-t);border-color:var(--pine);color:var(--pine-d)}
.stApp button:focus-visible,.stApp a:focus-visible,.stApp input:focus-visible,.stApp [role="slider"]:focus-visible{outline:3px solid var(--gold)!important;outline-offset:2px}
.stApp [data-testid="stSlider"] [role="slider"]{background:var(--pine)}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
[data-testid="stAlert"]{border-radius:var(--r)}
iframe{border-radius:var(--r);border:1px solid var(--line)}
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (max-width:900px){.block-container{padding:1rem 1rem 2.5rem}.stApp h1.ptitle{font-size:2.1rem}.val .big{font-size:2.8rem}.top{flex-direction:column;gap:.2rem}.card .v{font-size:1.65rem}}
@media (max-width:520px){.stApp h1.ptitle{font-size:1.8rem}.val{padding:1.2rem 1.1rem}.val .big{font-size:2.35rem}.val .meta{gap:.3rem 1.2rem}.verdict b{font-size:1.4rem}.lead{font-size:1rem}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

def inject():
    st.markdown("<style>" + _css() + "</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------- components
def sidebar(hist, members, supervisor, title):
    h = hist[-1]
    st.sidebar.markdown(f'<div class="brand">{icon("logo", 34)}<div><b>Silivri Land Value</b><i>Parcel valuation</i></div></div>', unsafe_allow_html=True)

def sidebar_foot(hist, members, supervisor):
    h = hist[-1]
    st.sidebar.markdown(
        f'<div class="sidecard"><div class="k">Model {h["version"]} · {h["trained"][:10]}</div>'
        f'<div class="row"><span>R²</span><span class="v">{h["R2"]}</span></div>'
        f'<div class="row"><span>RMSE</span><span class="v">{h["RMSE"]:.0f} TL/m²</span></div>'
        f'<div class="row"><span>Listings</span><span class="v">{h["n"]}</span></div></div>'
        f'<div class="team"><b>CME434 · Karabük University</b><br>' + "<br>".join(members) +
        f'<br>Supervisor: {supervisor}</div>', unsafe_allow_html=True)

def header(title, lead, page):
    st.markdown(
        f'<div class="top"><span>{title}</span><span>CME434 · Karabük University</span></div>'
        f'<h1 class="ptitle">{page}</h1><p class="lead">{lead}</p>', unsafe_allow_html=True)

def section(text, step=None):
    s = f'<span class="step">{step}</span>' if step else ""
    st.markdown(f'<div class="sec">{s}{text}</div>', unsafe_allow_html=True)

def stat(label, value, sub="", unit="", mono=False):
    u = f"<small>{unit}</small>" if unit else ""
    s = f'<div class="s">{sub}</div>' if sub else ""
    return f'<div class="card{" mono" if mono else ""}"><div class="k">{label}</div><div class="v">{value}{u}</div>{s}</div>'

def show(html):
    st.markdown(html, unsafe_allow_html=True)

def valuation(price, total, lat, lon):
    show(f'<div class="val" role="region" aria-label="Valuation result"><div class="k">Estimated land value</div>'
         f'<div class="big">{price:,.0f}<small>TL per m²</small></div>'
         f'<div class="meta"><span>Total <b>{total:,.0f} TL</b></span><span>Location <b>{lat:.4f}, {lon:.4f}</b></span></div></div>')

def empty(title, text, ico="predict"):
    show(f'<div class="empty">{icon(ico, 26)}<div><b>{title}</b>{text}</div></div>')

def verdict(cls, ask_m2, model_m2):
    ratio = ask_m2 / model_m2 if model_m2 else 1.0
    pct = (ratio - 1) * 100
    word = {"Underpriced": ("under", "check", "Underpriced"), "Fair": ("fair", "scale", "Fair price"), "Overpriced": ("over", "alert", "Overpriced")}[cls]
    sentence = {"under": f"The asking price is {abs(pct):.0f}% below the model estimate.",
                "fair": f"The asking price is within 15% of the model estimate ({pct:+.0f}%).",
                "over": f"The asking price is {abs(pct):.0f}% above the model estimate."}[word[0]]
    show(f'<div class="verdict {word[0]}" role="status">{icon(word[1], 34)}<div><b>{word[2]}</b><span>{sentence}</span></div></div>')
    lo, hi = 0.5, 1.5
    pos = lambda r: (min(max(r, lo), hi) - lo) / (hi - lo) * 100
    show(f'<div class="gauge" role="img" aria-label="Asking price is {ratio:.2f} times the model price; fair band is 0.85 to 1.15"><div class="track"></div>'
         f'<div class="band" style="left:{pos(.85):.1f}%;width:{pos(1.15)-pos(.85):.1f}%"></div><div class="mark" style="left:{pos(ratio):.1f}%"></div>'
         f'<div class="lab" style="left:{pos(.85):.1f}%">−15%</div><div class="lab" style="left:{pos(1.0):.1f}%">model</div><div class="lab" style="left:{pos(1.15):.1f}%">+15%</div></div>')

def delta_chip(pct):
    cls = "up" if pct > 0.05 else "dn" if pct < -0.05 else "eq"
    return f'<span class="chip {cls}">{pct:+.1f}%</span>'
