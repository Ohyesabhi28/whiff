"""HTML for the leak monitor page. No Streamlit calls here.

Built from plain elements: the browser strips inline SVG from st.html.
"""

from html import escape

from fakenose.ui import LOGO

STYLE = """
<style>
.hero-status { border-radius:24px; padding:2rem 2.4rem; color:#fff; display:grid;
  grid-template-columns:1.2fr auto 1fr; gap:2rem; align-items:center; background:var(--ink); }
.hero-status.clear { background:#14684D; }
.hero-status.alert { background:#A92A4C; }
.hero-status.unsure { background:#7C5708; }
.stApp .hero-status p { color:rgba(255,255,255,.85); margin:0; }
.state { font-family:'Bricolage Grotesque',system-ui,sans-serif; font-size:3.6rem; font-weight:700; line-height:1; margin-bottom:.5rem; }
.orb { width:220px; height:220px; border-radius:50%; justify-self:center; padding:14px; box-sizing:border-box;
  background:radial-gradient(circle at 35% 30%, #fff, #E4E2F2 75%); box-shadow:0 18px 40px rgba(0,0,0,.28); }
.orb img { width:100%; height:100%; object-fit:contain; }
.device { width:100%; max-width:320px; justify-self:center; }
.lamp { display:inline-block; width:.9rem; height:.9rem; border-radius:50%; background:#fff; margin-right:.9rem;
  box-shadow:0 0 0 .4rem rgba(255,255,255,.22); vertical-align:middle; }
.alert .lamp { animation:pulse 1.2s ease-in-out infinite; }
@keyframes pulse { 50% { box-shadow:0 0 0 .8rem rgba(255,255,255,.06); } }
@media (prefers-reduced-motion:reduce) { .alert .lamp { animation:none; } }
.big { font-family:'Bricolage Grotesque',system-ui,sans-serif; font-size:2.6rem; font-weight:700; line-height:1.1; }
.big small { font-size:1rem; font-weight:500; margin-left:.3rem; opacity:.85; }
.gauge { position:relative; height:14px; border-radius:999px; background:rgba(255,255,255,.22); margin:.9rem 0 .5rem; }
.gauge .fill { height:100%; border-radius:999px; background:#fff; }
.gauge .limit { position:absolute; top:-6px; width:3px; height:26px; margin-left:-1.5px; background:var(--saffron); border-radius:2px; }
.scale { display:flex; justify-content:space-between; font-size:.8rem; opacity:.8; }
.card-title { font-size:1.15rem; margin:0 0 .8rem; padding:0; }
.trend { display:flex; align-items:flex-end; gap:.5rem; height:150px; border-bottom:1px solid var(--line); }
.slot { flex:1; max-width:76px; height:100%; display:flex; flex-direction:column; justify-content:flex-end; }
.bar { border-radius:8px 8px 0 0; min-height:3px; background:var(--iris); }
.bar.alert { background:var(--bad); }
.bar.unsure { background:#D9B25B; }
.trend-labels { display:flex; gap:.5rem; margin-top:.3rem; }
.trend-labels span { flex:1; min-width:0; max-width:76px; text-align:center; font-size:.68rem; color:var(--soft); overflow-wrap:anywhere; }
.key { display:flex; gap:1rem; margin:.5rem 0 1.2rem; font-size:.8rem; color:var(--soft); }
.key i { display:inline-block; width:.7rem; height:.7rem; border-radius:3px; margin-right:.35rem; }
.log { display:grid; grid-template-columns:1.2fr 1.4fr auto; gap:.8rem; align-items:center; padding:.5rem 0; border-top:1px solid var(--line); }
.log .verdict { margin:0; }
.st-key-toolbar, .st-key-smell, .st-key-feed, .st-key-reliability { background:#fff; border:1px solid var(--line); border-radius:18px; padding:1.2rem 1.4rem; }
.stApp [data-testid="stExpander"] details { background:#fff; border-radius:18px; border-color:var(--line); }
@media (max-width:900px) { .hero-status { grid-template-columns:1fr; padding:1.6rem; } .state { font-size:2.6rem; } }
</style>
"""

