"""Download the sample photos listed in scripts/photos.json into static/photos."""

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "static" / "photos"

TARGET.mkdir(parents=True, exist_ok=True)
photos = json.loads((ROOT / "scripts" / "photos.json").read_text(encoding="utf-8"))
for name, photo in photos.items():
    path = TARGET / f"{name}.jpg"
    if path.exists():
        continue
    request = urllib.request.Request(photo["url"], headers={"User-Agent": "FakeNoseDemo/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(5_000_000)
    if not data.startswith(b"\xff\xd8\xff"):
        raise SystemExit(f"{name}: not a JPEG")
    path.write_bytes(data)
    print(f"got {name}: {len(data):,} bytes")
    time.sleep(2)
