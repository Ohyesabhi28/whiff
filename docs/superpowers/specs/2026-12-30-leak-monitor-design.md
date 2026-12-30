# Leak Monitor: design

Status: waiting for approval. Use case picked by the user on 2026-12-30.

## Intent
A personal project: a chemical leak monitor that names a gas from real sensor
recordings, estimates its level, raises an alert and says what a person would smell.
It is a demo on lab data, not a safety device, and the page says so.

## What the user does
1. Press Start. Recordings the models never trained on play one by one, as if live.
2. See the current gas, estimated level (ppmv), confidence and a smell description.
3. An alert appears when the level passes a threshold the user sets.
4. A log lists recent readings, each marked right or wrong against the recording's label.
5. A "How reliable is this?" panel shows accuracy per time period, so drift is visible.

## Data (checked 2026-12-30)
UCI "Gas Sensor Array Drift Dataset at Different Concentrations" (id 270), Vergara 2012.
- 13,910 measurements, 16 sensors x 8 features, six gases, concentrations included,
  10 batches over 36 months. 9.6 MB zip.
- Listed as CC BY 4.0, but the description also says research use only, no commercial
  use. Treat it as non-commercial. Both cited papers must be credited.
- Each measurement is a set of summary features, not a raw signal over time.
- The page gives two different start years (2007 and 2008); quote neither.

## Approaches
| Approach | Trade-off |
|---|---|
| Train on batches 1-6, replay 7-10 (**recommended**) | Honest: tests on later months. Accuracy will likely be well below a random split |
| Random train/test split | Higher score, but mixes recordings from the same sessions and overstates it |
| Retrain as each new batch arrives | Handles drift better; more to build. Possible later step |

## Parts
- `scripts/get_gas_data.py`: download, check, unpack into `data/`.
- `leak/data.py`: parse files into features, gas, concentration, batch.
- `leak/models.py`: scikit-learn gas classifier, and a level estimator per gas.
- `leak/alerts.py`: threshold rule and the "unsure" rule (confidence under 0.5).
- `leak_app.py`: the page, reusing the current look and `fakenose.odor`.

Fake Nose stays as it is; the folder has no git history to recover it from.

## Smell descriptions (tested 2026-12-30)
OpenPOM returns words for ethanol, ethylene, acetaldehyde, acetone and toluene.
It crashes on ammonia (`KeyError: 'src_msg_sum'`), a molecule with one heavy atom
and no bonds. Ammonia gets a hand-written note, labelled "not from the model".
The model's words for some gases are odd (toluene: "green" first), so they are
labelled as model predictions.

## Non-goals and anti-goals
- No hardware, no real-time sensor input, no notifications sent anywhere.
- No built-in thresholds presented as official exposure limits.
- Never imply it could protect anyone.

## Builder's calls
- Streamlit, same Python 3.10 environment, run on a second port.
- Alert threshold: a slider per gas, defaulting to the middle of the recorded range.
