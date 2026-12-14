import pytest

from palspal.inputter import PFCFile


PFC_INPUT = """POSITRONFIT DATA BLOCK 1: OUTPUT OPTIONS
0000
POSITRONFIT DATA BLOCK 2: SPECTRUM
8192
(i7,9i8)
spectrum.dat
Test spectrum
0
POSITRONFIT DATA BLOCK 3: CHANNEL RANGES. TIME SCALE. TIME-ZERO.
258 3254 308 3254
0.006144
G
312.0
POSITRONFIT DATA BLOCK 4: RESOLUTION FUNCTION
2
0.1355 0.1782
60.0 40.0
0.0 0.0
POSITRONFIT DATA BLOCK 5: LIFETIMES AND INTENSITY CONSTRAINTS
3
FGG
0.125 0.38 1.5
FFF
0.0 0.0 0.0
{first_constraints}
{additional_lifetimes}
POSITRONFIT DATA BLOCK 6: BACKGROUND CONSTRAINTS
2
6.5
POSITRONFIT DATA BLOCK 7: AREA CONSTRAINTS
{area_constraint}
POSITRONFIT DATA BLOCK 8: SOURCE CORRECTION
0
"""

ADDITIONAL_ATTRIBUTES = (
    "lt_components_2",
    "lt_constraint_2",
    "lt_2",
    "ln_constraint_2",
    "ln_broadening_2",
    "int_constraint_2",
    "int_constraint_info_2",
)

FIRST_CONSTRAINTS = [
    pytest.param("0", 0, [], id="first-free"),
    pytest.param("2\n1 3\n20.0 30.0", 2, [[1, 3], [20.0, 30.0]], id="first-fixed"),
    pytest.param(
        "-2\n1 -1 0\n0 1 -1",
        -2,
        [[1.0, -1.0, 0.0], [0.0, 1.0, -1.0]],
        id="first-linear",
    ),
]

ADDITIONAL_CONSTRAINTS = [
    pytest.param(None, None, None, id="additional-absent"),
    pytest.param("", None, None, id="additional-lifetimes-only"),
    pytest.param("0", 0, None, id="additional-free"),
    pytest.param("1\n2\n40.0", 1, "2\n40.0", id="additional-one-fixed"),
    pytest.param(
        "2\n1 2 # Indices\n\n40.0 60.0",
        2,
        "1 2\n40.0 60.0",
        id="additional-two-fixed",
    ),
    pytest.param("-1\n1 -1", -1, "1 -1", id="additional-one-linear"),
    pytest.param(
        "-2\n1 -1 # First row\n\n0.25 -0.5",
        -2,
        "1 -1\n0.25 -0.5",
        id="additional-two-linear",
    ),
]


def write_input(path, first="0", additional=None, area="0"):
    additional_lifetimes = ""
    if additional is not None:
        additional_lifetimes = (
            "# Additional lifetime input\n2\nFG\n0.25 0.8\nGF\n0.01 0.05\n"
            f"{additional}"
        )
    path.write_text(
        PFC_INPUT.format(
            first_constraints=first,
            additional_lifetimes=additional_lifetimes,
            area_constraint=area,
        )
    )


def additional_settings(pfc):
    return {name: getattr(pfc, name) for name in ADDITIONAL_ATTRIBUTES}


@pytest.mark.parametrize("first, first_count, first_data", FIRST_CONSTRAINTS)
@pytest.mark.parametrize("additional, count, data", ADDITIONAL_CONSTRAINTS)
def test_additional_lifetimes_survive_read_write(
    tmp_path, first, first_count, first_data, additional, count, data
):
    path = tmp_path / "input.pfc"
    write_input(path, first=first, additional=additional)
    expected = dict.fromkeys(ADDITIONAL_ATTRIBUTES)
    if additional is not None:
        expected.update(
            lt_components_2=2,
            lt_constraint_2="FG",
            lt_2=[0.25, 0.8],
            ln_constraint_2="GF",
            ln_broadening_2=[0.01, 0.05],
            int_constraint_2=count,
            int_constraint_info_2=data,
        )

    loaded = PFCFile.read(path)

    assert additional_settings(loaded) == expected
    assert loaded.num_int_constraint == first_count
    assert loaded.int_constraint == first_data
    loaded.write(tmp_path / "updated.pfc")
    reloaded = PFCFile.read(tmp_path / "updated.pfc")
    assert additional_settings(reloaded) == expected
    assert reloaded.num_int_constraint == first_count
    assert reloaded.int_constraint == first_data
    assert reloaded.lt == [0.125, 0.38, 1.5]
    assert float(reloaded.bg_fixed) == 6.5


@pytest.mark.parametrize(
    "records, mode, channels, fixed",
    [
        pytest.param("0", 0, None, None, id="free-area"),
        pytest.param("1.0\n275 3200 # Channel range", 1, [275, 3200], None, id="area-range"),
        pytest.param("2\n8.82842E6", 2, None, 8828420.0, id="fixed-area"),
    ],
)
def test_area_constraints_survive_read_write(tmp_path, records, mode, channels, fixed):
    path = tmp_path / "input.pfc"
    write_input(path, additional="-1\n1 -1", area=records)

    loaded = PFCFile.read(path)

    assert loaded.area_constraint == mode
    assert loaded.area_channels == channels
    assert loaded.area_fixed == fixed
    loaded.write(tmp_path / "updated.pfc")
    reloaded = PFCFile.read(tmp_path / "updated.pfc")
    assert reloaded.area_constraint == mode
    assert reloaded.area_channels == channels
    assert reloaded.area_fixed == fixed
    assert [int(value) for value in reloaded.area] == [258, 3254]
    assert reloaded.int_constraint_info_2 == "1 -1"


def test_reparsing_clears_absent_optional_settings(tmp_path):
    path = tmp_path / "input.pfc"
    write_input(path, additional="1\n1\n25.0", area="1\n275 3200")
    loaded = PFCFile.read(path)
    write_input(path)
    loaded._raw_lines = path.read_text().splitlines(keepends=True)

    loaded.parse_settings()

    assert additional_settings(loaded) == dict.fromkeys(ADDITIONAL_ATTRIBUTES)
    assert loaded.area_constraint == 0
    assert loaded.area_channels is None
    assert loaded.area_fixed is None
