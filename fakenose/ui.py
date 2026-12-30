"""HTML and SVG for the web page. No Streamlit calls here."""

import base64
import math
from html import escape

from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Instrument+Sans:wght@400;500;600&display=swap');
:root { --ink:#231B3A; --soft:#6B6485; --iris:#5B45D6; --saffron:#E8A317; --line:#DEDCEA;
        --good:#17805C; --bad:#C2355A; --unsure:#94640A; }
.stApp, .stApp p, .stApp label, .stApp button { font-family:'Instrument Sans',system-ui,sans-serif; }
.block-container { max-width:1180px; padding-top:1rem; padding-bottom:2rem; }
header[data-testid="stHeader"] { background:transparent; height:0; }
h1.brand, h2.panel-title, .guess-name, .bar-name, .step h3 { font-family:'Bricolage Grotesque',system-ui,sans-serif; color:var(--ink); }
h2.panel-title { font-size:1.15rem; margin:0 0 .6rem; padding:0; }
.topbar { display:flex; justify-content:space-between; align-items:center; gap:1rem; padding:.4rem 0 .6rem; }
.logo { display:flex; align-items:center; gap:.6rem; }
.bar-name { font-weight:700; font-size:1.25rem; }
.tag { border:1px solid var(--line); background:#fff; border-radius:999px; padding:.25rem .8rem; font-size:.82rem; color:var(--soft); }
.hero { display:grid; grid-template-columns:1.5fr 1fr; align-items:center; gap:2rem; background:var(--ink);
        border-radius:24px; padding:2.4rem 3rem; margin-bottom:.6rem; }
.hero h1.brand { color:#fff; font-size:3rem; line-height:1.08; letter-spacing:-.02em; margin:0; padding:0; }
.stApp .hero p { color:#CFC9E6; font-size:1.08rem; max-width:52ch; margin:1rem 0 0; }
.hero .print { max-width:250px; background:#fff; border-radius:50%; padding:.6rem; }
.st-key-controls, .st-key-results { background:#fff; border:1px solid var(--line); border-radius:18px; padding:1.4rem; }
.st-key-controls button[data-testid^="stBaseButton"] { min-height:3rem; font-weight:600; }
[data-testid="stRadio"] [role="radiogroup"] { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.4rem; width:100%; }
/* Picture cards, not radio buttons. */
[data-testid="stRadio"] label > div > div:first-child:not([data-testid]) { display:none; }
.stApp [data-testid="stRadio"] [role="radiogroup"] label { border:1px solid var(--line); border-radius:12px; flex-direction:column; align-items:stretch; overflow:hidden; padding:0 0 .35rem; }
[data-testid="stRadioOption"]::before { content:""; display:block; width:100%; aspect-ratio:4/3; background-size:cover; background-position:center; margin-bottom:.35rem; }
[data-testid="stRadio"] label > div { justify-content:center; width:100%; }
[data-testid="stRadio"] label p { text-align:center; font-size:.82rem; font-weight:500; white-space:nowrap; }
.stApp [data-testid="stRadio"] [role="radiogroup"] label:hover { border-color:var(--iris); }
.stApp [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) { background:#EEEBFC; border-color:var(--iris); box-shadow:inset 0 0 0 1px var(--iris); }
[data-testid="stRadio"] [role="radiogroup"] label:has(input:focus-visible) { outline:2px solid var(--iris); outline-offset:2px; }
.note { color:var(--soft); font-size:.85rem; margin:0; }
.print { width:100%; max-width:360px; display:block; margin:0 auto; }
.legend { display:flex; justify-content:center; gap:1.2rem; font-size:.85rem; color:var(--soft); }
.legend i { display:inline-block; width:18px; margin-right:6px; vertical-align:middle; border-top:3px solid var(--iris); }
.legend i.ref { border-top:3px dashed var(--saffron); }
.guess-name { font-size:2.4rem; font-weight:700; line-height:1.1; text-transform:capitalize; }
.verdict { display:inline-block; margin:.5rem 0; padding:.3rem .8rem; border-radius:999px; font-weight:600; font-size:.9rem; }
.verdict.correct { background:#E2F3EC; color:var(--good); }
.verdict.wrong { background:#FBE7ED; color:var(--bad); }
.verdict.unsure { background:#FCF1D8; color:var(--unsure); }
.molecule { width:100%; max-width:260px; display:block; margin-top:.4rem; }
.photo { width:100%; aspect-ratio:4/3; object-fit:cover; border-radius:14px; display:block; margin:.2rem 0 .8rem; }
.thumb { width:36px; height:36px; object-fit:cover; border-radius:8px; vertical-align:middle; margin-right:.6rem; }
.credits { color:var(--soft); font-size:.82rem; margin-top:.8rem; }
.credits summary { cursor:pointer; }
.credits li { margin:.2rem 0; text-transform:none; }
.word { display:grid; grid-template-columns:7rem 1fr 3rem; gap:.8rem; align-items:center; margin:.45rem 0; }
.word-name { font-weight:600; }
.word-track { background:#ECEAF6; border-radius:999px; height:10px; }
.word-fill { background:var(--iris); border-radius:999px; height:10px; }
.word-score { text-align:right; color:var(--soft); font-variant-numeric:tabular-nums; }
.history { background:#fff; border:1px solid var(--line); border-radius:18px; padding:1.4rem; }
.history-head { display:flex; justify-content:space-between; align-items:baseline; flex-wrap:wrap; gap:.5rem; }
.row { display:grid; grid-template-columns:1fr 1fr auto; gap:.8rem; align-items:center; padding:.5rem 0; border-top:1px solid var(--line); }
.row .verdict { margin:0; }
.steps { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:2rem; padding:1.6rem .2rem 1rem; }
.step h3 { font-size:1.05rem; margin:0 0 .3rem; padding:0; }
.stApp .step p { color:var(--soft); margin:0; }
.foot { border-top:1px solid var(--line); padding-top:1rem; color:var(--soft); font-size:.85rem; }
@media (max-width:720px) {
  .hero { grid-template-columns:1fr; padding:1.8rem; }
  .hero h1.brand { font-size:2.1rem; }
  .steps { grid-template-columns:1fr; gap:1rem; }
}
</style>
"""

_CENTRE, _RADIUS = 180, 135
_PRINT_STYLE = (
    "<style>"
    ".ring{fill:none;stroke:#DEDCEA}.spoke{stroke:#DEDCEA}"
    ".axis{fill:#6B6485;font:11px system-ui,sans-serif}"
    ".reference{fill:none;stroke:#E8A317;stroke-width:2;stroke-dasharray:5 4}"
    ".reading{fill:rgba(91,69,214,.22);stroke:#5B45D6;stroke-width:2.5;stroke-linejoin:round}"
    "</style>"
)

HOW_IT_WORKS = (
    '<div class="steps">'
    '<div class="step"><h3>The sensors react</h3><p>Eight made-up sensors respond to the '
    "sample's chemical properties, with noise added.</p></div>"
    '<div class="step"><h3>The molecule is guessed</h3><p>A small classifier matches the '
    "readings against 20 molecules it has practised on.</p></div>"
    '<div class="step"><h3>The smell is described</h3><p>OpenPOM, an open rebuild of '
    "Google's Principal Odor Map, turns the molecule into smell words.</p></div></div>"
    '<div class="foot">Sensor readings are simulated, so accuracy here says nothing about a '
    "real nose. Model code and weights: OpenPOM (MIT licence).</div>"
)


def _point(i: int, n: int, value: float) -> str:
    angle = 2 * math.pi * i / n - math.pi / 2
    r = _RADIUS * float(value)
    return f"{_CENTRE + r * math.cos(angle):.1f},{_CENTRE + r * math.sin(angle):.1f}"


def _polygon(values, css_class: str) -> str:
    points = " ".join(_point(i, len(values), v) for i, v in enumerate(values))
    return f'<polygon class="{css_class}" points="{points}"/>'


def scent_print(readings=None, reference=None, sensors: int = 8) -> str:
    """Radar chart of the sensor readings over a molecule's clean pattern."""
    parts = [_polygon([level] * sensors, "ring") for level in (0.25, 0.5, 0.75, 1.0)]
    for i in range(sensors):
        x, y = _point(i, sensors, 1.0).split(",")
        lx, ly = _point(i, sensors, 1.17).split(",")
        parts.append(f'<line class="spoke" x1="{_CENTRE}" y1="{_CENTRE}" x2="{x}" y2="{y}"/>')
        parts.append(
            f'<text class="axis" x="{lx}" y="{ly}" text-anchor="middle" '
            f'dominant-baseline="middle">S{i + 1}</text>'
        )
    if reference is not None:
        parts.append(_polygon(reference, "reference"))
    if readings is not None:
        parts.append(_polygon(readings, "reading"))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360">'
        f'{_PRINT_STYLE}{"".join(parts)}</svg>'
    )


def _data_uri(svg: str) -> str:
    return f"data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"


LOGO = _data_uri(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="9" fill="#5B45D6"/>'
    '<polygon points="16,5 23,10 27,17 20,21 17,27 9,23 8,15 11,9" fill="none" '
    'stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/></svg>'
)


def print_image(svg: str) -> str:
    return f'<img class="print" src="{_data_uri(svg)}" alt="Sensor readings chart">'


def _molecule_image(smiles: str) -> str:
    drawer = rdMolDraw2D.MolDraw2DSVG(260, 170)
    drawer.drawOptions().clearBackground = False
    drawer.DrawMolecule(Chem.MolFromSmiles(smiles))
    drawer.FinishDrawing()
    return _data_uri(drawer.GetDrawingText())


def _photo(name: str) -> str:
    # Served by Streamlit from ./static (server.enableStaticServing).
    return f"app/static/photos/{name}.jpg"


def sample_label(name: str) -> str:
    return name.capitalize()


def photo_tiles(names: list[str]) -> str:
    """CSS giving the i-th sample tile its photo."""
    rules = "".join(
        f'[data-testid="stRadio"] [role="radiogroup"] > div:nth-of-type({i}) label::before '
        f'{{ background-image:url("{_photo(name)}"); }}'
        for i, name in enumerate(names, start=1)
    )
    return f"<style>{rules}</style>"


def top_bar() -> str:
    return (
        f'<div class="topbar"><div class="logo"><img src="{LOGO}" width="32" height="32" alt="">'
        '<span class="bar-name">Fake Nose</span></div>'
        '<span class="tag">Simulated sensors</span></div>'
    )


def hero(art: str) -> str:
    return (
        '<div class="hero"><div><h1 class="brand">Give it a sample. It names the smell.</h1>'
        "<p>A pretend electronic nose reads eight sensors, guesses the molecule, and "
        "describes its smell with a rebuild of Google's smell model.</p></div>"
        f"<div>{art}</div></div>"
    )


def guess_card(guess: str, picked: str, probability: float, outcome: str, smiles: str) -> str:
    guess_text, picked_text = escape(guess), escape(picked)
    actual = "" if guess == picked else f" The sample was {picked_text}."
    message = {
        "correct": "Correct",
        "wrong": f"Wrong.{actual}",
        "unsure": f"Not sure about this one.{actual}",
    }[outcome]
    return (
        f'<h2 class="panel-title">The nose says</h2>'
        f'<img class="photo" src="{_photo(guess_text)}" alt="Photo of {guess_text}">'
        f'<div class="guess-name">{guess_text}</div>'
        f'<div class="verdict {outcome}">{message}</div>'
        f'<p class="note">{probability:.0%} confident, sample: {picked_text}</p>'
        f'<img class="molecule" src="{_molecule_image(smiles)}" alt="Structure of {guess_text}">'
    )


def word_bars(words: list[tuple[str, float]]) -> str:
    return "".join(
        f'<div class="word"><span class="word-name">{escape(word)}</span>'
        f'<div class="word-track"><div class="word-fill" style="width:{score:.0%}"></div></div>'
        f'<span class="word-score">{score:.0%}</span></div>'
        for word, score in words
    )


def history(rows: list[tuple[str, str, str]]) -> str:
    """Rows are (sample, guess, outcome), oldest first."""
    correct = sum(sample == guess for sample, guess, _ in rows)
    body = "".join(
        f'<div class="row"><span><img class="thumb" src="{_photo(sample)}" alt="">'
        f"{sample_label(sample)}</span>"
        f"<span>read as {escape(guess)}</span>"
        f'<span class="verdict {outcome}">{outcome.capitalize()}</span></div>'
        for sample, guess, outcome in reversed(rows)
    )
    return (
        '<div class="history"><div class="history-head"><h2 class="panel-title">Recent sniffs</h2>'
        f'<span class="note">{correct} of {len(rows)} correct</span></div>{body}</div>'
    )


def credits(photos: dict) -> str:
    items = "".join(
        f'<li>{escape(name.capitalize())}: <a href="{escape(p["page"])}" target="_blank">'
        f'{escape(p["file"])}</a> by {escape(p["author"])}, {escape(p["licence"])}</li>'
        for name, p in photos.items()
    )
    return (
        '<details class="credits"><summary>Photo credits</summary>'
        f"<p>From Wikimedia Commons, resized and cropped to fit.</p><ul>{items}</ul></details>"
    )
