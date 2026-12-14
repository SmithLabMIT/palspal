Systematic Analysis
===================

Systematic input-file preparation is not implemented yet.
``palspal.systematic`` currently exposes no public functions or classes.
For now, configure settings through ``PFCFile`` or ``RFCFile`` as described
in :ref:`manipulating-input-files`.

The planned behavior is to keep input parameters consistent between files,
using the following defaults:
Fit min at the channel corresponding to 95% of the peak maximum but not more than 99% of the peak maximum
Area min at 50 channels before the fit min channel
Fit max and area max at the channel corresponding to 95% of the data
Time zero at the channel corresponding to the peak maximum and for a .pfc, guessed