TOP = (
    f'<div class="topbar"><div class="logo"><img src="{LOGO}" width="32" height="32" alt=""><span class="bar-name">Leak Monitor</span></div>'
    '<span class="tag">Replaying lab recordings</span></div>'
    '<p class="note">A demo on recorded sensor data. It is not a safety device and '
    "must not be used to protect anyone.</p>"
)

CREDITS = (
    '<div class="foot">Data: Gas Sensor Array Drift Dataset at Different Concentrations, '
    "A. Vergara (2012), UCI Machine Learning Repository, doi:10.24432/C5MK6M, research use "
    "only. Papers: Vergara et al., Chemical gas sensor drift compensation using classifier "
    "ensembles; Rodriguez-Lujan et al., On the calibration of sensor arrays for pattern "
    "recognition using the minimal number of experiments. Smell words: OpenPOM.</div>"
)


def hero_idle() -> str:
    return (
        '<div class="hero-status"><div><div class="state">Waiting</div>'
        "<p>Press Next reading, or switch on Run live.</p></div><div></div>"
        '<img class="device" src="app/static/render/device.webp" alt="3D model of a 16-sensor array"></div>'
    )


def hero(state: str, gas: str, level: float, threshold: float, confidence: float, top: float) -> str:
    """The status panel: what was found and how far it is from the alert level."""
    name = escape(gas.capitalize())
    title, detail = {
        "alert": ("Alert", f"{name} is at or above your alert level."),
        "clear": ("Clear", f"{name} is below your alert level."),
        "unsure": ("Unsure", "The model cannot tell which gas this is."),
    }[state]
    filled = min(100.0, 100 * level / top)
    limit = min(100.0, 100 * threshold / top)
    return (
        f'<div class="hero-status {state}"><div><div class="state"><span class="lamp"></span>{title}</div>'
        f"<p>{detail}</p><p>{confidence:.0%} confident</p></div>"
        f'<div class="orb"><img src="app/static/render/{escape(gas)}.webp" alt="3D model of {name}"></div>'
        f'<div><div class="big">{name}</div><div class="big">{level:.0f}<small>ppmv, estimated</small></div>'
        f'<div class="gauge"><div class="fill" style="width:{filled:.1f}%"></div>'
        f'<div class="limit" style="left:{limit:.1f}%"></div></div>'
        f'<div class="scale"><span>0</span><span>Alert at {threshold:.0f}</span><span>{top:.0f}</span></div>'
        "</div></div>"
    )


def trend(rows: list[dict]) -> str:
    """Estimated level of recent readings, oldest on the left."""
    peak = max(row["level"] for row in rows) or 1
    bars = "".join(
        f'<div class="slot" title="{escape(r["gas"])} {r["level"]:.0f} ppmv">'
        f'<div class="bar {r["state"]}" style="height:{100 * r["level"] / peak:.0f}%"></div></div>'
        for r in rows
    )
    labels = "".join(f"<span>{escape(r['gas'])}</span>" for r in rows)
    return (
        '<h2 class="panel-title card-title">Recent levels</h2>'
        f'<div class="trend">{bars}</div><div class="trend-labels">{labels}</div>'
        '<div class="key"><span><i style="background:var(--iris)"></i>Clear</span>'
        '<span><i style="background:var(--bad)"></i>Alert</span>'
        '<span><i style="background:#D9B25B"></i>Unsure</span></div>'
    )


def log(rows: list[dict]) -> str:
    """Rows are oldest first: gas, level, actual, actual_level, state."""
    right = sum(row["gas"] == row["actual"] for row in rows)
    body = "".join(
        f'<div class="log"><span>{escape(row["gas"].capitalize())}, {row["level"]:.0f} ppmv</span>'
        f'<span class="note">actually {escape(row["actual"])}, {row["actual_level"]:.0f} ppmv</span>'
        f'<span class="verdict {"correct" if row["gas"] == row["actual"] else "wrong"}">'
        f'{"Right" if row["gas"] == row["actual"] else "Wrong"}</span></div>'
        for row in reversed(rows)
    )
    return (
        '<div class="history-head"><h2 class="panel-title card-title">Recent readings</h2>'
        f'<span class="note">Right gas in {right} of the last {len(rows)}</span></div>{body}'
    )
