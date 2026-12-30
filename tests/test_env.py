def test_openpom_imports():
    from openpom.feat.graph_featurizer import GraphFeaturizer
    from openpom.models.mpnn_pom import MPNNPOMModel

    graphs = GraphFeaturizer().featurize(["CCO"])
    assert len(graphs) == 1
    assert MPNNPOMModel is not None
