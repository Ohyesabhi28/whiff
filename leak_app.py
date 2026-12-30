"""Run with: streamlit run leak_app.py"""

import numpy as np
import streamlit as st

from fakenose import ui as base
from leak import ui
from leak.alerts import status
from leak.data import GASES, REPLAY_BATCHES, load
from leak.models import analyse
from leak.report import reliability, schedule
from leak.smell import all_smells

SECONDS_PER_READING = 3


@st.cache_resource(show_spinner="Reading the recordings...")
def recordings():
    data = load()
    order = np.flatnonzero(np.isin(data.batch, list(REPLAY_BATCHES)))
    np.random.default_rng(0).shuffle(order)
    return data, order


@st.cache_resource(show_spinner="Training the models...")
def monitor(retrain: bool):
    data, _ = recordings()
    models = schedule(data, retrain)
    return models, reliability(models, data)


@st.cache_resource(show_spinner="Loading the smell model. The first time takes about a minute...")
def smells():
    # Imported here: DeepChem is slow to import.
    from fakenose.odor import load_ensemble

    return all_smells(load_ensemble())


def take_reading() -> None:
    data, order = recordings()
    models, _ = monitor(st.session_state.retrain)
    step = st.session_state.get("step", 0)
    i = order[step % len(order)]
    reading = analyse(models[int(data.batch[i])], data.features[i])
    threshold = st.session_state[f"limit_{reading.gas}"]
    row = {
        "gas": reading.gas, "level": reading.level, "confidence": reading.confidence,
        "actual": str(data.gas[i]), "actual_level": float(data.level[i]),
        "state": status(reading.confidence, reading.level, threshold),
    }
    st.session_state.step = step + 1
    st.session_state.rows = [*st.session_state.get("rows", []), row][-8:]


st.set_page_config(page_title="Leak Monitor", page_icon="⚠️", layout="wide")
st.html(base.STYLE)
st.html(ui.STYLE)
st.html(ui.TOP)

retrain = st.session_state.get("retrain", False)
try:
    data, _ = recordings()
    _, report = monitor(retrain)
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

try:
    ready = smells()
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

with st.container(key="toolbar"):
    live_column, retrain_column, next_column = st.columns([1, 2, 1], vertical_alignment="center")
    running = live_column.toggle("Run live", key="running")
    retrain_column.toggle(
        "Retrain as batches arrive",
        key="retrain",
        on_change=lambda: st.session_state.pop("rows", None),
        help="Each batch is read by models trained on all earlier ones. This assumes someone "
        "confirms the true gas of each batch afterwards.",
    )
    next_column.button(
        "Next reading", key="next", type="primary", on_click=take_reading,
        disabled=running, width="stretch",
    )

# The status panel is drawn here, above the settings that feed it.
board = st.container()

with st.expander("Alert levels (ppmv)"):
    st.caption("Demo settings you choose. Not official exposure limits.")
    for column, pair in zip(st.columns(3), (GASES[0:2], GASES[2:4], GASES[4:6])):
        for gas in pair:
            levels = data.level[data.gas == gas]
            column.slider(
                gas.capitalize(), 0, int(levels.max()), int(np.median(levels)), key=f"limit_{gas}"
            )


@st.fragment(run_every=SECONDS_PER_READING if running else None)
def live() -> None:
    if st.session_state.running:
        take_reading()
    rows = st.session_state.get("rows")
    if not rows:
        st.html(ui.hero_idle())
        return
    now = rows[-1]
    gas = now["gas"]
    # Judged again so that moving a slider updates the panel at once.
    threshold = st.session_state[f"limit_{gas}"]
    state = status(now["confidence"], now["level"], threshold)
    top = float(data.level[data.gas == gas].max())
    st.html(ui.hero(state, gas, now["level"], threshold, now["confidence"], top))

    smell_column, feed_column = st.columns([2, 3], gap="medium")
    with smell_column, st.container(key="smell"):
        if state == "unsure":
            st.html(
                '<h2 class="panel-title card-title">Smell</h2>'
                '<p class="note">Not shown while the gas is uncertain.</p>'
            )
        else:
            words, note = ready[gas]
            st.html(
                f'<h2 class="panel-title card-title">What {gas} smells like</h2>'
                + (base.word_bars(words) if words else "")
                + f'<p class="note">{note}</p>'
            )
    with feed_column, st.container(key="feed"):
        st.html(ui.trend(rows))
        st.html(ui.log(rows))


with board:
    live()

with st.container(key="reliability"):
    st.html(
        '<h2 class="panel-title card-title">How reliable is this?</h2>'
        f"<p>On recordings from later months, read before the models had learned from them, "
        f"the gas is named correctly <b>{report['overall']:.0%}</b> of the time. "
        "Sensors drift as they age.</p>"
    )
    period_column, gas_column = st.columns(2, gap="large")
    with period_column:
        st.html(
            '<h2 class="panel-title card-title">By time period</h2>'
            + base.word_bars([(f"Batch {b}", v) for b, v in report["batches"].items()])
        )
    with gas_column:
        st.html(
            '<h2 class="panel-title card-title">By gas</h2>'
            + base.word_bars(list(report["gases"].items()))
        )
st.html(ui.CREDITS)
