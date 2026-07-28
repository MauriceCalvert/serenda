"""Constants shared across canonical-corpus phases (L002: minimal scope by reach).

Only values used by TWO OR MORE phase modules live here; a single-module constant is
module-private in its module. Loader-only judgement constants (percussion channel,
the absurdity pitch window) live in midi_load/note_pairing.py.
"""
from __future__ import annotations

# Junk budget (spec S5): an encoding is junk when junk_notes / notes exceeds this.
# NOT the duration-doubt budget, which is also 2% -- a doubtful duration is a real
# note read imperfectly; junk is a note that should not exist (S5). Shared by
# encoding_quality (writes is_junk) and canonical_certify (gates it, S10.9).
JUNK_MAX = 0.02

# The duration-doubt budget (operator ruling D10, 2026-07-28). This corpus WRITES its
# IOI durations above the budget and flags them `durationDoubt = 1` rather than
# withholding them: refusal would delete the measurement, and spec S1.1 -- "clean is a
# named selection, not a smaller copy" -- makes the strict reading a query
# (vNoteStrict), not the only thing on disk. The budget therefore governs visibility:
# certify names every encoding above it and the strict views withhold exactly those
# durations. Shared by canonical_certify and canonical_views.
DURATION_DOUBT_MAX = 0.02

# The two recognition grids per whole note (recovered requantisation method,
# population design S4a): coarse = 2^8*3*5 (binary to 1/256 + triplets +
# quintuplets), fine adds one factor of 2 and of 3 (nested triplets). Onset tick
# fits grid G iff onset_tick * (G/4) % ppq == 0. Shared by canonical_quantise
# (grid_class) and encoding_quality (onset_dispersion vs the fine grid).
GRID_COARSE = 3840
GRID_FINE = 23040
