"""Read PALSfit3 fit results from ``.out`` files.

Use :class:`PFCOutFile` for POSITRONFIT output and :class:`RFCOutFile` for
RESOLUTIONFIT output. Call ``read(path)`` to load a file, then access the
parsed result attributes. Field definitions and units are listed in
:ref:`retrieving-output-files`.
"""

import re
from math import isnan
from pathlib import Path

#from network import constraint


def _output_float(token):
    return float("nan") if token.startswith("*") else float(token)


def _int_or_nan(value):
    return value if isnan(value) else int(value)


class RFCOutFile:
    """Read final results from a PALSfit3 RESOLUTIONFIT ``.out`` file.

    Load a file with ``RFCOutFile.read(path)``. The available output attributes
    and their units are listed in :ref:`retrieving-output-files`.

    Passing ``path`` to the constructor sets the file location without reading
    it. Result attributes start as ``None`` until populated by ``read()``.
    """

    __slots__ = (
        "path",
        "_raw_lines",
        "converged",
        "iterations",
        "chi_square",
        "dof",
        "reduced_chi_square",
        "reduced_chi_square_std",
        "res_fwhm",
        "res_fwhm_std",
        "res_intensity",
        "res_intensity_std",
        "res_shift",
        "res_shift_std",
        "lt_lifetime",
        "lt_lifetime_std",
        "lt_intensity",
        "lt_intensity_std",
        "background",
        "background_std",
        "time_zero",
        "time_zero_std",
        "total_area_fit",
        "total_area_table",
    )

    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self._raw_lines = []

        # global fit stats
        self.converged = None
        self.iterations = None
        self.chi_square = None
        self.dof = None
        self.reduced_chi_square = None
        self.reduced_chi_square_std = None

        # Resolution final
        self.res_fwhm = None
        self.res_fwhm_std = None
        self.res_intensity = None
        self.res_intensity_std = None
        self.res_shift = None
        self.res_shift_std = None

        # Lifetime final
        self.lt_lifetime = None
        self.lt_lifetime_std = None
        self.lt_intensity = None
        self.lt_intensity_std = None

        # Background + time-zero
        self.background = None
        self.background_std = None
        self.time_zero = None
        self.time_zero_std = None

        # Total area
        self.total_area_fit = None
        self.total_area_table = None

    @classmethod
    def read(cls, file_in):
        """Load a RESOLUTIONFIT output file and return its parsed results.

        Args:
            file_in (str or pathlib.Path): Path to the PALSfit3 ``.out`` file.

        Returns:
            RFCOutFile: A new object containing the available fit results.
        """
        obj = cls(file_in)
        file_in = Path(file_in)

        with open(file_in, "r") as f:
            obj._raw_lines = f.readlines()

        obj.parse_settings()
        return obj

    # -------- helpers --------
    _float_re = re.compile(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?")
    _value_re = re.compile(rf"{_float_re.pattern}|\*+")

    @classmethod
    def _floats_in_line(cls, s):
        return [_output_float(x) for x in cls._value_re.findall(s)]

    @classmethod
    def _stddevs_in_line_allow_fixed(cls, s):
        """
        Return numbers, NaN for asterisks, and None for 'FIXED', in order.
        """
        if ":" in s:
            s = s.split(":", 1)[1]
        toks = re.findall(rf"FIXED|{cls._value_re.pattern}", s, re.IGNORECASE)
        out = []
        for t in toks:
            if t.upper().startswith("FIXED"):
                out.append(None)
            else:
                out.append(_output_float(t))
        return out

    # -------- parser --------
    def parse_settings(self):
        lines = self._raw_lines

        in_final = False
        in_res = False
        in_lt = False
        in_bg = False
        in_t0 = False
        std_target = None

        for raw in lines:
            line = raw.rstrip("\n").lower()

            # Enter final results section
            if "F I N A L  R E S U L T S".lower() in line:
                in_final = True
                continue

            if not in_final:
                # still can parse some global lines if desired, but easiest is parse after FINAL
                continue

            # ---- global stats ----
            if "CONVERGENCE".lower() in line and "ITERATIONS".lower() in line:
                # Extract iteration count
                vals = self._floats_in_line(line)
                if vals:
                    self.iterations = _int_or_nan(vals[0])
                # Determine convergence status
                if "NOT OBTAINED" in line:
                    self.converged = False
                elif "OBTAINED" in line:
                    self.converged = True
                continue


            if "CHI-SQUARE".lower() in line and "DEGREES OF FREEDOM".lower() in line:
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.chi_square = float(vals[0])
                    self.dof = _int_or_nan(vals[1])
                continue

            if "REDUCED CHI-SQUARE".lower() in line:
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.reduced_chi_square = float(vals[0])
                    self.reduced_chi_square_std = float(vals[1])
                continue

            # ---- section toggles ----
            if line.strip().startswith("RESOLUTION FUNCTION:".lower()):
                in_res, in_lt, in_bg, in_t0 = True, False, False, False
                continue

            if line.strip().startswith("LIFETIME COMPONENTS:".lower()):
                in_res, in_lt, in_bg, in_t0 = False, True, False, False
                continue

            if line.strip().startswith("BACKGROUND:".lower()):
                in_res, in_lt, in_bg, in_t0 = False, False, True, False
                continue

            if line.strip().startswith("TIME-ZERO".lower()):
                in_res, in_lt, in_bg, in_t0 = False, False, False, True
                # Note: the time-zero value is on the same line after ':'
                vals = self._floats_in_line(line)
                if vals:
                    self.time_zero = float(vals[0])
                continue

            # ---- parse inside RESOLUTION ----
            if in_res:
                if "FWHM (NS)".lower() in line and ":" in line:
                    self.res_fwhm = self._floats_in_line(line)
                    std_target = "res_fwhm_std"
                    continue
                if "INTENSITIES (%)".lower() in line and ":" in line:
                    self.res_intensity = self._floats_in_line(line)
                    std_target = "res_intensity_std"
                    continue
                if "SHIFTS (NS)".lower() in line and ":" in line:
                    self.res_shift = self._floats_in_line(line)
                    std_target = "res_shift_std"
                    continue
                if "STD DEVIATIONS".lower() in line and ":" in line:
                    if std_target is not None:
                        setattr(self, std_target, self._stddevs_in_line_allow_fixed(line))
                        std_target = None
                    continue

            # ---- parse inside LIFETIME ----
            if in_lt:
                if "LIFETIMES (NS)".lower() in line and ":" in line:
                    self.lt_lifetime = self._floats_in_line(line)
                    std_target = "lt_lifetime_std"
                    continue
                if "INTENSITIES (%)".lower() in line and ":" in line:
                    self.lt_intensity = self._floats_in_line(line)
                    std_target = "lt_intensity_std"
                    continue
                if "STD DEVIATIONS".lower() in line and ":" in line:
                    if std_target is not None:
                        setattr(self, std_target, self._stddevs_in_line_allow_fixed(line))
                        std_target = None
                    continue

            # ---- parse BACKGROUND ----
            if in_bg:
                if "COUNTS/CHANNEL".lower() in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.background = float(vals[0])
                    continue
                if "STD DEVIATION".lower() in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.background_std = float(vals[0])
                    continue

            # ---- parse TIME-ZERO std dev ----
            if in_t0:
                if "STD DEVIATIONS".lower() in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.time_zero_std = float(vals[0])
                    continue

            # ---- total area ----
            if line.strip().startswith("TOTAL AREA".lower()):
                # "TOTAL AREA   FROM FIT         : 8.82842E+06     FROM TABLE : 7.20363E+06"
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.total_area_fit = float(vals[0])
                    self.total_area_table = float(vals[1])
                continue


class PFCOutFile:
    """Read results from a PALSfit3 POSITRONFIT ``.out`` file.

    Load a file with ``PFCOutFile.read(path)``. Attributes include initial
    parameters, results before source correction, source corrections, and
    final fit results. Field definitions and units are listed in
    :ref:`retrieving-output-files`.

    Passing ``path`` to the constructor sets the file location without reading
    it. Missing results remain ``None``; initial lifetime, broadening, and
    constraint lists start empty.
    """

    __slots__ = (
        "path",
        "_raw_lines",
        "spectrum_path",
        "success",
        "timescale",
        "area",
        "fit",
        "res_fwhm",
        "res_intensity",
        "res_shift",
        "init_timezero",
        "timezero_constraint",
        "init_lt",
        "lt_constraint",
        "init_ln_broadening",
        "ln_constraint",
        "no_corr_iterations",
        "no_corr_converged",
        "no_corr_chi2",
        "no_corr_dof",
        "no_corr_lt",
        "no_corr_intensity",
        "no_corr_bg",
        "no_corr_timezero",
        "no_corr_total_area_fit",
        "no_corr_total_area_table",
        "source_lt",
        "source_intensity",
        "source_total",
        "converged",
        "iterations",
        "chi2",
        "dof",
        "reduced_chi2",
        "reduced_chi2_std",
        "significance",
        "lt",
        "lt_std",
        "ln_broadening",
        "ln_broadening_std",
        "intensity",
        "intensity_std",
        "mean_lt",
        "mean_lt_std",
        "bg",
        "bg_std",
        "timezero",
        "timezero_std",
        "total_area_fit",
        "total_area_table",
    )

    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self._raw_lines = []

        # Block 2 data (Spectrum)
        self.spectrum_path = None  # TODO
        self.success = True
        self.timescale = None
        self.area = None
        self.fit = None
        self.res_fwhm = None
        self.res_intensity = None
        self.res_shift = None
        self.init_timezero = None
        self.timezero_constraint = None
        self.init_lt = []
        self.lt_constraint = []
        self.init_ln_broadening = []
        self.ln_constraint = []
        self.no_corr_iterations = None
        self.no_corr_converged = None
        self.no_corr_chi2 = None
        self.no_corr_dof = None
        self.no_corr_lt = None
        self.no_corr_intensity = None
        self.no_corr_bg = None
        self.no_corr_timezero = None
        self.no_corr_total_area_fit = None
        self.no_corr_total_area_table = None
        self.source_lt = None
        self.source_intensity = None
        self.source_total = None
        self.converged = None
        self.iterations = None
        self.chi2 = None
        self.dof = None
        self.reduced_chi2 = None
        self.reduced_chi2_std = None
        self.significance = None
        self.lt = None
        self.lt_std = None
        self.ln_broadening = None
        self.ln_broadening_std = None
        self.intensity = None
        self.intensity_std = None
        self.mean_lt = None
        self.mean_lt_std = None
        self.bg = None
        self.bg_std = None
        self.timezero = None
        self.timezero_std = None
        self.total_area_fit = None
        self.total_area_table = None

    @classmethod
    def read(cls, file_in):
        """Load a POSITRONFIT output file and return its parsed results.

        Args:
            file_in (str or pathlib.Path): Path to the PALSfit3 ``.out`` file.

        Returns:
            PFCOutFile: A new object containing the available fit results.
        """
        obj = cls(file_in)
        file_in = Path(file_in)

        with open(file_in, "r") as f:
            obj._raw_lines = f.readlines()

        obj.parse_settings()
        return obj
    
    # -------- helpers --------
    _float_re = re.compile(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?")
    _value_re = re.compile(rf"{_float_re.pattern}|\*+")

    @classmethod
    def _floats_in_line(cls, s):
        return [_output_float(x) for x in cls._value_re.findall(s)]

    @classmethod
    def _stddevs_in_line_allow_fixed(cls, s):
        """
        Return numbers, NaN for asterisks, and None for 'FIXED', in order.
        """
        if ":" in s:
            s = s.split(":", 1)[1]
        toks = re.findall(rf"FIXED|{cls._value_re.pattern}", s, re.IGNORECASE)
        out = []
        for t in toks:
            if t.upper().startswith("FIXED"):
                out.append(None)
            else:
                out.append(_output_float(t))
        return out
    
    # -------- parser --------
    def parse_settings(self):
        lines = self._raw_lines

        # ---- state flags ----
        in_initial = False
        in_no_corr_results = False
        in_source_corr = False
        no_source_corr = False
        in_final = False

        # ---- small helper ----
        def has(s, key):  # safe contains
            return key in s

        def next_stddevs(i):
            for raw in lines[i + 1:]:
                if not raw.strip():
                    continue
                if not raw.strip().lower().startswith("std deviation"):
                    return []
                return self._stddevs_in_line_allow_fixed(raw)
            return []

        for i, raw in enumerate(lines):
            line = raw.rstrip("\n").lower()
            # -------------------------
            # Global / section switches
            # -------------------------
            if "----------------- I N I T I A L   P A R A M E T E R S ------------------".lower() in line:
                in_initial = True
                in_no_corr_results = False
                in_source_corr = False
                in_final = False
                continue

            if "----- R E S U L T S  B E F O R E  S O U R C E  C O R R E C T I O N -----".lower() in line:
                in_initial = False
                in_no_corr_results = True
                in_source_corr = False
                in_final = False
                continue

            if "------------------- S O U R C E  C O R R E C T I O N -------------------".lower() in line:
                in_initial = False
                in_no_corr_results = False
                in_source_corr = True
                in_final = False
                continue

            # explicit "no source correction" banner (means: there is no before-corr results block)
            if "N O  S O U R C E  C O R R E C T I O N".lower() in line:
                in_initial = False
                in_no_corr_results = False
                in_source_corr = False
                no_source_corr = True
                continue

            if "####################### F I N A L  R E S U L T S #######################".lower() in line:
                in_initial = False
                in_no_corr_results = False
                in_source_corr = False
                in_final = True
                continue

            if "######################### P O S I T R O N F I T ########################".lower() in line:
                in_initial = False
                in_no_corr_results = False
                in_source_corr = False
                in_final = False
                continue

            # -------------------------
            # Parse "header-ish" values
            # -------------------------

            if "FIT UNSUCCESSFUL".lower() in line:
                self.success = False

            if has(line, "time scale"):
                vals = self._floats_in_line(line)
                self.timescale = float(vals[0])
                continue

            if has(line, "area range") and "starts in ch" in line and "end in ch" in line:
                vals = self._floats_in_line(line)
                self.area = [_int_or_nan(vals[0]), _int_or_nan(vals[1])]
                continue

            if has(line, "fit range") and "starts in ch" in line and "ends in ch" in line:
                vals = self._floats_in_line(line)
                self.fit = [_int_or_nan(vals[0]), _int_or_nan(vals[1])]
                continue


            # IF PATFIT is used, these will show up in the header
            if has(line, "resolution") and has(line, "fwhm"):
                vals = self._floats_in_line(line)
                self.res_fwhm = [float(x) for x in vals]
                continue

            if has(line, "function") and has(line, "intensities"):
                vals = self._floats_in_line(line)
                self.res_intensity = [float(x) for x in vals]
                continue

            if line.strip().startswith("shifts"):
                vals = self._floats_in_line(line)
                self.res_shift = [float(x) for x in vals]
                continue

            # -------------------------
            # Initial parameters block
            # -------------------------
            if in_initial:
                # PALSfit3 is used, these will show up in the initial parameters block
                if line.strip().startswith("fwhm"):
                    vals = self._floats_in_line(line)
                    self.res_fwhm = [float(x) for x in vals]
                    continue

                if line.strip().startswith("intensities"):
                    vals = self._floats_in_line(line)
                    self.res_intensity = [float(x) for x in vals]
                    continue

                if line.strip().startswith("shifts"):
                    vals = self._floats_in_line(line)
                    self.res_shift = [float(x) for x in vals]
                    continue

                if line.strip().startswith("time-zero"):
                    vals = self._floats_in_line(line)
                    self.init_timezero = float(vals[0])
                    constraint = line.rstrip()[-1:].upper()
                    self.timezero_constraint = constraint if constraint in ("F", "G") else None

                if line.strip().startswith("lifetimes"):
                    for match in re.finditer(rf"({self._value_re.pattern})\s*([FG])?", line, re.IGNORECASE):
                        self.init_lt.append(_output_float(match.group(1)))
                        constraint = match.group(2)
                        self.lt_constraint.append(constraint.upper() if constraint else None)
                    continue

                if line.strip().startswith("sigma"):
                    for match in re.finditer(rf"({self._value_re.pattern})\s*([FG])?", line, re.IGNORECASE):
                        self.init_ln_broadening.append(_output_float(match.group(1)))
                        constraint = match.group(2)
                        self.ln_constraint.append(constraint.upper() if constraint else None)
                    continue

            # -----------------------------------------
            # Results BEFORE source correction (optional)
            # -----------------------------------------
            if in_no_corr_results:
                if "convergence" in line and "iterations" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.no_corr_iterations = _int_or_nan(vals[0])
                    if "not obtained" in line:
                        self.no_corr_converged = False
                    elif "obtained" in line:
                        self.no_corr_converged = True
                    continue

                if "chi-square" in line and "degrees of freedom" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.no_corr_chi2 = float(vals[0])
                        self.no_corr_dof = _int_or_nan(vals[1])
                    continue

                if "lifetimes" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.no_corr_lt = [float(x) for x in vals]
                    continue

                if "intensities" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.no_corr_intensity = [float(x) for x in vals]
                    continue

                if line.strip().startswith("background"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.no_corr_bg = float(vals[0])
                    continue

                if line.strip().startswith("time-zero"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.no_corr_timezero = float(vals[0])
                    continue

                if line.strip().startswith("total area"):
                    # grabs both FROM FIT and FROM TABLE
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.no_corr_total_area_fit = float(vals[0])
                        self.no_corr_total_area_table = float(vals[1])
                    continue

            # -------------------------
            # Source correction (optional)
            # -------------------------
            if in_source_corr:
                if "lifetimes" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.source_lt = [float(x) for x in vals]
                    continue

                if "intensities" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.source_intensity = [float(x) for x in vals]
                    continue

                if "total" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.source_total = float(vals[0])
                    continue

            # -------------------------
            # Final results (always)
            # -------------------------
            if in_final:
                if "convergence" in line and "iterations" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.iterations = _int_or_nan(vals[0])
                    if "not obtained" in line:
                        self.converged = False
                    elif "obtained" in line:
                        self.converged = True
                    continue

                if "chi-square" in line and "degrees of freedom" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.chi2 = float(vals[0])
                        self.dof = _int_or_nan(vals[1])
                    continue

                if "reduced chi-square" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.reduced_chi2 = float(vals[0])
                        self.reduced_chi2_std = float(vals[1])
                    continue

                if "imperfect model" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 1:
                        self.significance = float(vals[0])
                    continue

                # lifetimes and lifetime stddevs
                if "lifetimes" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.lt = [float(x) for x in vals]
                    vals = next_stddevs(i)
                    if vals:
                        self.lt_std = vals
                    continue

                # sigma and sigma stddevs
                if "sigma" in line:
                    vals = self._floats_in_line(line)
                    self.ln_broadening = [float(x) for x in vals] if vals else None
                    vals = next_stddevs(i)
                    if vals:
                        self.ln_broadening_std = vals
                    continue

                # intensities and intensity stddevs
                if "intensities" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.intensity = [float(x) for x in vals]
                    vals = next_stddevs(i)
                    if vals:
                        self.intensity_std = vals
                    
                    continue

                # mean lifetime + std
                if "mean lifetime" in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.mean_lt = float(vals[0])
                    vals = next_stddevs(i)
                    if vals:
                        self.mean_lt_std = vals
                    continue

                # background + std
                if line.strip().startswith("background"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.bg = float(vals[0])
                    vals = next_stddevs(i)
                    if vals:
                        self.bg_std = vals[0]
                    continue

                # time-zero + std
                if line.strip().startswith("time-zero"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.timezero = float(vals[0])
                    vals = next_stddevs(i)
                    if vals:
                        self.timezero_std = vals[0]
                    continue

                # total area
                if line.strip().startswith("total area"):
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.total_area_fit = float(vals[0])
                        self.total_area_table = float(vals[1])
                    continue
