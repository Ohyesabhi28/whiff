"""A pretend electronic nose: eight made-up sensors driven by chemical properties."""

import numpy as np
from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, rdMolDescriptors

N_SENSORS = 8
# Sensitivity and midpoint: without these the patterns sit too close to survive noise.
GAIN = 4
CENTRE = 0.25
_WEIGHTS = np.random.default_rng(0).normal(size=(N_SENSORS, 8))


def _features(smiles: str) -> np.ndarray:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES: {smiles}")
    aromatic = sum(atom.GetIsAromatic() for atom in mol.GetAtoms())
    return np.array([
        Descriptors.MolWt(mol) / 200,
        Crippen.MolLogP(mol) / 4,
        rdMolDescriptors.CalcTPSA(mol) / 80,
        rdMolDescriptors.CalcNumHBD(mol) / 2,
        rdMolDescriptors.CalcNumHBA(mol) / 4,
        rdMolDescriptors.CalcNumRings(mol) / 2,
        aromatic / 6,
        rdMolDescriptors.CalcNumRotatableBonds(mol) / 8,
    ])


def sniff(smiles: str, noise: float = 0.05, seed: int | None = None) -> np.ndarray:
    if noise < 0:
        raise ValueError("noise must be 0 or more")
    clean = 1 / (1 + np.exp(-GAIN * _WEIGHTS @ (_features(smiles) - CENTRE)))
    jitter = np.random.default_rng(seed).normal(0, noise, N_SENSORS)
    return np.clip(clean + jitter, 0, 1)
