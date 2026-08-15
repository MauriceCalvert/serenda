# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Formal-plan span specs: entries, episodes, gait, figuration."""

from dataclasses import dataclass
from fractions import Fraction
from common.constants import BASS_IDIOM_DEFAULT, FIGURATION_LEAD_ROLES, VALID_BASS_IDIOMS
from common.peer_grammar import PeerBarGrammar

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

@dataclass(frozen=True)
class FigurationSpec:
    """One figuration span of a prelude (composition_model: figuration).

    The non-imitative sibling of EpisodeSpec: it carries span
    *placement* only (start_bar, bars, the local key it sounds in, and
    the upper figuring voice), never a subject-derived skeleton. Its
    content is generated by figuration_renderer directly from the
    progression-driven harmonic grid (figure over bass), not by
    sequencing a PairedSkeleton. See docs/Tier3_Design/prelude_probe.md
    S4.3-4.5."""
    start_bar:    int                # 1-based
    bars:         int                # bars covered
    from_key:     str                # local key the span sounds in (constant across the span)
    lead_voice:   int                # the figuring (upper) voice; the other supports the bass
    progression:  tuple[int, ...]    # one root degree per bar (the model-supplied
                                     # through-composed harmony; len == bars)
    gait_variant: "GaitVariant | None" = None  # periodic model only: the per-piece
                                     # melodic variety draw (None for the prelude,
                                     # which renders a figure, not a gait)
    # `melody_develops` stood here: a DEVELOPMENT-span marker for the binary's second half,
    # read by the melody core that D3 deleted. It had no production writer or reader left --
    # only the test builder and `tests/periodic_fortspinnung_test.py`, which had not COLLECTED
    # since T1 took `_mark_development_span` out from under it. Deleted at P1a, whose
    # `relief_bars` takes its statement (this module is 8 over the M008 cap, so a field can only
    # be added against one that leaves).
    # Which REGISTER carries the running figure this span (finding #0072, the
    # BWV 856 trade). "soprano" (the default) runs the fast figure in the HIGH
    # register over a slow melodic walking line below; "bass" runs the figure
    # in the LOW register under a slow melodic line above. The figure voice is
    # always the louder-attacking line and the slow line its melodic complement;
    # which voice INDEX each maps to is owned by the renderer, which keeps voice
    # 0 above voice 1 (L004). Defaults to "soprano" so a non-trading prelude is
    # byte-identical. Validated against FIGURATION_LEAD_ROLES at construction.
    lead_role:    str = "soprano"
    # The per-SPAN figure family (genre_taxonomy.md Phase 4, the sectional Form):
    # each block of a sectional piece carries its OWN idiom, so the figure family
    # can vary span-to-span (arpeggio here, chordal there -- block contrast &
    # return). None (the default) means "use the brief's whole-piece figure_family"
    # -- byte-identical for every figuration/periodic/ground span, which never sets
    # it. Only the sectional model populates it.
    figure_family: "str | None" = None
    # Drone-bass idiom (periodic gait only, the Rameau musette): the fixed pedal
    # pitch (concert MIDI) the gait bass re-strikes on every strong beat, held
    # unchanged across the WHOLE span -- the home key's tonic, a bagpipe drone
    # under the moving harmony, NOT the per-bar chord root. One pitch then sounds
    # continuously for the whole span, so the checker's _is_pedal_at auto-exempts
    # the melody's dissonances over it (R015 as amended). Planner-computed once
    # from brief.home_key (A005). None (the default) means no drone -- the bass
    # picks a fresh chord tone per beat -- so every existing periodic/figuration
    # span is byte-identical.
    drone_pitch:  int | None = None
    # 846 held-inner-voice cell (arpeggio family, opt-in): sustain the figure's LOWEST
    # chord tone across the bar so it rings under the arpeggiated upper -- an implied
    # inner voice that MOVES bar to bar as the chord changes (the BWV 846 richness the
    # bare 3-tone arpeggio lacks). False (the default) leaves every span byte-identical;
    # only the wtc_arc prelude sets it.
    held_inner:   bool = False
    # The spun_dialogue peer's per-piece rhythm grammar (dialogue spans only): the drawn
    # peer:figure density and this metre's slot-weight profile, resolved in the planner
    # (peer_rhythm_source.stamp_peer_grammar) and read by realizer.spun_peer -- plain domain
    # data so the executor never imports the planner (A009). None (the default) leaves every
    # non-dialogue span byte-identical; only the moving peer reads it.
    peer_grammar: "PeerBarGrammar | None" = None
    # The pedal idiom's per-bar bass mode (pedal render only): the ABSOLUTE bars that
    # WALK (a voice-led walking bass) rather than DRONE (a held tonic pedal) -- the
    # seed-drawn drone/walk span layout. None (the default) means not a spanned
    # pedal piece; every other span leaves it None and is byte-identical.
    pedal_walk_bars: "frozenset[int] | None" = None
    # The pedal idiom's per-bar upper SURFACE (pedal render only, #0165): the ABSOLUTE DRONE
    # bars whose figure runs a stepwise cascade instead of the broken chord -- the mined
    # ~40% scale share of real pedal points, seed-drawn in the planner (A005,
    # composition_model.pedal_surface). Walk bars are never in it: a stepwise run over a
    # MOVING bass is the classic parallel generator, while over the oblique drone it cannot
    # form one. None/empty (the default) leaves every span all-arpeggio and byte-identical.
    pedal_scale_bars: "frozenset[int] | None" = None
    # The pedal idiom's drone scale DEGREE (pedal render only): 1 = the tonic drone (the
    # default, byte-identical for every existing pedal/gait span); 5 = the DOMINANT pedal,
    # the WTC prelude's GATHER phase (the bass gathers onto a held dominant as the tension
    # arrival before the tonic-pedal close, wtc_prelude_analysis form_dossier S3). Only the
    # prelude-arch model's gather span sets it to 5.
    pedal_degree: int = 1
    # THROUGH-COMPOSED (continuous) span (#0152): the span's harmony lives ENTIRELY
    # in the HarmonicGrid -- a modulating, off-bar (chord-grained) slot stream -- not
    # in a per-bar ``progression``, and it is rendered by the idiom's own continuous
    # generator (the fortspinnung tower) rather than the shared bar-tiled figure
    # engine. It is therefore a first-class span kind, NOT a bar-tiled
    # FigurationSpec with a placeholder degree list. The fortspinnung idiom sets it;
    # a continuous span carries an EMPTY progression (asserted below). Distinct from
    # the brief-level ``continuous_flow`` (keep only the final cadence): this marks
    # the SPAN's harmony source, that marks the piece's cadence policy. False (the
    # default) leaves every figure-engine span byte-identical.
    continuous:   bool = False
    # The prelude-arch's INVARIANT spun cell (spun_gesture family only): the mined
    # head gesture drawn per seed in the planner and spun -- shape AND coupled rhythm,
    # tiled -- through each of this span's chords (the HEAD states it, the two SPIN
    # spans sequence it through the descending fifths, carrier-swapped by lead_role).
    # None (the default) for every other family/genre, which never sets it -- so they
    # are byte-identical; the spun_gesture renderer asserts it is present (A005: the
    # planner must have drawn and carried the cell).
    spun_cell:    "GestureCell | None" = None
    # The derivation prelude's render-identity pin (prelude_derivation): compute the
    # bar-keyed figure decisions (the rotation-arch parity, the per-bar rhythm relief)
    # as if this bar were ``anchor_bar``, so an echo/sequence/recall renders its SOURCE
    # bar's sweep and the derivation relationship is AUDIBLE -- not scrambled by bar
    # parity (the "ledger says echo, music plays a transposition" defect, operator
    # 2026-07-21). None (the default) keys off the actual bar -- byte-identical.
    anchor_bar:   "int | None" = None
    # How a spun span DEVELOPS the cell (the grammar's travel/develop rework, 2026-07-13;
    # device-schedule VM, 2026-07-15). None (the default) = STATE the whole cell tiled (byte-
    # identical for spun_gesture and every non-develop span). "descend" = a rosalia: restate the
    # cell as a DESCENDING diatonic sequence (each statement a step below the last) so the
    # material TRAVELS instead of rotating in place. "ascend" = the MIRROR rosalia (each
    # statement a step ABOVE the last), so D.sequence.up genuinely rises rather than folding onto
    # D.sequence.down. The SPIN/SWAP/TRANSIT development devices set descend/ascend; the
    # STATE/RESTATE statement devices leave it None.
    spun_develop: "str | None" = None
    # The fortspinnung WHEEL's spin model (spun_thread family only, design 4.1): the
    # SUBJECT's fortspinnung zone as a variable-length GestureCell (the joining interval
    # out of the head plus the whole fort zone -- spin_model_from_subject_pair), drawn
    # per seed in the planner (A005). DISTINCT from spun_cell (the HEAD's statement cell):
    # the WHEEL spins the developmental fort zone, not the tiny head incipit. None (the
    # default) for every other family/genre; the spun_thread renderer asserts it present.
    spin_model:   "GestureCell | None" = None
    # The WHEEL's bass idiom (spun_thread family only, the Rameau pedal_leap port):
    # "pedal_leap" makes the LOW-register line alternate a SUSTAINED PEDAL (the
    # soprano-led span, its low walk held on the chord root per bar) with a WIDE-LEAP
    # ARPEGGIO (the bass-led span, its low figure riding a leap-arch contour) -- the
    # carrier-swap-tied pedal+leap bass. The fortspinnung model sets it on the two
    # wheel spans from brief.bass_idiom. "none" (the default) leaves every span
    # byte-identical (the active descending-fifths bass under the drawn contour);
    # validated against VALID_BASS_IDIOMS at construction.
    bass_idiom:   str = BASS_IDIOM_DEFAULT
    # The cantabile-arioso surface schedule (idiom: arioso, arioso_prelude.md): the
    # planner-drawn per-bar rhythm classes + accompaniment voicing the arioso renderer
    # reads. None (the default) for every other genre/idiom, which never sets it -- so
    # they are byte-identical; render_arioso asserts it is present (A005: the planner
    # must have drawn and carried it).
    arioso_plan:  "AriosoPlan | None" = None
    # Developing-variation ON for this spun span (elaboration_rhetoric.md #1/#4): the figure
    # BREATHES -- augmented relief bars break the uniform running-note ribbon so the surface
    # develops instead of tiling one rhythm. False (the default) for every genre that has not
    # opted in, so they are byte-identical; the device_schedule Form sets it True.
    elaborate:    bool = False
    # WHICH bars breathe (elaborate spans only, P1a): the ABSOLUTE bars whose figure states an
    # AUGMENTED cell instead of the running one, drawn per piece in the planner
    # (`planner.relief_schedule`) off the measured slice population -- pooled 5.14%, median
    # 2.4%, 26 of 78 movements never (planner_authority_measurements.md S10). It replaced an
    # authored `bar % 3`, which was L028 family 2, ran six and a half times the corpus rate,
    # and sat in exact phase with the carrier swap's role period so the bass never received
    # the running figure. None (the default) means no schedule was drawn; an `elaborate` span
    # must carry one and `spun_elaboration` refuses without it, because an absent draw is a
    # planner fault and must never read as "no relief" (A005).
    relief_bars:  "frozenset[int] | None" = None

    def __post_init__(self) -> None:
        assert self.spun_develop in (None, "descend", "ascend"), (
            f"FigurationSpec.spun_develop must be None, 'descend' or 'ascend', got "
            f"{self.spun_develop!r} -- extend the develop modes in the renderer first")
        assert self.lead_role in FIGURATION_LEAD_ROLES, (
            f"FigurationSpec.lead_role must be one of "
            f"{sorted(FIGURATION_LEAD_ROLES)}, got {self.lead_role!r}; fix the "
            f"figuration model's span builder, not the spec"
        )
        assert self.bass_idiom in VALID_BASS_IDIOMS, (
            f"FigurationSpec.bass_idiom must be one of {sorted(VALID_BASS_IDIOMS)}, "
            f"got {self.bass_idiom!r}; fix the figuration model's span builder, not "
            f"the spec"
        )
        # A continuous (through-composed) span carries no per-bar progression: its
        # harmony is the HarmonicGrid's modulating slots, read at render time by the
        # idiom's own generator. A non-empty progression here would be a placeholder
        # lie (the pre-#0152 fortspinnung span) -- reject it at construction so the
        # span vocabulary stays honest.
        assert not (self.continuous and self.progression), (
            f"a continuous FigurationSpec carries an EMPTY progression -- its harmony "
            f"lives in the HarmonicGrid, not a per-bar degree list; got "
            f"progression={self.progression!r}. Build the modulating grid (the tower's "
            f"slots), do not fabricate a bar-tiled progression."
        )
