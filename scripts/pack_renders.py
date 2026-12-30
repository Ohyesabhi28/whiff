"""Turn Blender's PNG frames into the web images in static/render."""

import sys
from pathlib import Path

from PIL import Image

frames = Path(sys.argv[1])
target = Path(__file__).resolve().parent.parent / "static" / "render"
target.mkdir(parents=True, exist_ok=True)
Image.open(frames / "device.png").save(target / "device.webp", quality=90)
for gas in ("ethanol", "ethylene", "ammonia", "acetaldehyde", "acetone", "toluene"):
    images = [Image.open(p) for p in sorted(frames.glob(f"{gas}_*.png"))]
    images[0].save(
        target / f"{gas}.webp", save_all=True, append_images=images[1:],
        duration=100, loop=0, quality=85,
    )
    print(gas, len(images), "frames")
