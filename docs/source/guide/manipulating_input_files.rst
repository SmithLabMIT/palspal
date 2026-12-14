.. _manipulating-input-files:

Manipulating Input Files
========================

The tables below list all input settings exposed by
``palspal.inputter.PFCFile`` and ``palspal.inputter.RFCFile``. Values use
PALSfit3 units. The type/value column describes values to assign when editing;
some numeric fields are returned as strings by ``read()``.

Read an existing file, change its attributes, and write the result:

.. code-block:: python

   from palspal.inputter import PFCFile

   pfc = PFCFile.read("input.pfc")
   pfc.timezero = 312.5
   pfc.write("updated.pfc")

Use ``RFCFile`` in the same way for ``.rfc`` files.

Only defined attributes can be assigned. Unknown names raise ``AttributeError``
to catch misspelled settings:

.. code-block:: python

   pfc.something = 5
   # AttributeError: 'PFCFile' object has no attribute 'something'

PFC File
------------------

.. list-table::
   :header-rows: 1
   :widths: 45 35 35

   * - PALSfit3 label
     - PALSpal variable
     - Type / value
   * - **Output Options (block 1)**
     -
     -
   * - Echo input
     - ``echo``
     - ``0`` (off) or ``1`` (on)
   * - Iteration output
     - ``iteration``
     - ``0`` (off) or ``1`` (on)
   * - Residual plot
     - ``resid_plot``
     - ``0`` (off) or ``1`` (on)
   * - Correlation matrix
     - ``corr_matrix``
     - ``0`` (off) or ``1`` (on)
   * - Log-normal integration fineness
     - ``log_normal_fineness``
     - ``int``; ``None`` omits the value (PALSfit3 default: ``32``)
   * - **Spectrum**
     -
     -
   * - Spectrum file
     - ``spectrum_path``
     - ``str``
   * - Spectrum label
     - ``spectrum_label``
     - ``str``
   * - Spectrum stored in the input file
     - ``inspec``
     - ``0`` (external spectrum); ``1`` raises ``NotImplementedError``
   * - Data format
     - ``format``
     - ``str``
   * - Channels in spectrum
     - ``num_channels``
     - ``int``
   * - Area min/max ch.
     - ``area``
     - ``[area_min, area_max]``
   * - Fit min/max ch.
     - ``fit``
     - ``[fit_min, fit_max]``
   * - Time zero (channel)
     - ``timezero``
     - ``float``
   * - Time zero fixed or guessed
     - ``timezero_constraint``
     - ``"F"`` or ``"G"``
   * - Time scale (ns/ch.)
     - ``timescale``
     - ``float``
   * - **Resolution Function**
     -
     -
   * - Number of Gaussian components
     - ``res_components``
     - ``int``
   * - FWHM (ns)
     - ``res_fwhm``
     - ``[FWHM_1, FWHM_2, etc.]``
   * - Intensities (%)
     - ``res_intensity``
     - ``[int_1, int_2, etc.]``
   * - Shifts (ns)
     - ``res_shift``
     - ``[shift_1, shift_2, etc.]``
   * - **Background and Area**
     -
     -
   * - Free background
     - ``bg_constraint``
     - ``0``
   * - Background fixed to spectrum mean
     - ``bg_constraint``
     - ``1``
   * - Background fixed to input value
     - ``bg_constraint``
     - ``2``
   * - Between channel no. and channel no.
     - ``bg_channels``
     - ``[bg_min, bg_max]``
   * - Fixed background value
     - ``bg_fixed``
     - ``float``
   * - No area constraints
     - ``area_constraint``
     - ``0``
   * - Area including background fixed to measured spectrum area
     - ``area_constraint``
     - ``1``
   * - Area including background fixed to input value
     - ``area_constraint``
     - ``2``
   * - Between channel no. and channel no.
     - ``area_channels``
     - ``[area_min, area_max]``
   * - Fixed area value
     - ``area_fixed``
     - ``float``
   * - **Lifetimes and Corrections**
     -
     -
   * - Number of lifetime components
     - ``lt_components``
     - ``int``
   * - Lifetimes (ns)
     - ``lt``
     - ``[lt_1, lt_2, etc.]``
   * - Lifetimes guessed or fixed
     - ``lt_constraint``
     - ``"FGG"``, ``"GF"``, etc.
   * - Sigma (ns)
     - ``ln_broadening``
     - ``[sigma_1, sigma_2, etc.]``
   * - Sigma guessed or fixed
     - ``ln_constraint``
     - ``"FGG"``, ``"GF"``, etc.
   * - No intensity constraints
     - ``num_int_constraint``
     - ``0``
   * - Fixed intensities
     - ``num_int_constraint``
     - ``> 0``
   * - Linear combinations
     - ``num_int_constraint``
     - ``< 0``
   * - Linear combination values
     - ``int_constraint``
     - List of coefficient lists, one per linear constraint
   * - Fixed intensity indices and values (%)
     - ``int_constraint``
     - ``[[index_1, index_2, ...], [value_1, value_2, ...]]``
   * - **Additional Lifetime Input (block 5)**
     -
     -
   * - Additional number of lifetime components
     - ``lt_components_2``
     - ``int``; ``None`` omits the additional lifetime block
   * - Additional lifetimes (ns)
     - ``lt_2``
     - ``[lt_1, lt_2, ...]``
   * - Additional lifetimes guessed or fixed
     - ``lt_constraint_2``
     - ``"FGG"``, ``"GF"``, etc.
   * - Additional sigma (ns)
     - ``ln_broadening_2``
     - ``[sigma_1, sigma_2, ...]``
   * - Additional sigma guessed or fixed
     - ``ln_constraint_2``
     - ``"FGG"``, ``"GF"``, etc.
   * - Additional intensity constraint count/mode
     - ``int_constraint_2``
     - ``int``; ``None`` omits the constraint record
   * - Additional intensity constraint data
     - ``int_constraint_info_2``
     - Raw ``str`` or flat ``list`` / ``tuple`` of tokens
   * - **Source Correction (block 8)**
     -
     -
   * - Number of source corrections
     - ``source_components``
     - ``int``; ``0`` disables source correction
   * - Source correction lifetimes (ns)
     - ``source_lt``
     - ``[lt_1, lt_2, ...]``
   * - Source correction sigma (ns)
     - ``source_broadening``
     - ``[sigma_1, sigma_2, ...]``
   * - Source correction relative intensities (%)
     - ``source_int``
     - ``[int_1, int_2, ...]``
   * - Total source contribution (%)
     - ``source_total``
     - ``float``
   * - Source correction cycle input
     - ``new_cycle_input``
     - ``0`` (reuse fitted values), ``1`` (new input), or ``2`` (new input and time zero)
   * - Additional number of source corrections
     - ``source_components_2``
     - ``int``
   * - Additional source correction lifetimes (ns)
     - ``source_lt_2``
     - ``[lt_1, lt_2, ...]``
   * - Additional source correction sigma (ns)
     - ``source_broadening_2``
     - ``[sigma_1, sigma_2, ...]``
   * - Additional source correction relative intensities (%)
     - ``source_int_2``
     - ``[int_1, int_2, ...]``
   * - Additional total source contribution (%)
     - ``source_total_2``
     - ``float``
   * - Additional time zero guessed or fixed
     - ``timezero_constraint_2``
     - ``"F"`` or ``"G"``
   * - Additional time zero (channel)
     - ``timezero_2``
     - ``float``

