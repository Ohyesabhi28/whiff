"""Run with: streamlit run app.py"""

import json
from pathlib import Path

import streamlit as st

from fakenose import ui
from fakenose.classifier import identify, train, verdict
from fakenose.molecules import MOLECULES
from fakenose.nose import sniff


@st.cache_resource(show_spinner="Training the classifier...")
def classifier():
    return train()


@st.cache_resource(show_spinner="Loading OpenPOM. The first time takes about a minute...")
def ensemble():
    # Imported here: DeepChem is slow to import and would leave the page blank.
    from fakenose.odor import load_ensemble

    return load_ensemble()


st.set_page_config(page_title="Fake Nose", page_icon="👃", layout="wide")
st.html(ui.STYLE)
st.html(ui.photo_tiles(list(MOLECULES)))
st.html(ui.top_bar())
st.html(ui.hero(ui.print_image(ui.scent_print(sniff(MOLECULES["vanilla"], noise=0)))))

controls_column, results_column = st.columns([2, 3], gap="medium")

with controls_column, st.container(key="controls"):
    noise = st.slider(
        "Sensor noise", 0.0, 0.5, 0.05, 0.01, help="Higher makes the nose worse."
    )
    sniff_slot = st.container()
    picked = st.radio("Sample", list(MOLECULES), format_func=ui.sample_label, width="stretch")
    if sniff_slot.button("Sniff", type="primary", width="stretch"):
        readings = sniff(MOLECULES[picked], noise)
        guess, probability = identify(classifier(), readings)
        st.session_state.result = (picked, noise, readings, guess, probability)
        row = (picked, guess, verdict(picked, guess, probability))
        st.session_state.history = [*st.session_state.get("history", []), row][-6:]

with results_column, st.container(key="results"):
    if "result" not in st.session_state:
        st.html(
            '<h2 class="panel-title">Pick a sample and press Sniff</h2>'
            + ui.print_image(ui.scent_print())
        )
    else:
        sample, used_noise, readings, guess, probability = st.session_state.result
        print_column, guess_column = st.columns([3, 2], gap="medium")
        with print_column:
            st.html(
                '<h2 class="panel-title">Scent print</h2>'
                + ui.print_image(ui.scent_print(readings, sniff(MOLECULES[guess], noise=0)))
                + '<div class="legend"><span><i></i>This sniff</span>'
                f'<span><i class="ref"></i>Typical {guess}</span></div>'
                f'<p class="note">Noise {used_noise:.2f}</p>'
            )
        with guess_column:
            outcome = verdict(sample, guess, probability)
            st.html(ui.guess_card(guess, sample, probability, outcome, MOLECULES[guess]))

        try:
            models = ensemble()
            from fakenose.odor import describe

            words = describe(models, MOLECULES[guess])
        except FileNotFoundError as error:
            st.error(str(error))
        else:
            st.html(
                f'<h2 class="panel-title">What {guess} smells like</h2>'
                + ui.word_bars(words)
            )

if "history" in st.session_state:
    st.html(ui.history(st.session_state.history))
st.html(ui.HOW_IT_WORKS)
photo_list = Path(__file__).parent / "scripts" / "photos.json"
st.html(ui.credits(json.loads(photo_list.read_text(encoding="utf-8"))))
