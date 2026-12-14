import math

import pytest

from palspal.outputter import PFCOutFile, RFCOutFile


FINAL_HEADER = "####################### F I N A L  R E S U L T S #######################"

RFC_OUTPUT = """{header}
CONVERGENCE OBTAINED AFTER {iterations} ITERATIONS
CHI-SQUARE: {chi2} DEGREES OF FREEDOM: {dof}
REDUCED CHI-SQUARE: 1.2 STD DEVIATION: 0.1
RESOLUTION FUNCTION:
FWHM (NS): 0.1 ***** 0.3
STD DEVIATIONS: FIXED ***** 0.01
INTENSITIES (%): 20 ***** 30
STD DEVIATIONS: 0.2 ***** FIXED
SHIFTS (NS): -0.1 ***** 0.1
STD DEVIATIONS: 0.01 ***** FIXED
LIFETIME COMPONENTS:
LIFETIMES (NS): {values}
STD DEVIATIONS: {stddevs}
INTENSITIES (%): 20 ***** 30
STD DEVIATIONS: FIXED ***** 0.2
BACKGROUND:
COUNTS/CHANNEL: {scalar}
STD DEVIATION: {scalar_std}
TIME-ZERO (CHANNELS): {scalar}
STD DEVIATIONS: {scalar_std}
TOTAL AREA FROM FIT: {scalar} FROM TABLE: 12345
"""

PFC_OUTPUT = """{header}
CONVERGENCE OBTAINED AFTER {iterations} ITERATIONS
CHI-SQUARE: {chi2} DEGREES OF FREEDOM: {dof}
REDUCED CHI-SQUARE: 1.2 STD DEVIATION: 0.1
LIFETIMES (NS): {values}
STD DEVIATIONS: {stddevs}
SIGMA (NS): 0.0 ***** 0.1
STD DEVIATIONS: FIXED ***** 0.01
INTENSITIES (%): 20 ***** 30
STD DEVIATIONS: FIXED ***** 0.2
MEAN LIFETIME (NS): {scalar}
STD DEVIATION: {scalar_std}
BACKGROUND (COUNTS/CHANNEL): {scalar}
STD DEVIATION: {scalar_std}
TIME-ZERO (CHANNELS): {scalar}
STD DEVIATION: {scalar_std}
TOTAL AREA FROM FIT: {scalar} FROM TABLE: 12345
"""


@pytest.fixture(params=[RFCOutFile, PFCOutFile], ids=["rfc", "pfc"])
def output_type(request):
    return request.param


def read_output(tmp_path, output_type, prefix="", **overrides):
    template = RFC_OUTPUT if output_type is RFCOutFile else PFC_OUTPUT
    fields = dict(
        header=FINAL_HEADER,
        iterations="12",
        chi2="240",
        dof="200",
        values="0.125 0.38 1.5",
        stddevs="0.001 0.01 0.1",
        scalar="312.0",
        scalar_std="0.5",
    )
    fields.update(overrides)
    path = tmp_path / "results.out"
    path.write_text(prefix + template.format(**fields))
    return output_type.read(path)


def assert_values(actual, expected):
    assert len(actual) == len(expected)
    for value, wanted in zip(actual, expected):
        if wanted is None:
            assert value is None
        elif math.isnan(wanted):
            assert math.isnan(value)
        else:
            assert value == pytest.approx(wanted)


@pytest.mark.parametrize(
    "record, expected",
    [
        ("***** 0.38 1.5", [math.nan, 0.38, 1.5]),
        ("0.125 ***** 1.5", [0.125, math.nan, 1.5]),
        ("0.125 0.38 *****", [0.125, 0.38, math.nan]),
        ("**** ***** ******", [math.nan, math.nan, math.nan]),
        ("0.125*****1.5", [0.125, math.nan, 1.5]),
        ("1.25E-1 3.8E-1 1.5", [0.125, 0.38, 1.5]),
    ],
)
def test_lifetime_placeholders_preserve_component_positions(tmp_path, output_type, record, expected):
    output = read_output(tmp_path, output_type, values=record)

    values = output.lt if output_type is PFCOutFile else output.lt_lifetime
    assert_values(values, expected)


@pytest.mark.parametrize(
    "record, expected",
    [
        ("FIXED ***** 0.1", [None, math.nan, 0.1]),
        ("***** FIXED 0.1", [math.nan, None, 0.1]),
        ("0.1 ***** FIXED", [0.1, math.nan, None]),
        ("**** ***** ******", [math.nan, math.nan, math.nan]),
        ("FIXED*****0.1", [None, math.nan, 0.1]),
    ],
)
def test_uncertainties_preserve_fixed_and_overflow_entries(tmp_path, output_type, record, expected):
    output = read_output(tmp_path, output_type, stddevs=record)

    values = output.lt_std if output_type is PFCOutFile else output.lt_lifetime_std
    assert_values(values, expected)
    intensity_std = output.intensity_std if output_type is PFCOutFile else output.lt_intensity_std
    assert_values(intensity_std, [None, math.nan, 0.2])


