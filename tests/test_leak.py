import numpy as np
import pytest

from leak.alerts import status
from leak.data import GASES, TRAIN_BATCHES, load, parse_line
from leak.models import analyse, train


def test_parse_line_reads_gas_concentration_and_features():
    line = "3;12.500000 " + " ".join(f"{i}:{i}.5" for i in range(1, 129))
    gas, level, features = parse_line(line)
    assert (gas, level) == ("ammonia", 12.5)
    assert features.shape == (128,) and features[0] == 1.5 and features[-1] == 128.5


def test_short_line_is_rejected():
    with pytest.raises(ValueError):
        parse_line("1;10 1:2.0")


def test_missing_data_names_the_download_script(tmp_path):
    with pytest.raises(FileNotFoundError, match="get_gas_data.py"):
        load(tmp_path)


def test_all_recordings_load():
    data = load()
    assert len(data.gas) == 13910 and data.features.shape == (13910, 128)
    assert set(data.gas) == set(GASES)
    assert sorted(set(data.batch)) == list(range(1, 11))


def test_models_never_train_on_replayed_batches():
    data = load()
    models = train(data)
    assert set(models.trained_on) == set(TRAIN_BATCHES)
    reading = analyse(models, data.features[0])
    assert reading.gas in GASES and 0 <= reading.confidence <= 1 and reading.level >= 0


@pytest.mark.parametrize(
    "confidence, level, expected",
    [(0.9, 200, "alert"), (0.9, 50, "clear"), (0.3, 200, "unsure"), (0.9, 100, "alert")],
)
def test_status(confidence, level, expected):
    assert status(confidence, level, threshold=100) == expected
