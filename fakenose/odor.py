"""Odour words from the pretrained OpenPOM ensemble.

TASKS and the model settings are copied from predict_odors.py in
github.com/BioMachineLearning/openpom (MIT licence).
"""

from pathlib import Path

import deepchem as dc
import numpy as np
from openpom.feat.graph_featurizer import GraphConvConstants, GraphFeaturizer
from openpom.models.mpnn_pom import MPNNPOMModel

TASKS = """alcoholic,aldehydic,alliaceous,almond,amber,animal,anisic,apple,apricot,aromatic,balsamic,banana,beefy,bergamot,berry,bitter,black currant,brandy,burnt,buttery,cabbage,camphoreous,caramellic,cedar,celery,chamomile,cheesy,cherry,chocolate,cinnamon,citrus,clean,clove,cocoa,coconut,coffee,cognac,cooked,cooling,cortex,coumarinic,creamy,cucumber,dairy,dry,earthy,ethereal,fatty,fermented,fishy,floral,fresh,fruit skin,fruity,garlic,gassy,geranium,grape,grapefruit,grassy,green,hawthorn,hay,hazelnut,herbal,honey,hyacinth,jasmin,juicy,ketonic,lactonic,lavender,leafy,leathery,lemon,lily,malty,meaty,medicinal,melon,metallic,milky,mint,muguet,mushroom,musk,musty,natural,nutty,odorless,oily,onion,orange,orangeflower,orris,ozone,peach,pear,phenolic,pine,pineapple,plum,popcorn,potato,powdery,pungent,radish,raspberry,ripe,roasted,rose,rummy,sandalwood,savory,sharp,smoky,soapy,solvent,sour,spicy,strawberry,sulfurous,sweaty,sweet,tea,terpenic,tobacco,tomato,tropical,vanilla,vegetable,vetiver,violet,warm,waxy,weedy,winey,woody""".split(",")

DEFAULT_MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
ENSEMBLE_SIZE = 10


def _checkpoint(model_dir: Path, i: int) -> Path:
    return model_dir / f"experiments_{i}" / "checkpoint2.pt"


def load_ensemble(model_dir: str | Path = DEFAULT_MODEL_DIR) -> list:
    model_dir = Path(model_dir)
    paths = [_checkpoint(model_dir, i) for i in range(1, ENSEMBLE_SIZE + 1)]
    for path in paths:
        if not path.is_file() or path.stat().st_size < 1_000_000:
            raise FileNotFoundError(
                f"Missing weights: {path}. Run: python scripts/get_weights.py"
            )

    models = []
    for path in paths:
        model = MPNNPOMModel(
            n_tasks=len(TASKS),
            batch_size=128,
            class_imbalance_ratio=None,
            loss_aggr_type="sum",
            node_out_feats=100,
            edge_hidden_feats=75,
            edge_out_feats=100,
            num_step_message_passing=5,
            mpnn_residual=True,
            message_aggregator_type="sum",
            mode="classification",
            number_atom_features=GraphConvConstants.ATOM_FDIM,
            number_bond_features=GraphConvConstants.BOND_FDIM,
            n_classes=1,
            readout_type="set2set",
            num_step_set2set=3,
            num_layer_set2set=2,
            ffn_hidden_list=[392, 392],
            ffn_embeddings=256,
            ffn_activation="relu",
            ffn_dropout_p=0.12,
            ffn_dropout_at_input_no_act=False,
            weight_decay=1e-5,
            self_loop=False,
            optimizer_name="adam",
            log_frequency=32,
            model_dir=str(path.parent),
            device_name="cpu",
        )
        model.restore(str(path))
        models.append(model)
    return models


def describe(models: list, smiles: str, top_n: int = 5) -> list[tuple[str, float]]:
    data = dc.data.NumpyDataset(GraphFeaturizer().featurize([smiles]))
    scores = np.mean([model.predict(data) for model in models], axis=0).reshape(-1)
    order = np.argsort(scores)[::-1][:top_n]
    return [(TASKS[i], float(scores[i])) for i in order]
