import pytest

from fakenose.odor import TASKS, describe, load_ensemble


def test_task_list():
    assert len(TASKS) == 138


def test_vanillin_smells_of_vanilla():
    words = [w for w, _ in describe(load_ensemble(), "COc1cc(C=O)ccc1O", top_n=5)]
    assert "vanilla" in words


def test_pointer_file_is_rejected(tmp_path):
    for i in range(1, 11):
        d = tmp_path / f"experiments_{i}"
        d.mkdir()
        (d / "checkpoint2.pt").write_text("version https://git-lfs.github.com/spec/v1")
    with pytest.raises(FileNotFoundError, match="checkpoint2.pt"):
        load_ensemble(str(tmp_path))
