# Fake Nose: design

Approved in conversation on 2026-12-30.

## Intent
A personal project: a simulated electronic nose that identifies a molecule, then uses an
open rebuild of Google's Principal Odor Map (OpenPOM) to describe how it smells.
No hardware.

## What the user does
A local web app:
1. Pick a sample (vanilla, banana, rose, ...), each one main molecule.
2. "Sniff": a chart shows 8 simulated sensor readings, with random noise.
3. A small classifier names the molecule, with its confidence.
4. OpenPOM lists that molecule's top odor words.
5. A noise slider makes the nose worse so the guesses start to fail.

## Goals, non-goals, anti-goals
- Goal: the whole pipeline runs on this Windows laptop, using the pretrained model.
- Non-goals: real sensors, mixtures, more than about 20 molecules, hosting online,
  retraining OpenPOM.
- Anti-goal: implying the accuracy says anything about real noses. The app says the
  sensor data is invented.

## Constraints (checked 2026-12-30)
- OpenPOM (github.com/BioMachineLearning/openpom, MIT) ships 10 ensemble checkpoints in
  Git LFS, 25,106,835 bytes each (the first was checked), about 251 MB in total.
  Downloading them needs the user's yes.
- A plain source download holds only 133-byte LFS pointers, not the weights.
- The README names Python 3.10. This machine has 3.12 and 3.13, so a 3.10 environment
  is needed.
- README install commands use Linux CUDA wheels. On Windows, DGL's newest wheel is 2.2.1.
- GPU is a GTX 1650; CPU inference should be enough for single molecules.
- The 138 odor words and the model settings are in the repo's `predict_odors.py`.
  That script assumes `cuda` and opens a Tk window, so it is not imported directly.

## Approaches
| Approach | Trade-off |
|---|---|
| Sensors -> classifier -> molecule -> OpenPOM (**chosen**) | Uses the real model as intended; only knows its ~20 molecules |
| Sensors -> odor words directly | No molecule step, but OpenPOM is not used at run time |
| Train our own small odor model | Easier install, but not the model the user asked for |

## Parts
- `molecules`: sample name and SMILES for about 20 molecules.
- `nose`: fake readings from a molecule, a noise level and a seed.
- `classifier`: small scikit-learn model trained on generated readings.
- `odor`: loads the OpenPOM ensemble, returns top odor words for a SMILES.
- `app`: the web page.

## Builder's calls (mine, open to change)
- Streamlit for the web page.
- Each molecule's clean sensor pattern comes from its chemical properties, so similar
  molecules are easier to confuse than unrelated ones.
- Python 3.10, CPU builds of PyTorch and DGL.

## Risks
- The Windows install of DGL and DeepChem is the most likely failure, so it is tried first.
  Fallback: run under WSL.
- Many of the 20 molecules are probably in OpenPOM's training data, so its descriptions of
  them are not a test of the model.