Intensity constraints
~~~~~~~~~~~~~~~~~~~~~

When ``num_int_constraint > 0``, it is the number of fixed intensities.
``int_constraint`` contains their one-based component indices followed by
their values, for example ``[[1, 3], [20.0, 30.0]]`` for two fixed
intensities. When ``num_int_constraint < 0``, its absolute value is the number
of linear constraints, and each list in ``int_constraint`` supplies
``lt_components`` coefficients. When it is ``0``, no constraint data is
written.

Additional input
~~~~~~~~~~~~~~~~

Setting ``lt_components_2`` writes the additional lifetime input in block 5.
Its intensity fields use the raw count/data interface
``int_constraint_2`` / ``int_constraint_info_2``, rather than the nested
``int_constraint`` structure used for the first input. A raw string can include
newlines when the PALSfit3 records require them.

``PFCFile.read()`` loads the additional lifetime attributes when the records
are present. Additional intensity data is returned in
``int_constraint_info_2`` as a string with one line per record: indices and
values for fixed intensities, or one coefficient row per linear constraint.
Omitted additional settings remain ``None``.

Source correction values are written only when ``source_components > 0``.
The additional ``source_*_2`` values are written when ``new_cycle_input`` is
``1`` or ``2``; ``timezero_constraint_2`` and ``timezero_2`` are written only
when it is ``2``.

For constrained areas, ``PFCFile.read()`` loads ``area_channels`` as a pair of
integers when ``area_constraint = 1``, or ``area_fixed`` as a float when
``area_constraint = 2``.

RFC File
------------------

