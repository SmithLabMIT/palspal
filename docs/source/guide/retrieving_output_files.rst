.. _retrieving-output-files:

Retrieving Output Files
=======================

The tables below list all output fields exposed by
``palspal.outputter.PFCOutFile`` and ``palspal.outputter.RFCOutFile``.
Both classes read ``.out`` files: use ``PFCOutFile`` for a POSITRONFIT run
from a ``.pfc`` file and ``RFCOutFile`` for a RESOLUTIONFIT run from a
``.rfc`` file.

Load the output with ``read()`` and retrieve values from its attributes:

.. code-block:: python

   from palspal.outputter import PFCOutFile, RFCOutFile

   pfc = PFCOutFile.read("positron.out")
   timezero = pfc.timezero
   timezero_std = pfc.timezero_std

   rfc = RFCOutFile.read("resolution.out")
   resolution_fwhm = rfc.res_fwhm

Supplying a path to the constructor sets its location but does not read the
file. Both classes expose ``path`` as a ``pathlib.Path`` (or ``None``).

Existing attributes remain editable. Assigning an unknown attribute name to
either output class raises ``AttributeError``.

Values use the units printed by PALSfit3. Component lists follow the order in
the output. Unless stated otherwise, a field is ``None`` when no value was
parsed. Initial PFC lifetime, broadening, and constraint lists start empty.
Standard-deviation lists can contain ``None`` for components marked
``FIXED``. Asterisks such as ``*****`` generally indicate that a numeric
value could not fit the output format. They do not establish its exact value
or whether it is infinite. Both readers return ``float("nan")`` for these
entries, preserving their positions in component lists. Scalar numeric
fields also return NaN when printed as asterisks.

For example, ``0.125 ***** 1.500`` becomes ``[0.125, nan, 1.5]``, and
``FIXED ***** 0.010`` on a standard-deviation line becomes
``[None, nan, 0.01]``. Check for NaN with ``math.isnan()``:

.. code-block:: python

   import math

   for lifetime in pfc.lt or []:
       if math.isnan(lifetime):
           print("Lifetime unavailable in the output")

PFC File
--------

.. list-table::
   :header-rows: 1
   :widths: 45 35 35

   * - PALSfit3 label / quantity
     - PALSpal variable
     - Type / value
   * - **Header and Fit Status**
     -
     -
   * - Fit unsuccessful flag check
     - ``success``
     - ``bool``; ``False`` if ``FIT UNSUCCESSFUL`` appears, otherwise ``True``
   * - Spectrum file
     - ``spectrum_path``
     - ``None``; not currently populated
   * - Time scale (ns/channel)
     - ``timescale``
     - ``float``
   * - Area range (channels)
     - ``area``
     - ``[start_channel, end_channel]`` (integers)
   * - Fit range (channels)
     - ``fit``
     - ``[start_channel, end_channel]`` (integers)
   * - **Initial Parameters**
     -
     -
   * - Resolution FWHM (ns)
     - ``res_fwhm``
     - ``list[float]``
   * - Resolution intensities (%)
     - ``res_intensity``
     - ``list[float]``
   * - Resolution shifts (ns)
     - ``res_shift``
     - ``list[float]``
   * - Initial time zero (channel)
     - ``init_timezero``
     - ``float``
   * - Time zero guessed or fixed
     - ``timezero_constraint``
     - ``"G"``, ``"F"``, or ``None``
   * - Initial lifetimes (ns)
     - ``init_lt``
     - ``list[float]``
   * - Lifetimes guessed or fixed
     - ``lt_constraint``
     - List of ``"G"``, ``"F"``, or ``None``
   * - Initial log-normal sigma (ns)
     - ``init_ln_broadening``
     - ``list[float]``
   * - Sigma guessed or fixed
     - ``ln_constraint``
     - List of ``"G"``, ``"F"``, or ``None``
   * - **Results Before Source Correction**
     -
     -
   * - Iterations
     - ``no_corr_iterations``
     - ``int``
   * - Convergence obtained
     - ``no_corr_converged``
     - ``bool``
   * - Chi-square
     - ``no_corr_chi2``
     - ``float``
   * - Degrees of freedom
     - ``no_corr_dof``
     - ``int``
   * - Lifetimes (ns)
     - ``no_corr_lt``
     - ``list[float]``
   * - Intensities (%)
     - ``no_corr_intensity``
     - ``list[float]``
   * - Background (counts/channel)
     - ``no_corr_bg``
     - ``float``
   * - Time zero (channel)
     - ``no_corr_timezero``
     - ``float``
   * - Total area from fit (counts)
     - ``no_corr_total_area_fit``
     - ``float``
   * - Total area from table (counts)
     - ``no_corr_total_area_table``
     - ``float``
   * - **Source Correction Input**
     -
     -
   * - Source lifetimes (ns)
     - ``source_lt``
     - ``list[float]``
   * - Relative source intensities (%)
     - ``source_intensity``
     - ``list[float]``
   * - Total source contribution (%)
     - ``source_total``
     - ``float``
   * - **Final Fit Statistics**
     -
     -
   * - Convergence obtained
     - ``converged``
     - ``bool``
   * - Iterations
     - ``iterations``
     - ``int``
   * - Chi-square
     - ``chi2``
     - ``float``
   * - Degrees of freedom
     - ``dof``
     - ``int``
   * - Reduced chi-square
     - ``reduced_chi2``
     - ``float``
   * - Standard deviation of reduced chi-square
     - ``reduced_chi2_std``
     - ``float``
   * - Significance of an imperfect model
     - ``significance``
     - ``float``; value as printed in the output
   * - **Final Lifetimes and Intensities**
     -
     -
   * - Lifetimes (ns)
     - ``lt``
     - ``list[float]``
   * - Lifetime standard deviations (ns)
     - ``lt_std``
     - List of ``float`` / ``None``
   * - Log-normal sigma (ns)
     - ``ln_broadening``
     - ``list[float]``
   * - Sigma standard deviations (ns)
     - ``ln_broadening_std``
     - List of ``float`` / ``None``
   * - Intensities (%)
     - ``intensity``
     - ``list[float]``
   * - Intensity standard deviations (percentage points)
     - ``intensity_std``
     - List of ``float`` / ``None``
   * - Mean lifetime (ns)
     - ``mean_lt``
     - ``float``
   * - Mean lifetime standard deviation (ns)
     - ``mean_lt_std``
     - List of ``float`` / ``None``; normally one entry
   * - **Final Background, Time Zero, and Area**
     -
     -
   * - Background (counts/channel)
     - ``bg``
     - ``float``
   * - Background standard deviation (counts/channel)
     - ``bg_std``
     - ``float``
   * - Time zero (channel)
     - ``timezero``
     - ``float``
   * - Time zero standard deviation (channels)
     - ``timezero_std``
     - ``float``
   * - Total area from fit (counts)
     - ``total_area_fit``
     - ``float``
   * - Total area from table (counts)
     - ``total_area_table``
     - ``float``

