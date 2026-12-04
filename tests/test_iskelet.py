"""İskelet testleri. Yalnız sentetik değer kullanılır; gerçek rakam yazılmaz."""
import importlib

import pytest

from src import bridge, common, run


def test_pipeline_order():
    assert common.PIPELINE == ("intake", "readers", "engine_a", "engine_b", "bridge", "referee", "outputs")


@pytest.mark.parametrize("name", ["src.intake", "src.readers", "src.engine_a", "src.engine_b",
                                  "src.bridge", "src.referee", "src.outputs", "src.run"])
def test_parts_import(name):
    importlib.import_module(name)


def test_issue_rejects_unknown_severity():
    with pytest.raises(ValueError):
        common.Issue("Kritik", "x", "y")
    assert str(common.Issue(common.BLOCKER, "kod", "mesaj", "Sayfa!A1")) == "Blocker: kod: mesaj [Sayfa!A1]"


def test_read_result_blockers():
    r = common.ReadResult(issues=[common.Issue(common.INFO, "a", "b"), common.Issue(common.BLOCKER, "c", "d")])
    assert [i.code for i in r.blockers] == ["c"]


def test_referee_classes_and_bridge_steps():
    assert common.REFEREE_CLASSES == ("F1", "F2", "F3")
    assert bridge.STEPS[0] == "model_ebitda" and bridge.STEPS[-1] == "aciklanamayan_kalan"


def test_run_name():
    assert run.run_name(2030, 1, "0+31 v2", 1) == "PETKIM_2030-01_0+31_v2_run1"
    with pytest.raises(ValueError):
        run.run_name(2030, 13, "x", 1)


def test_unbuilt_parts_say_which_step():
    from src import engine_a
    with pytest.raises(common.NotBuiltYet) as e:
        engine_a.run({})
    assert e.value.step == "2.2"
