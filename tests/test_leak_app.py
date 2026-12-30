from streamlit.testing.v1 import AppTest

from leak import ui
from leak.data import load
from leak.models import train
from leak.report import reliability, schedule
from leak.smell import smell


def rendered(app) -> str:
    return " ".join(element.proto.body for element in app.get("html"))


def test_ammonia_note_is_not_passed_off_as_the_model():
    words, note = smell(None, "ammonia")
    assert words is None and "not from the model" in note


def test_reliability_is_measured_only_on_unseen_batches():
    data = load()
    report = reliability(schedule(data, retrain=False), data)
    assert list(report["batches"]) == [7, 8, 9, 10]
    assert 0.6 < report["overall"] < 0.8
    assert report["gases"]["acetaldehyde"] < 0.4


def test_banner_wording():
    assert "Waiting" in ui.hero_idle()
    for state, word in (("alert", "Alert"), ("clear", "Clear"), ("unsure", "Unsure")):
        assert word in ui.hero(state, "acetone", 300, 100, 0.9, top=1000)


def test_next_reading_shows_a_result_and_logs_it():
    app = AppTest.from_file("../leak_app.py", default_timeout=300).run()
    assert "not a safety device" in rendered(app)
    app.button(key="next").click().run()
    assert not app.exception and not app.error
    page = rendered(app)
    assert "ppmv" in page and "1 of the last 1" in page or "0 of the last 1" in page
    app.button(key="next").click().run()
    assert "of the last 2" in rendered(app)


def test_every_gas_has_its_smell_ready_before_monitoring():
    from fakenose.odor import load_ensemble
    from leak.data import GASES
    from leak.smell import all_smells

    ready = all_smells(load_ensemble())
    assert set(ready) == set(GASES)
    assert ready["ammonia"][0] is None and len(ready["ethanol"][0]) == 5


def test_retraining_only_ever_learns_from_earlier_batches():
    data = load()
    models = schedule(data, retrain=True)
    assert {b: m.trained_on for b, m in models.items()} == {
        b: list(range(1, b)) for b in (7, 8, 9, 10)
    }
    fixed = schedule(data, retrain=False)
    assert all(m.trained_on == [1, 2, 3, 4, 5, 6] for m in fixed.values())
    better = reliability(models, data)
    assert better["overall"] > reliability(fixed, data)["overall"] + 0.05


def test_switching_retraining_on_changes_the_stated_accuracy():
    app = AppTest.from_file("../leak_app.py", default_timeout=300).run()
    assert "<b>69%</b>" in rendered(app)
    app.toggle(key="retrain").set_value(True).run()
    app.button(key="next").click().run()
    assert not app.exception and "<b>78%</b>" in rendered(app)


def test_switching_retraining_clears_the_log_so_scores_do_not_mix():
    app = AppTest.from_file("../leak_app.py", default_timeout=300).run()
    app.button(key="next").click().run()
    assert "Recent readings" in rendered(app)
    app.toggle(key="retrain").set_value(True).run()
    assert "Recent readings" not in rendered(app)


def test_gauge_places_level_and_limit_on_the_gas_scale():
    html = ui.hero("alert", "acetone", 300, 250, 0.9, top=1000)
    assert "width:30.0%" in html and "left:25.0%" in html
    assert "Acetone" in html and "300" in html and "90%" in html


def test_gauge_never_runs_past_its_end():
    assert "width:100.0%" in ui.hero("alert", "acetone", 1500, 250, 0.9, top=1000)


def test_trend_has_one_bar_per_reading():
    rows = [{"gas": "acetone", "level": 50.0, "state": "clear"},
            {"gas": "toluene", "level": 100.0, "state": "alert"}]
    html = ui.trend(rows)
    assert html.count('class="bar ') == 2 and "height:100%" in html and "height:50%" in html


def test_trend_names_gases_in_full_and_explains_its_colours():
    html = ui.trend([{"gas": "acetaldehyde", "level": 10.0, "state": "clear"}])
    assert "<span>acetaldehyde</span>" in html
    assert all(word in html for word in ("Clear", "Alert", "Unsure"))


def test_status_panel_shows_the_detected_molecule_in_3d():
    html = ui.hero("clear", "acetone", 30, 100, 0.9, top=1000)
    assert "app/static/render/acetone.webp" in html
    assert "app/static/render/device.webp" in ui.hero_idle()


def test_every_render_exists_and_the_molecules_are_animated():
    from pathlib import Path

    from PIL import Image

    from leak.data import GASES

    folder = Path(__file__).resolve().parent.parent / "static" / "render"
    assert (folder / "device.webp").is_file()
    for gas in GASES:
        assert Image.open(folder / f"{gas}.webp").n_frames > 1