The ``res_*`` fields contain the resolution function supplied to the lifetime
fit, read from the header or initial-parameters section. The ``no_corr_*``
and ``source_*`` fields are populated only when their sections are present.
Use ``converged`` to check final convergence; ``success`` records whether the
output contains an explicit unsuccessful-fit message.

RFC File
--------

.. list-table::
   :header-rows: 1
   :widths: 45 35 35

   * - PALSfit3 label / quantity
     - PALSpal variable
     - Type / value
   * - **Final Fit Statistics**
     -
     -
   * - Convergence obtained
     - ``converged``
     - ``None``; not currently populated
   * - Iterations
     - ``iterations``
     - ``int``
   * - Chi-square
     - ``chi_square``
     - ``float``
   * - Degrees of freedom
     - ``dof``
     - ``int``
   * - Reduced chi-square
     - ``reduced_chi_square``
     - ``float``
   * - Standard deviation of reduced chi-square
     - ``reduced_chi_square_std``
     - ``float``
   * - **Final Resolution Function**
     -
     -
   * - FWHM (ns)
     - ``res_fwhm``
     - ``list[float]``
   * - FWHM standard deviations (ns)
     - ``res_fwhm_std``
     - List of ``float`` / ``None``
   * - Intensities (%)
     - ``res_intensity``
     - ``list[float]``
   * - Intensity standard deviations (percentage points)
     - ``res_intensity_std``
     - List of ``float`` / ``None``
   * - Shifts (ns)
     - ``res_shift``
     - ``list[float]``
   * - Shift standard deviations (ns)
     - ``res_shift_std``
     - List of ``float`` / ``None``
   * - **Final Lifetimes and Intensities**
     -
     -
   * - Lifetimes (ns)
     - ``lt_lifetime``
     - ``list[float]``
   * - Lifetime standard deviations (ns)
     - ``lt_lifetime_std``
     - List of ``float`` / ``None``
   * - Intensities (%)
     - ``lt_intensity``
     - ``list[float]``
   * - Intensity standard deviations (percentage points)
     - ``lt_intensity_std``
     - List of ``float`` / ``None``
   * - **Final Background, Time Zero, and Area**
     -
     -
   * - Background (counts/channel)
     - ``background``
     - ``float``
   * - Background standard deviation (counts/channel)
     - ``background_std``
     - ``float``
   * - Time zero (channel)
     - ``time_zero``
     - ``float``
   * - Time zero standard deviation (channels)
     - ``time_zero_std``
     - ``float``
   * - Total area from fit (counts)
     - ``total_area_fit``
     - ``float``
   * - Total area from table (counts)
     - ``total_area_table``
     - ``float``

``RFCOutFile`` reads the final-results section. Its convergence status
currently remains ``None``.
