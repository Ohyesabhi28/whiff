import base64
import re

from streamlit.testing.v1 import AppTest

from fakenose.classifier import verdict


def rendered(app) -> str:
    return " ".join(element.proto.body for element in app.get("html"))


def test_verdict():
    assert verdict("rose", "rose", 0.9) == "correct"
    assert verdict("rose", "mint", 0.9) == "wrong"
    assert verdict("rose", "rose", 0.3) == "unsure"


def test_sniffing_vanilla_names_and_describes_it():
    app = AppTest.from_file("../app.py", default_timeout=300).run()
    assert "simulated" in rendered(app)
    app.radio[0].set_value("vanilla")
    app.slider[0].set_value(0.0)
    app.button[0].click().run()
    assert not app.exception and not app.error
    page = rendered(app)
    # The browser strips inline SVG from st.html, so drawings must be images.
    assert "<svg" not in page
    images = re.findall(r"data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)", page)
    assert any('class="reading"' in base64.b64decode(i).decode() for i in images)
    assert 'class="word-name">vanilla<' in page

    # The result stays on screen, still labelled, when a control moves.
    app.radio[0].set_value("rose").run()
    assert 'class="word-name">vanilla<' in rendered(app)
    assert "1 of 1 correct" in rendered(app)

    app.button[0].click().run()
    assert "of 2 correct" in rendered(app)
