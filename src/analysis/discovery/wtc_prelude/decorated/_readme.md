# analysis / discovery / wtc_prelude / decorated

The **decorated text of every Well-Tempered Clavier prelude** in the work-set, one file per
BWV number (`846.txt` … `893.txt`). Each is the output of the DECORATE pass over that piece:
the pristine notes plus their per-note melodic, metric and degree labels, verticals, motion
and figure-shape claims, in the plain-text form the DETECT pass reads.

Committed so the detection and mining moves are reproducible without re-reading the corpus DB.

## Outputs

None — data only. Consumed by `analysis/device/decorated_read.py` and everything downstream
of DETECT.
