"""Download the OpenPOM ensemble checkpoints and verify them against Git LFS hashes."""

import hashlib
import urllib.request
from pathlib import Path

REPO = "BioMachineLearning/openpom/main/models/ensemble_models"
ROOT = Path(__file__).resolve().parent.parent / "models"


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=300) as response:
        return response.read()


for i in range(1, 11):
    name = f"experiments_{i}/checkpoint2.pt"
    pointer = fetch(f"https://raw.githubusercontent.com/{REPO}/{name}").decode()
    expected = pointer.split("sha256:")[1].split()[0]
    target = ROOT / name
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == expected:
        print(f"have {name}")
        continue
    data = fetch(f"https://media.githubusercontent.com/media/{REPO}/{name}")
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"hash mismatch for {name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f"got {name}: {len(data):,} bytes")
