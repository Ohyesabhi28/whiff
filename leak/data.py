"""Read the UCI gas sensor drift recordings (Vergara, 2012)."""

from pathlib import Path
from typing import NamedTuple

import numpy as np

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
# In the order of the dataset's class numbers 1 to 6.
GASES = ["ethanol", "ethylene", "ammonia", "acetaldehyde", "acetone", "toluene"]
N_FEATURES = 128
TRAIN_BATCHES = range(1, 7)
REPLAY_BATCHES = range(7, 11)


class Recordings(NamedTuple):
    features: np.ndarray
    gas: np.ndarray
    level: np.ndarray  # ppmv
    batch: np.ndarray


def parse_line(line: str) -> tuple[str, float, np.ndarray]:
    head, *pairs = line.split()
    if len(pairs) != N_FEATURES:
        raise ValueError(f"expected {N_FEATURES} features, got {len(pairs)}")
    number, level = head.split(";")
    features = np.array([float(pair.split(":")[1]) for pair in pairs])
    return GASES[int(number) - 1], float(level), features


def load(data_dir: Path = DATA_DIR) -> Recordings:
    rows, batches = [], []
    for batch in range(1, 11):
        path = Path(data_dir) / f"batch{batch}.dat"
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}. Run: python scripts/get_gas_data.py")
        for line in path.read_text().splitlines():
            if line.strip():
                rows.append(parse_line(line))
                batches.append(batch)
    gas, level, features = zip(*rows)
    return Recordings(np.array(features), np.array(gas), np.array(level), np.array(batches))
