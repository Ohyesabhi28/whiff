"""Name the gas, then estimate its level with a model for that gas."""

from typing import NamedTuple

import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from leak.data import TRAIN_BATCHES, Recordings


class Models(NamedTuple):
    classifier: object
    levels: dict  # gas -> regressor
    trained_on: list


class Reading(NamedTuple):
    gas: str
    confidence: float
    level: float


def make_classifier():
    # Chosen on batches 5-6 after training on 1-4; batches 7-10 played no part.
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))


def train(data: Recordings, batches=TRAIN_BATCHES) -> Models:
    used = np.isin(data.batch, list(batches))
    features, gas, level = data.features[used], data.gas[used], data.level[used]
    model = make_classifier().fit(features, gas)
    levels = {
        name: ExtraTreesRegressor(n_estimators=100, random_state=0).fit(
            features[gas == name], level[gas == name]
        )
        for name in np.unique(gas)
    }
    return Models(model, levels, sorted(set(data.batch[used].tolist())))


def analyse(models: Models, features: np.ndarray) -> Reading:
    row = features.reshape(1, -1)
    probabilities = models.classifier.predict_proba(row)[0]
    best = int(np.argmax(probabilities))
    gas = str(models.classifier.classes_[best])
    level = max(0.0, float(models.levels[gas].predict(row)[0]))
    return Reading(gas, float(probabilities[best]), level)
