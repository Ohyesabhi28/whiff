import itertools

import numpy as np
import pytest

from fakenose.classifier import identify, train
from fakenose.molecules import MOLECULES
from fakenose.nose import sniff


def test_zero_noise_repeats():
    assert np.array_equal(sniff("CCO", noise=0), sniff("CCO", noise=0))


def test_shape_and_range():
    r = sniff("CCO", noise=1.0, seed=1)
    assert r.shape == (8,) and r.min() >= 0 and r.max() <= 1


def test_negative_noise_rejected():
    with pytest.raises(ValueError):
        sniff("CCO", noise=-0.1)


def test_patterns_are_distinct():
    for a, b in itertools.combinations(MOLECULES.values(), 2):
        assert np.linalg.norm(sniff(a, noise=0) - sniff(b, noise=0)) > 0.02


def test_clean_sniffs_are_identified():
    model = train()
    for name, smiles in MOLECULES.items():
        assert identify(model, sniff(smiles, noise=0))[0] == name


def test_default_noise_is_usually_identified():
    model = train()
    hits = [
        identify(model, sniff(smiles, noise=0.05, seed=k))[0] == name
        for k in range(10)
        for name, smiles in MOLECULES.items()
    ]
    assert np.mean(hits) >= 0.9
