"""Write 3D atom positions for the six gases, for Blender to draw."""

import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

from leak.smell import SMILES

out = {}
for gas, smiles in SMILES.items():
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    AllChem.EmbedMolecule(mol, randomSeed=1)
    AllChem.MMFFOptimizeMolecule(mol)
    xyz = mol.GetConformer().GetPositions()
    xyz = xyz - xyz.mean(axis=0)
    out[gas] = {
        "atoms": [[a.GetSymbol(), *map(float, xyz[a.GetIdx()])] for a in mol.GetAtoms()],
        "bonds": [
            [b.GetBeginAtomIdx(), b.GetEndAtomIdx(), int(b.GetBondTypeAsDouble())]
            for b in mol.GetBonds()
        ],
    }
Path(__file__).with_name("molecules3d.json").write_text(json.dumps(out), encoding="utf-8")
print(len(out), "molecules")
