# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Formal-plan span specs: entries, episodes, gait, figuration."""

from dataclasses import dataclass
from fractions import Fraction
# FigurationSpec lives in its own module now (M008 / finding #0250); re-exported here
# so importers are unchanged.
from common.domain_plan_figuration import FigurationSpec as FigurationSpec

TREATMENT_VOCABULARY: frozenset[str] = frozenset({
    "statement",
    "imitation",
    "stretto",
    "inversion",
    "augmentation",
    "diminution",
    "fragmentation",
    "dialogue_invert",
})

@dataclass(frozen=True)
class EntrySpec:
    bar:        int                          # 1-based
    local_key:  str                          # key string, e.g. "C", "Am"
    lead_voice: int                          # 0-based voice index carrying the subject
    treatment:  str                          # see TREATMENT_VOCABULARY
    register:   dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    delay:      Fraction | None              # stretto/imitation offset in beats; None for all other treatments
    entry_bars: int                          # bars occupied: ceil(sum(pair.subject_durations) / pair.bar_length)
    octaves:    dict[int, list[int]]         # voice_index -> [octave per note in that voice's rendered sequence]

@dataclass(frozen=True)
class LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4,
    voice_instrument_model.md S2): which voice is melodically primary at
    each *rotating* entry (the development/peroration entries -- the
    exposition states each voice once in `entry_voice_order` and is not
    rotated). `order` is the cycle of lead voices; `lead_for` indexes it by
    the rotating-entry index (D009: phrase_index-driven). Drawn once in the
    planner from the seed (A005) and replayed in the executor, so the
    schedule is deterministic per piece.

    The entry-grid lead view: the executor reads the lead here, and the
    render-mix lead timeline projects it onto the phrase grid (the performance
    render foregrounds whoever last took the subject)."""
    strategy: str
    order:    tuple[int, ...]   # the lead-voice cycle; never empty

    def __post_init__(self) -> None:
        assert self.order, "LeadSchedule.order must be non-empty"

    def lead_for(self, index: int) -> int:
        """The lead voice for the index-th rotating entry."""
        return self.order[index % len(self.order)]

@dataclass(frozen=True)
class PairedSkeleton:
    """Two-voice structural skeleton for episode sequencing."""
    upper_degrees:       tuple[int, ...]
    upper_durations:     tuple[Fraction, ...]
    upper_pitch_levels:  tuple[int, ...]
    lower_degrees:       tuple[int, ...]
    lower_durations:     tuple[Fraction, ...]
    lower_pitch_levels:  tuple[int, ...]
    total_duration:      Fraction               # time span of one full statement
    source:              str                    # "kopfmotiv" | "kadenz" | "fortspinnung" | "inverted_kopfmotiv"
    lower_onset_offset:  Fraction               # temporal displacement of lower voice from upper;

@dataclass(frozen=True)
class EpisodeSpec:
    start_bar:              int
    bars:                   int
    from_key:               str
    to_key:                 str
    lead_voice:             int
    skeleton:               PairedSkeleton
    transposition_interval: int                          # signed diatonic steps per repetition
    repetition_count:       int
    fragmentation_schedule: tuple[int, ...]              # per repetition: skeleton notes to use
    transform_schedule:     tuple[str, ...]              # per repetition: leader transform name
    follower_transform_schedule: tuple[str, ...]         # per repetition: follower transform name
    register:               dict[int, tuple[int, int]]   # voice_index -> (min_midi, max_midi)
    opening_octave:         dict[int, int]               # voice_index -> opening octave (planner decides)
    pl_offset:              int = 0                       # diatonic shift applied to all PLs (register drift)
    exchange_at:            int | None = None             # rep index where voices swap material; None = no exchange
    target_pitch_level:     tuple[int, int] | None = None  # (upper_pl, lower_pl) endpoint for free passage
    # The moving-bass HARMONY under the episode: one root DEGREE (in from_key) per HALF-bar,
    # so `len == 2 * bars`. A grammar walk (planner.progression_planner.plan_episode_progression)
    # gives the span a real descending sequence instead of one held transposition-root triad, so the
    # tiling chord-tone figure sees fresh chord tones every half-bar and stops re-stating one chord
    # across the bar (operator ruling 2026-08-21: episodes need real harmonic motion). Populated by
    # the imitative model AFTER plan_episodes (it lives above both the planner and episode layers, so
    # it can call the grammar walker the episode layer must not import). Empty only on a bare test DTO;
    # the grid builder ASSERTS it present -- there is no held-chord fallback (L021).
    harmonic_progression:   tuple[int, ...] = ()

@dataclass(frozen=True)
class GaitVariant:
    """The per-piece melodic-surface choices for the periodic gait (the
    minuet's tune), drawn in the planner (A005: RNG in the planner) so a
    piece's tune varies by seed yet renders deterministically. The renderer
    maps each choice onto whatever legal candidates the metre/key admit
    (the ranks index modulo the candidate count), so EVERY variant yields a
    valid tune by construction -- there is no illegal draw. One variant per
    piece: a minuet has a single recurring motif, so the choice is shared
    across the body's spans, not redrawn per span."""
    motif_rank:      int       # rank into the ranked statement-motif candidates (primary cell)
    secondary_rank:  int       # rank of the contrasting secondary statement cell
    rhythm_plan_rank: int      # which per-phrase arrangement of primary/secondary
    cadence_rank:    int       # rank into the ranked cadence-cell candidates
    peak_fraction:   Fraction  # where the phrase arch peaks (fraction of the phrase)
    peak_steps:      int       # diatonic steps the arch climbs to its peak
    # A chosen opening head gesture, drawn in the planner and carried to the
    # renderer so the executor stays RNG-free (A005). Carried as primitive fields,
    # NOT a GestureSeed, because common.domain cannot import
    # subject_generator.gestures (which imports domain -- a cycle). The melody core
    # that drew these was deleted under vm_implementation.md D3; `surface/` is the
    # remaining reader, and every dance genre leaves them empty.
    head_name:       str = ""                       # "" = no head chosen
    head_intervals:  tuple[int, ...] = ()           # the head's signed diatonic intervals
    head_durations:  tuple[Fraction, ...] = ()      # the head's coupled rhythm
    # The piece's seed-drawn melodic-CONTOUR shape (melody core): "arch" (the
    # legacy rise-fall), "rising", "falling", "valley". Architecture-level variety
    # so two seeds trace different overall shapes, not all the same arch -- the
    # contour must depend on the RNG (operator 2026-06-29).
    contour:         str = "arch"
    # The piece's seed-drawn register placement (semitones), shifting the global
    # contour trajectory within the band. 0 = centred.
    register_offset: int = 0
    # The PLANNER's per-bar register targets (concert MIDI), one per bar of the
    # WHOLE piece, tracing the global contour -- set up front so each bar's
    # register base follows the piece's overall shape rather than being re-pinned
    # to a fixed centre every bar (the return-to-norm fix). Empty = legacy gait.
    register_targets: tuple[int, ...] = ()   # melody voice
    bass_targets:     tuple[int, ...] = ()   # bass voice (same contour, its band)
    # The piece's seed-drawn rhythmic DENSITY (target notes per bar): the melody
    # core selects statement cells of this note count, so two seeds differ sparse-
    # vs-busy. 0 = legacy (no density bias, the gait's variety-ranked pick).
    density:          int = 0

