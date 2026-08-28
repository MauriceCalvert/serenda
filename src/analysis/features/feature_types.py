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
    # INNER-VOICE characterisation (R3.1, feature_calc_inner.py) -- the streams BETWEEN the
    # treble and bass, which `unnamed_onsets` only counts. Mapped to the perceptual target
    # (nvoice_perceptual_target.md sec 1/sec 2): register separation (sec 1.1), recessive prominence
    # (sec 1.3), presence/tacet (sec 1.2/sec 4.3). All defaulted, so a two-stream (outer-pair-only)
    # movement reports `inner_streams = 0` and zero/withheld fields -- the flag says "no
    # inner voice; ignore these", never a fabricated measurement.
    inner_streams: int = 0            # count of streams between the outer pair (0/1/2 for 2/3/4 actuators)
    inner_mean: float = 0.0           # sec 1.1 mean MIDI of the inner band
    inner_range: int = 0              # sec 1.1 inner ambitus (semitones)
    inner_treble_overlap: int = 0     # sec 1.1 semitones the inner range reaches above the treble's floor (0 = clean)
    inner_bass_overlap: int = 0       # sec 1.1 semitones the inner range reaches below the bass's ceiling (0 = clean)
    inner_running_share: float = 0.0  # sec 1.3 share of inner onsets at the piece's fastest currency
    inner_fastest_currency: str = ""  # sec 1.3 the inner's OWN finest note value ('' where there is no inner voice)
    inner_entry_bar: int = 0          # sec 1.2 first bar the inner sounds
    inner_exit_bar: int = 0           # sec 1.2 last bar the inner sounds
    inner_tacet_bars: int = 0         # sec 4.3 interior bars (within entry..exit) with no inner onset
