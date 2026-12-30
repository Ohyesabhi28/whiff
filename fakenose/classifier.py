"""Guess which molecule produced a set of sensor readings."""

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from fakenose.molecules import MOLECULES
from fakenose.nose import sniff

SNIFFS_PER_MOLECULE = 200
MAX_TRAINING_NOISE = 0.15


def train(seed: int = 0) -> RandomForestClassifier:
    rng = np.random.default_rng(seed)
    readings, names = [], []
    for name, smiles in MOLECULES.items():
        for _ in range(SNIFFS_PER_MOLECULE):
            noise = rng.uniform(0, MAX_TRAINING_NOISE)
            readings.append(sniff(smiles, noise, seed=int(rng.integers(2**32))))
            names.append(name)
    model = RandomForestClassifier(n_estimators=200, random_state=seed)
    return model.fit(np.array(readings), names)


def identify(model: RandomForestClassifier, readings: np.ndarray) -> tuple[str, float]:
    probabilities = model.predict_proba(readings.reshape(1, -1))[0]
    best = int(np.argmax(probabilities))
    return str(model.classes_[best]), float(probabilities[best])


def verdict(picked: str, guess: str, probability: float) -> str:
    if probability < 0.5:
        return "unsure"
    return "correct" if guess == picked else "wrong"
