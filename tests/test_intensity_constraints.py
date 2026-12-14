import pytest

from palspal.inputter import PFCFile, RFCFile


CONSTRAINT_CASES = [
    pytest.param(0, [], "0 # Free intensities", id="free"),
    pytest.param(1, [[2], [25.0]], "1\n2\n25.0", id="one-fixed"),
    pytest.param(
        2, [[1, 3], [20.0, 30.0]], "2\n1 3 # Component indices\n20.0 30.0", id="two-fixed"
    ),
    pytest.param(-1, [[1.0, -1.0, 0.0]], "-1\n1.0 -1.0 0.0", id="one-linear"),
    pytest.param(
        -2,
        [[1.0, -1.0, 0.0], [0.0, 1.0, -1.0]],
        "-2\n1.0 -1.0 0.0 # First constraint\n\n0.0 1.0 -1.0",
        id="two-linear",
    ),
]


@pytest.fixture(params=[RFCFile, PFCFile], ids=["rfc", "pfc"])
def file_type(request):
    return request.param


def input_text(file_type, constraints):
    """Independent input records for each format, with three sample lifetimes."""
    if file_type is RFCFile:
        prefix = "RESOLUTIONFIT"
        timezero_flag = ""
        resolution = "2\nGF\n0.1355 0.1782\n60.0 40.0\nFF\n0.0 0.0"
        broadening = ""
        extra_blocks = ""
    else:
        prefix = "POSITRONFIT"
        timezero_flag = "G\n"
        resolution = "2\n0.1355 0.1782\n60.0 40.0\n0.0 0.0"
        broadening = "FFF\n0.0 0.0 0.0\n"
        extra_blocks = (
            "POSITRONFIT DATA BLOCK 7: AREA CONSTRAINTS\n0\n"
            "POSITRONFIT DATA BLOCK 8: SOURCE CORRECTION\n0\n"
        )

    return (
        f"{prefix} DATA BLOCK 1: OUTPUT OPTIONS\n0000\n"
        f"{prefix} DATA BLOCK 2: SPECTRUM\n"
        "8192\n(i7,9i8)\nspectrum.dat\nTest spectrum\n0\n"
        f"{prefix} DATA BLOCK 3: CHANNEL RANGES. TIME SCALE. TIME-ZERO.\n"
        f"258\n3254\n308\n3254\n0.006144\n{timezero_flag}312.0\n"
        f"{prefix} DATA BLOCK 4: RESOLUTION FUNCTION\n{resolution}\n"
        f"{prefix} DATA BLOCK 5: LIFETIMES AND INTENSITY CONSTRAINTS\n"
        f"3\nFGG\n0.125 0.38 1.5\n{broadening}{constraints}\n"
        f"{prefix} DATA BLOCK 6: BACKGROUND CONSTRAINTS\n2\n6.5\n"
        f"{extra_blocks}"
    )


@pytest.mark.parametrize("count, constraints, records", CONSTRAINT_CASES)
def test_read_intensity_constraints(tmp_path, file_type, count, constraints, records):
    path = tmp_path / "input.txt"
    path.write_text(input_text(file_type, records))

    loaded = file_type.read(path)

    assert loaded.num_int_constraint == count
    assert loaded.int_constraint == constraints
    assert loaded.lt == [0.125, 0.38, 1.5]
    assert float(loaded.bg_fixed) == 6.5


@pytest.mark.parametrize("count, constraints, records", CONSTRAINT_CASES)
def test_write_intensity_constraints(tmp_path, file_type, count, constraints, records):
    path = tmp_path / "input.txt"
    path.write_text(input_text(file_type, "0"))
    editable = file_type.read(path)
    editable.num_int_constraint = count
    editable.int_constraint = constraints
    output = tmp_path / "updated.txt"

    editable.write(output)
    loaded = file_type.read(output)

    assert loaded.num_int_constraint == count
    assert loaded.int_constraint == constraints
    assert loaded.lt == [0.125, 0.38, 1.5]
    assert float(loaded.bg_fixed) == 6.5


def test_missing_constraint_record_defaults_to_free(tmp_path, file_type):
    path = tmp_path / "input.txt"
    path.write_text(input_text(file_type, ""))

    loaded = file_type.read(path)

    assert loaded.num_int_constraint == 0
    assert loaded.int_constraint == []


def test_default_file_has_free_intensities(tmp_path, file_type):
    path = tmp_path / "default.txt"

    file_type().write(path)
    loaded = file_type.read(path)

    assert loaded.num_int_constraint == 0
    assert loaded.int_constraint == []


def test_disabling_constraints_omits_previous_records(tmp_path, file_type):
    path = tmp_path / "input.txt"
    path.write_text(input_text(file_type, "2\n1 3\n20.0 30.0"))
    editable = file_type.read(path)
    editable.num_int_constraint = 0

    editable.write()
    loaded = file_type.read(path)

    assert loaded.num_int_constraint == 0
    assert loaded.int_constraint == []
    assert float(loaded.bg_fixed) == 6.5
