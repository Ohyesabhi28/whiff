"""Download the UCI gas sensor drift data (with concentrations) into data/."""

import io
import urllib.request
import zipfile
from pathlib import Path

URL = (
    "https://archive.ics.uci.edu/static/public/270/"
    "gas+sensor+array+drift+dataset+at+different+concentrations.zip"
)
TARGET = Path(__file__).resolve().parent.parent / "data"
WANTED = {f"batch{i}.dat" for i in range(1, 11)}

request = urllib.request.Request(URL, headers={"User-Agent": "FakeNoseDemo/1.0"})
with urllib.request.urlopen(request, timeout=300) as response:
    payload = response.read(50_000_000)

TARGET.mkdir(exist_ok=True)
with zipfile.ZipFile(io.BytesIO(payload)) as archive:
    # Write only the ten expected files, by base name, whatever paths the zip holds.
    for member in archive.namelist():
        name = Path(member).name
        if name in WANTED:
            (TARGET / name).write_bytes(archive.read(member))
missing = [n for n in WANTED if not (TARGET / n).exists()]
if missing:
    raise SystemExit(f"missing from download: {sorted(missing)}")
print(f"downloaded {len(payload):,} bytes")
