"""The per-piece feature record (analysis_harness.md move B). Kept in its own module
so features.py stays within the M008 cap. Built once and emitted as JSON, never
mutated -- frozen (L022)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Feat:
    num: int
    piece_id: int
    key: str
    mode: str
    # WHO states the key (#0255): 'catalogue' (Tier 1, an external fact), 'tier2-keyarea'
    # (this corpus's own reading) or '' where the corpus states none and `key`/`mode` are
    # the withheld '?'. It is not a nicety -- `form.js`'s anchor speaks only when it is
    # set, and printing a Tier-2 judgement without saying so is what #0257 is one layer up.
    key_auth: str
    metre: str
    tempo: int
    polyphony: int
    tracks: int
    total_notes: int
    bars_covered: int
    voices: int
    # TREBLE and BASS, not RH and LH (#0256). The corpus gives ACTUATORS, not hands: on a
    # three-actuator prelude the streams are soprano/alto/bass and the left hand plays
    # alto+bass, so no pair of given streams is a hand. These name the highest-mean and
    # lowest-mean stream of the window, which is what is actually measured.
    treble_onsets: int
    bass_onsets: int
    # The onsets in NEITHER, so a reader can see the shortfall without subtracting. The old
    # row carried `total_notes` and the two counts and left 21 missing notes of a BWV 881
    # window to be noticed; 21 is equally consistent with a legitimately ignored ornament
    # stream, and `args.json` did not carry the operands at all (D003).
    unnamed_onsets: int
    dur_profile: dict[str, float] = field(default_factory=dict)
    fastest_currency: str = ""
    running_share: float = 0.0
    homorhythm: float = 0.0
    imitation_lag: float | None = None
    treble_axis_pitch: str = ""
    treble_axis_share: float = 0.0
    treble_max_pedal_run: int = 0
    bass_max_pedal_run: int = 0
    bass_step: float = 0.0
    bass_leap: float = 0.0
    bass_static: float = 0.0
    treble_range: int = 0
    bass_range: int = 0
    head_pitches: str = ""
    head_intervals: str = ""