.. list-table::
   :header-rows: 1
   :widths: 45 35 35

   * - PALSfit3 label
     - PALSpal variable
     - Type / value
   * - **Output Options (block 1)**
     -
     -
   * - Echo input
     - ``echo``
     - ``0`` (off) or ``1`` (on)
   * - Iteration output
     - ``iteration``
     - ``0`` (off) or ``1`` (on)
   * - Residual plot
     - ``resid_plot``
     - ``0`` (off) or ``1`` (on)
   * - Correlation matrix
     - ``corr_matrix``
     - ``0`` (off) or ``1`` (on)
   * - Log-normal integration fineness
     - ``log_normal_fineness``
     - ``int``; ``None`` omits the value (PALSfit3 default: ``32``)
   * - **Spectrum**
     -
     -
   * - Spectrum file
     - ``spectrum_path``
     - ``str``
   * - Spectrum label
     - ``spectrum_label``
     - ``str``
   * - Spectrum stored in the input file
     - ``inspec``
     - ``0`` (external spectrum); ``1`` raises ``NotImplementedError``
   * - Data format
     - ``format``
     - ``str``
   * - Channels in spectrum
     - ``num_channels``
     - ``int``
   * - Area min/max ch.
     - ``area``
     - ``[area_min, area_max]``
   * - Fit min/max ch.
     - ``fit``
     - ``[fit_min, fit_max]``
   * - Time zero (channel)
     - ``timezero``
     - ``float``
   * - Time scale (ns/ch.)
     - ``timescale``
     - ``float``
   * - **Resolution Function**
     -
     -
   * - Number of Gaussian components
     - ``res_components``
     - ``int``
   * - FWHM (ns)
     - ``res_fwhm``
     - ``[FWHM_1, FWHM_2, etc.]``
   * - FWHM Guessed or Fixed
     - ``res_lt_constraint``
     - ``"FGG"``, ``"GF"``, etc.
   * - Intensities (%)
     - ``res_intensity``
     - ``[int_1, int_2, etc.]``
   * - Shifts (ns)
     - ``res_shift``
     - ``[shift_1, shift_2, etc.]``
   * - Shifts Guessed or Fixed
     - ``res_shift_constraint``
     - ``"FGG"``, ``"GF"``, etc.
   * - **Background and Area**
     -
     -
   * - Free background
     - ``bg_constraint``
     - ``0``
   * - Background fixed to spectrum mean
     - ``bg_constraint``
     - ``1``
   * - Background fixed to input value
     - ``bg_constraint``
     - ``2``
   * - Between channel no. and channel no.
     - ``bg_channels``
     - ``[bg_min, bg_max]``
   * - Fixed background value
     - ``bg_fixed``
     - ``float``
   * - **Lifetimes and Intensity Constraints**
     -
     -
   * - Number of lifetime components
     - ``lt_components``
     - ``int``
   * - Lifetimes (ns)
     - ``lt``
     - ``[lt_1, lt_2, etc.]``
   * - Lifetimes guessed or fixed
     - ``lt_constraint``
     - ``"FGG"``, ``"GF"``, etc.
   * - No intensity constraints
     - ``num_int_constraint``
     - ``0``
   * - Fixed intensities
     - ``num_int_constraint``
     - ``> 0``
   * - Linear combinations
     - ``num_int_constraint``
     - ``< 0``
   * - Fixed intensity indices and values (%)
     - ``int_constraint``
     - ``[[index_1, index_2, ...], [value_1, value_2, ...]]``
   * - Linear combination values
     - ``int_constraint``
     - List of coefficient lists, one per linear constraint

RFC and PFC intensity constraints use the same interface for both reading and
writing. ``num_int_constraint`` is the count/mode, and ``int_constraint``
holds nested lists. A positive count fixes the intensities at the specified
one-based component indices; a negative count writes that many linear
constraints, each with ``lt_components`` coefficients. A count of ``0``
leaves intensities free and writes no constraint data.

For example, fixing the first and third intensities to 20% and 30% uses the
same assignments for either file type:

.. code-block:: python

   rfc.num_int_constraint = 2
   rfc.int_constraint = [[1, 3], [20.0, 30.0]]

``RFCFile`` does not expose PFC source corrections, log-normal lifetime
broadening, area constraints, or a guessed/fixed time-zero flag.

Shared settings
---------------

Both readers and writers preserve ``log_normal_fineness``. It follows the
four output flags in block 1, for example ``1010 64``. Setting it to ``None``
omits the value and uses the PALSfit3 default of ``32``.

Only separate spectrum files are currently implemented. Use ``inspec = 0``
with ``spectrum_path`` pointing to the external spectrum file. Both
``read()`` and ``write()`` raise ``NotImplementedError`` for embedded spectra
(``inspec = 1``).
