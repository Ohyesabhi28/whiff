"""How often the classifier is right on months it never saw."""

import numpy as np

from leak.data import GASES, REPLAY_BATCHES, Recordings
from leak.models import train


def schedule(data: Recordings, retrain: bool) -> dict:
    """The models to use for each replayed batch.

    With retraining, batch b is read by models trained on every batch before it.
    That assumes the true gas of each finished batch is known afterwards.
    """
    if retrain:
        return {b: train(data, range(1, b)) for b in REPLAY_BATCHES}
    fixed = train(data)
    return {b: fixed for b in REPLAY_BATCHES}


def reliability(models: dict, data: Recordings) -> dict:
    right = np.zeros(len(data.gas), dtype=bool)
    for b, m in models.items():
        rows = data.batch == b
        right[rows] = m.classifier.predict(data.features[rows]) == data.gas[rows]
    later = np.isin(data.batch, list(REPLAY_BATCHES))
    return {
        "overall": float(right[later].mean()),
        "batches": {b: float(right[data.batch == b].mean()) for b in REPLAY_BATCHES},
        "gases": {g: float(right[later & (data.gas == g)].mean()) for g in GASES},
    }
