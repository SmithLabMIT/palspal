Systematic Analysis
===================

Given that slight changes in input parameters can lead to large changes in output, we provide a module to insure that input .rfc and .pfc files are designed such that their input parameters remain similar.

By default this is:
Fit min at the channel corresponding to 95% of the peak maximum but not more than 99% of the peak maximum
Area min at 50 channels before the fit min channel
Fit max and area max at the channel corresponding to 95% of the data
Time zero at the channel corresponding to the peak maximum and for a .pfc, guessed