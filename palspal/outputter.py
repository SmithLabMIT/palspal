import re
from pathlib import Path

from networkx import constraint

class RFCOutFile:
    """Provides an OOP approach to the parameters within an .out file from a ResolutionFit (.rfc) run in PALSfit3
    A file can be read in with RFCOutFile.read()
    The attributes are:
        excursions
        job_time
        comment
        in_file
        dataset
        timescale
        area_range
        fit_range
        init_fwhm
        init_intensity
        init_shifts
        converged
        iterations
        chi_square
        dof
        reduced_chi_square
        reduced_chi_square_std
        res_fwhm
        res_fwhm_std
        res_intensity
        res_intensity_std
        res_shift
        res_shift_std
        lt_lifetime
        lt_lifetime_std
        lt_intensity
        lt_intensity_std
        background
        background_std
        time_zero
        time_zero_std
        total_area_fit
        total_area_table
    """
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
        obj = cls(file_in)
        file_in = Path(file_in)

        with open(file_in, "r") as f:
            obj._raw_lines = f.readlines()

        obj.parse_settings()
        return obj

    # -------- helpers --------
    _float_re = re.compile(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?")

    @classmethod
    def _floats_in_line(cls, s):
        return [float(x) for x in cls._float_re.findall(s)]

    @classmethod
    def _stddevs_in_line_allow_fixed(cls, s):
        """
        Returns list containing floats and None for 'FIXED'.
        Assumes tokens after ':' are either 'FIXED' or numbers.
        """
        if ":" in s:
            s = s.split(":", 1)[1]
        toks = s.strip().split()
        out = []
        for t in toks:
            if t.upper().startswith("FIXED"):
                out.append(None)
            else:
                m = cls._float_re.fullmatch(t)
                if m:
                    out.append(float(t))
        return out

    # -------- parser --------
    def parse_settings(self):
        lines = self._raw_lines

        in_final = False
        in_res = False
        in_lt = False
        in_bg = False
        in_t0 = False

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
            if "CONVERGENCE" in line and "ITERATIONS" in line:
                # Extract iteration count
                vals = self._floats_in_line(line)
                if vals:
                    self.iterations = int(vals[0])
                # Determine convergence status
                if "NOT OBTAINED" in line:
                    self.converged = False
                elif "OBTAINED" in line:
                    self.converged = True
                continue


            if "CHI-SQUARE" in line and "DEGREES OF FREEDOM" in line:
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.chi_square = float(vals[0])
                    self.dof = int(vals[1])
                continue

            if "REDUCED CHI-SQUARE" in line:
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.reduced_chi_square = float(vals[0])
                    self.reduced_chi_square_std = float(vals[1])
                continue

            # ---- section toggles ----
            if line.strip().startswith("RESOLUTION FUNCTION:"):
                in_res, in_lt, in_bg, in_t0 = True, False, False, False
                continue

            if line.strip().startswith("LIFETIME COMPONENTS:"):
                in_res, in_lt, in_bg, in_t0 = False, True, False, False
                continue

            if line.strip().startswith("BACKGROUND:"):
                in_res, in_lt, in_bg, in_t0 = False, False, True, False
                continue

            if line.strip().startswith("TIME-ZERO"):
                in_res, in_lt, in_bg, in_t0 = False, False, False, True
                # Note: the time-zero value is on the same line after ':'
                vals = self._floats_in_line(line)
                if vals:
                    self.time_zero = float(vals[0])
                continue

            # ---- parse inside RESOLUTION ----
            if in_res:
                if "FWHM (NS)" in line and ":" in line:
                    self.res_fwhm = self._floats_in_line(line)
                    continue
                if "INTENSITIES (%)" in line and ":" in line:
                    self.res_intensity = self._floats_in_line(line)
                    continue
                if "SHIFTS (NS)" in line and ":" in line:
                    self.res_shift = self._floats_in_line(line)
                    continue
                if "STD DEVIATIONS" in line and ":" in line:
                    # Which std dev line is it? Use what was last set but simplest:
                    # If res_fwhm exists and res_fwhm_std not yet set -> assign there, else if shift std not yet set -> assign there.
                    stds = self._stddevs_in_line_allow_fixed(line)
                    if self.res_fwhm is not None and self.res_fwhm_std is None:
                        self.res_fwhm_std = stds
                    elif self.res_shift is not None and self.res_shift_std is None:
                        self.res_shift_std = stds
                    continue

            # ---- parse inside LIFETIME ----
            if in_lt:
                if "LIFETIMES (NS)" in line and ":" in line:
                    self.lt_lifetime = self._floats_in_line(line)
                    continue
                if "INTENSITIES (%)" in line and ":" in line:
                    self.lt_intensity = self._floats_in_line(line)
                    continue
                if "STD DEVIATIONS" in line and ":" in line:
                    stds = self._stddevs_in_line_allow_fixed(line)
                    if self.lt_lifetime is not None and self.lt_lifetime_std is None:
                        self.lt_lifetime_std = stds
                    elif self.lt_intensity is not None and self.lt_intensity_std is None:
                        # intensity std devs are always numeric in your snippet
                        self.lt_intensity_std = [x for x in stds if x is not None]  # type: ignore
                    continue

            # ---- parse BACKGROUND ----
            if in_bg:
                if "COUNTS/CHANNEL" in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.background = float(vals[0])
                    continue
                if "STD DEVIATION" in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.background_std = float(vals[0])
                    continue

            # ---- parse TIME-ZERO std dev ----
            if in_t0:
                if "STD DEVIATIONS" in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.time_zero_std = float(vals[0])
                    continue

            # ---- total area ----
            if line.strip().startswith("TOTAL AREA"):
                # "TOTAL AREA   FROM FIT         : 8.82842E+06     FROM TABLE : 7.20363E+06"
                vals = self._floats_in_line(line)
                if len(vals) >= 2:
                    self.total_area_fit = float(vals[0])
                    self.total_area_table = float(vals[1])
                continue


class PFCOutFile:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self._raw_lines = []

        # Block 2 data (Spectrum)
        self.spectrum_path = None  # TODO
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
        obj = cls(file_in)
        file_in = Path(file_in)

        with open(file_in, "r") as f:
            obj._raw_lines = f.readlines()

        obj.parse_settings()
        return obj
    
    # -------- helpers --------
    _float_re = re.compile(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?")

    @classmethod
    def _floats_in_line(cls, s):
        return [float(x) for x in cls._float_re.findall(s)]

    @classmethod
    def _stddevs_in_line_allow_fixed(cls, s):
        """
        Returns list containing floats and None for 'FIXED'.
        Assumes tokens after ':' are either 'FIXED' or numbers.
        """
        if ":" in s:
            s = s.split(":", 1)[1]
        toks = s.strip().split()
        out = []
        for t in toks:
            if t.upper().startswith("FIXED"):
                out.append(None)
            else:
                m = cls._float_re.fullmatch(t)
                if m:
                    out.append(float(t))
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

        for raw in lines:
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
            if has(line, "time scale"):
                vals = self._floats_in_line(line)
                self.timescale = float(vals[0])
                continue

            if has(line, "area range") and "starts in ch" in line and "end in ch" in line:
                vals = self._floats_in_line(line)
                self.area = [int(vals[0]), int(vals[1])]
                continue

            if has(line, "fit range") and "starts in ch" in line and "ends in ch" in line:
                vals = self._floats_in_line(line)
                self.fit = [int(vals[0]), int(vals[1])]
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
                    for match in re.finditer(rf"({self._float_re.pattern})\s*([FG])?", line, re.IGNORECASE):
                        self.init_lt.append(float(match.group(1)))
                        constraint = match.group(2)
                        self.lt_constraint.append(constraint.upper() if constraint else None)
                    continue

                if line.strip().startswith("sigma"):
                    for match in re.finditer(rf"({self._float_re.pattern})\s*([FG])?", line, re.IGNORECASE):
                        self.init_ln_broadening.append(float(match.group(1)))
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
                        self.no_corr_iterations = int(vals[0])
                    if "not obtained" in line:
                        self.no_corr_converged = False
                    elif "obtained" in line:
                        self.no_corr_converged = True
                    continue

                if "chi-square" in line and "degrees of freedom" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.no_corr_chi2 = float(vals[0])
                        self.no_corr_dof = int(vals[1])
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
                        self.iterations = int(vals[0])
                    if "not obtained" in line:
                        self.converged = False
                    elif "obtained" in line:
                        self.converged = True
                    continue

                if "chi-square" in line and "degrees of freedom" in line:
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.chi2 = float(vals[0])
                        self.dof = int(vals[1])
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
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.lt_std = vals
                    continue

                # sigma and sigma stddevs (can be *****)
                if "sigma" in line:
                    # if sigma line contains stars, floats_in_line may be empty; treat as None
                    vals = self._floats_in_line(line)
                    self.ln_broadening = [float(x) for x in vals] if vals else None
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.ln_broadening_std = vals
                    continue

                # intensities and intensity stddevs
                if "intensities" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.intensity = [float(x) for x in vals]
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.intensity_std = vals
                    
                    continue

                # mean lifetime + std
                if "mean lifetime" in line and ":" in line:
                    vals = self._floats_in_line(line)
                    if vals:
                        self.mean_lt = float(vals[0])
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.mean_lt_std = vals
                    continue

                # background + std
                if line.strip().startswith("background"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.bg = float(vals[0])
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.bg_std = float(vals[0])
                    continue

                # time-zero + std
                if line.strip().startswith("time-zero"):
                    vals = self._floats_in_line(line)
                    if vals:
                        self.timezero = float(vals[0])
                    vals = self._stddevs_in_line_allow_fixed(line+1)
                    if vals:
                        self.timezero_std = float(vals[0])
                    continue

                # total area
                if line.strip().startswith("total area"):
                    vals = self._floats_in_line(line)
                    if len(vals) >= 2:
                        self.total_area_fit = float(vals[0])
                        self.total_area_table = float(vals[1])
                    continue
