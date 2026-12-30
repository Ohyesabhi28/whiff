"""Smell words for a gas, from OpenPOM where it can give them."""

SMILES = {
    "ethanol": "CCO",
    "ethylene": "C=C",
    "ammonia": "N",
    "acetaldehyde": "CC=O",
    "acetone": "CC(C)=O",
    "toluene": "Cc1ccccc1",
}
# OpenPOM crashes on a molecule with one heavy atom and no bonds.
AMMONIA_NOTE = "Sharp and pungent. Written by hand, not from the model."
MODEL_NOTE = "Predicted by OpenPOM. Some of its words may seem odd."


def smell(models, gas: str) -> tuple[list[tuple[str, float]] | None, str]:
    if gas == "ammonia":
        return None, AMMONIA_NOTE
    # Imported here: DeepChem is slow to import.
    from fakenose.odor import describe

    return describe(models, SMILES[gas]), MODEL_NOTE


def all_smells(models) -> dict:
    """Every gas at once, so that nothing slow runs while readings are arriving."""
    return {gas: smell(models, gas) for gas in SMILES}
