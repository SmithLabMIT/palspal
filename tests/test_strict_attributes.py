from pathlib import Path

import pytest

from palspal.inputter import PFCFile, RFCFile
from palspal.outputter import PFCOutFile, RFCOutFile


@pytest.fixture(params=[RFCFile, PFCFile, RFCOutFile, PFCOutFile])
def file_type(request):
    return request.param


@pytest.mark.parametrize("name", ["something", "res_intenisty"])
def test_unknown_attribute_assignment_raises(file_type, name):
    obj = file_type()

    with pytest.raises(AttributeError, match=name):
        setattr(obj, name, 5)

    assert not hasattr(obj, name)
    assert obj.path is None
    assert obj.res_intensity is None


def test_existing_attributes_remain_editable(file_type):
    obj = file_type("original.txt")
    assert obj.path == Path("original.txt")

    obj.path = Path("updated.txt")
    obj.res_intensity = [75.0, 25.0]
    obj.res_intensity.append(0.0)

    assert obj.path == Path("updated.txt")
    assert obj.res_intensity == [75.0, 25.0, 0.0]


@pytest.mark.parametrize("input_type", [RFCFile, PFCFile])
def test_optional_settings_remain_editable(input_type):
    obj = input_type()
    obj.log_normal_fineness = 64
    obj.num_int_constraint = 1
    obj.int_constraint = [[1], [100.0]]

    assert obj.log_normal_fineness == 64
    assert obj.num_int_constraint == 1
    assert obj.int_constraint == [[1], [100.0]]


def test_loaded_objects_reject_unknown_attributes(tmp_path, file_type):
    path = tmp_path / "file.txt"
    if file_type in (RFCFile, PFCFile):
        original = file_type()
        original.res_intensity = [100.0]
        original.write(path)
    else:
        path.write_text(
            "----------------- I N I T I A L   P A R A M E T E R S ------------------\n"
            "FWHM (NS): 0.25\n"
            "####################### F I N A L  R E S U L T S #######################\n"
            "RESOLUTION FUNCTION:\n"
            "FWHM (NS): 0.25\n"
            "STD DEVIATIONS: 0.01\n"
        )

    obj = file_type.read(path)

    assert obj.path == path
    assert obj.res_fwhm is not None
    if file_type is RFCOutFile:
        assert obj.res_fwhm_std == [0.01]
    with pytest.raises(AttributeError, match="something"):
        obj.something = 5
    assert not hasattr(obj, "something")
