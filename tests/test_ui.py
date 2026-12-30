import json
from html import escape
from pathlib import Path

import numpy as np
import pytest

from fakenose import ui
from fakenose.molecules import MOLECULES

ROOT = Path(__file__).resolve().parent.parent


def test_scent_print_plots_eight_points_per_shape():
    svg = ui.scent_print(np.linspace(0, 1, 8), np.full(8, 0.5))
    shapes = [part.split('"')[0] for part in svg.split('points="')[1:]]
    assert len(shapes) >= 2
    assert len(shapes[-1].split()) == 8 and len(shapes[-2].split()) == 8


def test_empty_scent_print_has_no_reading():
    assert 'class="reading"' not in ui.scent_print()


def test_word_bars_show_each_word_and_score():
    html = ui.word_bars([("vanilla", 0.84), ("sweet", 0.5)])
    assert "vanilla" in html and "84%" in html and "width:50%" in html


@pytest.mark.parametrize("outcome", ["correct", "wrong", "unsure"])
def test_guess_card_names_guess_and_real_sample_when_different(outcome):
    html = ui.guess_card("mint", "rose", 0.42, outcome, "OCCc1ccccc1")
    assert "mint" in html and "42%" in html and "rose" in html
    assert "data:image/svg+xml;base64," in html


def test_every_sample_has_a_photo_on_disk():
    for name in MOLECULES:
        assert (ROOT / "static" / "photos" / f"{name}.jpg").read_bytes()[:3] == b"\xff\xd8\xff"


def test_each_tile_gets_its_own_photo():
    css = ui.photo_tiles(list(MOLECULES))
    for i, name in enumerate(MOLECULES, start=1):
        rule = css.split(f'[role="radiogroup"] > div:nth-of-type({i}) label::before')[1].split("}")[0]
        assert f"app/static/photos/{name}.jpg" in rule


def test_result_shows_the_guessed_samples_photo():
    html = ui.guess_card("mint", "rose", 0.9, "wrong", "OCCc1ccccc1")
    assert "app/static/photos/mint.jpg" in html


def test_credits_name_every_author_and_licence():
    photos = json.loads((ROOT / "scripts" / "photos.json").read_text(encoding="utf-8"))
    html = ui.credits(photos)
    assert set(photos) == set(MOLECULES)
    for photo in photos.values():
        assert escape(photo["author"]) in html and photo["licence"] in html
        assert escape(photo["page"]) in html


def test_history_is_newest_first_and_scored():
    html = ui.history([("rose", "rose", "correct"), ("mint", "lemon", "wrong")])
    assert "1 of 2 correct" in html
    assert html.index("Mint") < html.index("Rose")


def test_hero_carries_the_simulation_warning():
    assert "Simulated sensors" in ui.top_bar()