def test_scalar_overflow_is_nan_and_keeps_neighboring_values(tmp_path, output_type):
    output = read_output(
        tmp_path,
        output_type,
        iterations="*****",
        chi2="*****",
        dof="*****",
        scalar="*****",
        scalar_std="*****",
    )

    assert math.isnan(output.iterations)
    assert math.isnan(output.dof)
    assert output.total_area_table == 12345
    assert math.isnan(output.total_area_fit)
    if output_type is PFCOutFile:
        for name in ("chi2", "bg", "bg_std", "timezero", "timezero_std", "mean_lt"):
            assert math.isnan(getattr(output, name))
        assert_values(output.mean_lt_std, [math.nan])
    else:
        for name in ("chi_square", "background", "background_std", "time_zero", "time_zero_std"):
            assert math.isnan(getattr(output, name))


def test_fixed_scalar_uncertainties_are_none(tmp_path, output_type):
    output = read_output(tmp_path, output_type, scalar_std="FIXED")

    if output_type is PFCOutFile:
        assert output.bg_std is None
        assert output.timezero_std is None
        assert_values(output.mean_lt_std, [None])
    else:
        assert output.background_std is None
        assert output.time_zero_std is None


def test_rfc_resolution_values_and_uncertainties_remain_aligned(tmp_path):
    output = read_output(tmp_path, RFCOutFile)

    assert_values(output.res_fwhm, [0.1, math.nan, 0.3])
    assert_values(output.res_fwhm_std, [None, math.nan, 0.01])
    assert_values(output.res_intensity, [20.0, math.nan, 30.0])
    assert_values(output.res_intensity_std, [0.2, math.nan, None])
    assert_values(output.res_shift, [-0.1, math.nan, 0.1])
    assert_values(output.res_shift_std, [0.01, math.nan, None])


def test_rfc_missing_uncertainty_line_does_not_shift_later_uncertainties(tmp_path):
    template = RFC_OUTPUT.replace("STD DEVIATIONS: FIXED ***** 0.01\n", "")
    path = tmp_path / "results.out"
    path.write_text(
        template.format(
            header=FINAL_HEADER,
            iterations=12,
            chi2=240,
            dof=200,
            values="0.125 0.38 1.5",
            stddevs="FIXED ***** 0.1",
            scalar=312.0,
            scalar_std=0.5,
        )
    )

    output = RFCOutFile.read(path)

    assert output.res_fwhm_std is None
    assert_values(output.res_intensity_std, [0.2, math.nan, None])
    assert_values(output.res_shift_std, [0.01, math.nan, None])


def test_pfc_initial_source_and_uncorrected_lists_preserve_placeholders(tmp_path):
    prefix = """TIME SCALE: *****
AREA RANGE STARTS IN CH ***** END IN CH 3254
FIT RANGE STARTS IN CH 308 ENDS IN CH *****
----------------- I N I T I A L   P A R A M E T E R S ------------------
FWHM (NS): 0.1 ***** 0.3
INTENSITIES (%): 20 ***** 30
SHIFTS (NS): -0.1 ***** 0.1
TIME-ZERO: ***** G
LIFETIMES (NS): 0.125F *****G 1.5G
SIGMA (NS): 0.0F *****G 0.1F
----- R E S U L T S  B E F O R E  S O U R C E  C O R R E C T I O N -----
CONVERGENCE OBTAINED AFTER ***** ITERATIONS
CHI-SQUARE: ***** DEGREES OF FREEDOM: *****
LIFETIMES (NS): 0.125 ***** 1.5
INTENSITIES (%): 20 ***** 30
------------------- S O U R C E  C O R R E C T I O N -------------------
LIFETIMES (NS): 0.125 ***** 1.5
INTENSITIES (%): 20 ***** 30
"""
    output = read_output(tmp_path, PFCOutFile, prefix=prefix)

    assert math.isnan(output.timescale)
    assert_values(output.area, [math.nan, 3254])
    assert_values(output.fit, [308, math.nan])
    assert_values(output.res_fwhm, [0.1, math.nan, 0.3])
    assert_values(output.res_intensity, [20.0, math.nan, 30.0])
    assert_values(output.res_shift, [-0.1, math.nan, 0.1])
    assert math.isnan(output.init_timezero)
    assert output.timezero_constraint == "G"
    assert_values(output.init_lt, [0.125, math.nan, 1.5])
    assert output.lt_constraint == ["F", "G", "G"]
    assert_values(output.init_ln_broadening, [0.0, math.nan, 0.1])
    assert output.ln_constraint == ["F", "G", "F"]
    assert math.isnan(output.no_corr_iterations)
    assert math.isnan(output.no_corr_chi2)
    assert math.isnan(output.no_corr_dof)
    assert_values(output.no_corr_lt, [0.125, math.nan, 1.5])
    assert_values(output.no_corr_intensity, [20.0, math.nan, 30.0])
    assert_values(output.source_lt, [0.125, math.nan, 1.5])
    assert_values(output.source_intensity, [20.0, math.nan, 30.0])
    assert_values(output.ln_broadening, [0.0, math.nan, 0.1])
    assert_values(output.ln_broadening_std, [None, math.nan, 0.01])


def test_absent_results_remain_none(tmp_path, output_type):
    path = tmp_path / "empty.out"
    path.write_text("")

    output = output_type.read(path)

    values = output.lt if output_type is PFCOutFile else output.lt_lifetime
    assert values is None
