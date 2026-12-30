# Fake Nose

A simulated electronic nose. Pick a sample, "sniff" it, and a small classifier
names the molecule from eight made-up sensor readings. OpenPOM, an open rebuild
of Google's Principal Odor Map, then describes how that molecule smells.

**The sensor data is invented.** The sensors are computed from each molecule's
chemical properties plus random noise, so the accuracy says nothing about a
real nose. Many of the 20 molecules are probably in OpenPOM's training data, so
its descriptions of them are not a test of the model.

## Setup (Windows, PowerShell)

```powershell
py -3.12 -m pip install uv
```

```powershell
$env:UV_PYTHON_INSTALL_DIR = "$PWD\.python"
```

```powershell
py -3.12 -m uv venv .venv --python 3.10
```

```powershell
py -3.12 -m uv pip install --python .venv --index-strategy unsafe-best-match -r requirements.txt
```

```powershell
py -3.12 -m uv pip install --python .venv --no-deps openpom==1.0.0
```

```powershell
.\.venv\Scripts\python scripts/get_weights.py
```

```powershell
.\.venv\Scripts\python scripts/get_photos.py
```

## Run

```powershell
.\.venv\Scripts\streamlit run app.py
```

## Test

```powershell
.\.venv\Scripts\python -m pytest
```

## Credits

- Sample photos: Wikimedia Commons. Authors and licences are in
  `scripts/photos.json` and under "Photo credits" in the app.
- [OpenPOM](https://github.com/BioMachineLearning/openpom), MIT licence: model
  code and pretrained weights.
- Lee et al., "A principal odor map unifies diverse tasks in olfactory
  perception", Science, 2023.

## Leak Monitor (second app)

Replays real gas sensor recordings, names the gas, estimates its level and raises
a demo alert. **It is not a safety device.** It learns from batches 1-6 and is
tested on batches 7-10, where it names the gas correctly about 69% of the time.
With "Retrain as batches arrive" on, each batch is read by models trained on all
earlier ones and this rises to about 78%. That assumes someone confirms the true
gas of each batch afterwards.

```powershell
.\.venv\Scripts\python scripts/get_gas_data.py
```

```powershell
.\.venv\Scripts\streamlit run leak_app.py --server.port 8502
```

The 3D molecules and sensor array are rendered with Blender 4.5. To redo them:
`scripts/export_molecules.py`, then `scripts/render_blender.py` inside Blender,
then `scripts/pack_renders.py`.

The intro video is `video/leak_monitor_intro.mp4` (8 seconds, 1080p, no sound).
Its scene is `scripts/intro_blender.py`, which renders PNG frames for ffmpeg to join.

Data: A. Vergara (2012), Gas Sensor Array Drift Dataset at Different
Concentrations, UCI Machine Learning Repository, doi:10.24432/C5MK6M. Research
use only, no commercial use.

## Licence

The code is under the MIT licence (see `LICENSE`). It does not cover the photos
in `static/photos`, which keep their own Wikimedia Commons licences (credited in
the app), or the downloaded sensor data and model weights, which have their own
terms.
