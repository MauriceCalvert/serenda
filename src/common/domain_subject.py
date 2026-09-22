# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Subject-material dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

from common.constants_form import ANSWER_TYPES

@dataclass(frozen=True)
class GestureCell:
    """The prelude-arch's INVARIANT spun cell: one mined head gesture as a signed diatonic
    interval SHAPE plus its coupled RHYTHM, drawn once per piece in the planner (A005) and
    spun -- shape AND rhythm, tiled -- through every HEAD/SPIN chord of the phase-bank arch
    (composition_model.prelude_arch, the spun_gesture family). One cell per piece: a prelude
    states one figure, so the choice is shared across the phases and transposed to each
    successive harmony -- the invariant cell over travelling harmony (form_dossier S3).

    Carried as primitive tuples (NOT a theory.gestures.GestureSeed) because common.domain
    cannot import the subject generator (which imports domain -- a cycle), exactly as
    GaitVariant carries its head_intervals/head_durations."""
    intervals: tuple[int, ...]        # the cell's signed diatonic intervals
    durations: tuple[Fraction, ...]   # the cell's coupled rhythm (len == len(intervals) + 1)


@dataclass(frozen=True)
class SubjectZones:
    kopfmotiv_end:    int        # exclusive: degrees[0:kopfmotiv_end] is the Kopfmotiv
    fortspinnung_end: int        # exclusive: degrees[kopfmotiv_end:fortspinnung_end] is Fortspinnung
    kadenz_end:       int        # exclusive: degrees[fortspinnung_end:kadenz_end] is Kadenz
    codetta_end:      int | None # exclusive: degrees[kadenz_end:codetta_end] is Codetta; None if absent

@dataclass(frozen=True)
class ContinuationCandidate:
    """A fully assembled subject candidate (km + fort + kad) flowing through Phase 3."""
    km_degrees: tuple[int, ...]
    km_durations: tuple[Fraction, ...]
    km_stretto_offset: Fraction
    fort_degrees: list[int]
    kad_degrees: list[int]
    fort_rhythm: list[Fraction]
    kad_rhythm: list[Fraction]
    km_score: float
    pitch_levels: list[int]       # concatenated km + fort + kad pitch levels
    gesture: str | None = None    # Phase S S1: source head gesture, if any

@dataclass(frozen=True)
class GeneratedSubjectPair:
    subject_degrees:   list[int]              # 1-based diatonic degrees
    subject_durations: list[Fraction]         # one per note, whole-note units
    answer_degrees:    list[int]              # 1-based; tonal or real
    answer_durations:  list[Fraction]         # same rhythm as subject (tonal) or modified (real)
    answer_type:       str                    # one of ANSWER_TYPES; see __post_init__
    cs1_degrees:       list[int]              # 1-based; generated against subject by generate_cs1
    cs1_durations:     list[Fraction]         # interlocks with subject rhythm; same total duration
    cs2_degrees:       list[int] | None       # 1-based; None for 2-voice
    cs2_durations:     list[Fraction] | None  # same total duration as subject; None for 2-voice
    subject_pitch_levels: list[int]           # cumulative diatonic offsets; pl[0] = 0
    cs1_pitch_levels:  list[int]              # cumulative diatonic offsets; pl[0] = 0
    cs2_pitch_levels:  list[int] | None       # None for 2-voice
    zones:             SubjectZones
    home_key:          str                    # key string, e.g. "C", "Am"
    metre:             tuple[int, int]        # (numerator, denominator)
    cs1_transform:     str = ""               # name of transformation used for CS1
    stretto_offset:    Fraction | None = None  # kopfmotiv stretto offset; None if no stretto
    cs2_transform:     str | None = None      # name of transformation used for CS2; None if absent
    cell_catalogue:    object | None = None   # CellCatalogue; None only during construction
    cell_tables: object | None = None           # CellTables
    gesture: str | None = None  # the gesture the subject was built from (gesture_compose / its library row); None = none recorded
    # Per-note chromatic alteration in semitones (mined real subjects carry
    # notes outside the diatonic scale). Parallel to the degree list; None means
    # the line is wholly diatonic (the CP-SAT path never alters). Applied to the
    # realised MIDI after degrees_to_midi_with_octave, so a degree still names
    # the diatonic scale step and the alteration colours it (+1 = a sharp).
    subject_alteration: list[int] | None = None
    # The subject line's per-note SOUNDING lengths (canon_breathing_solution.md Stage A2), parallel
    # to `subject_durations`; None means legato, which is what every pair before this field meant.
    # Only the SUBJECT carries it: the canon family is the one consumer, and it reads only the
    # subject line (sg_engaging_subjects_solution.md 4.5).
    subject_sounding:   list[Fraction] | None = None

    def __post_init__(self) -> None:
        # The legal set used to live only in a trailing comment, so every construction site was
        # free to write anything and only `generate_answer` / `answer_steps` ever checked -- and
        # only when called. A pair built with a typo, or with a kind this project does not have,
        # travelled as far as the first function that happened to look.
        assert self.answer_type in ANSWER_TYPES, (
            f"answer_type {self.answer_type!r} is not one of {sorted(ANSWER_TYPES)}. The real/tonal "
            f"kind is DERIVED from the subject's notes by counterpoint.answer.derive_answer_type "
            f"and is never a caller's choice; 'octave' is set by construction only where the answer "
            f"line IS the subject's own line")
    answer_alteration:  list[int] | None = None
    cs1_alteration:     list[int] | None = None
    cs2_alteration:     list[int] | None = None
    # Whether the SECOND entry is clean: the transported CS1 (shifted to sound against the
    # ANSWER, counterpoint.answer.transport_line) carries no hard fault against the answer
    # (counterpoint.certify.answer_profile, stamped by pair_export). The DCP sweep refuses a
    # pair that is not answer_clean -- the exposition is the one place every subject sounds
    # (stage D). Defaults True so a non-DCP pair, or one built before this field, is unaffected.
    answer_clean: bool = True
    # DCP counterpoint certifications, carried from the committed subject library; empty for
    # any non-DCP pair. `invertible_at` names the certified double-counterpoint interval
    # numbers (8 = octave, 10 = tenth, 12 = twelfth). `inversion_shifts` gives, per certified
    # interval, the diatonic exchange shift that seats the countersubject above the subject to
    # realise the voice exchange at that distance (its distances == invertible_at).
    # `stretto_offsets` are the certified viable stretto entry delays as (offset, overlap,
    # quality), ranked source-side by the DCP sweep. Carried here so the composer can DEPLOY
    # them (voice exchange, certified stretto); a scalar stretto_offset above is the legacy
    # single-offset gate the entry planner still reads.
    invertible_at:    tuple[int, ...] = ()
    inversion_shifts: tuple[tuple[int, int], ...] = ()
    stretto_offsets:  tuple[tuple[Fraction, float, float], ...] = ()
    # The MIRROR stretto: the certified viable delays at which the subject strettos against its
    # own melodic INVERSION, same (offset, overlap, quality) triple as stretto_offsets. Carried so
    # the composer can DEPLOY the mirror-stretto entry treatment -- the fourth grail capability and
    # the duetto's dramatic apex (bicinium_genre.md Device A/C). Empty for every non-grail pair, so
    # a pair that certifies no mirror stretto is byte-identical to before this field existed.
    inversion_stretto_offsets: tuple[tuple[Fraction, float, float], ...] = ()
    # The triple's two CS2-pair invertibility profiles (design S8, nvoice_cs2_source.md sec 4.3)
    # are NOT stamped here: they are RECOMPUTED from the concrete pitches by
    # counterpoint.certify.triple_profiles at the manifest emit / demo output (as triple_demo
    # already does), so a 3-voice pair adds no field and a 2-voice pair is byte-identical.
    # PROVENANCE: the committed library row this pair was drawn from -- the row's manifest `stem`
    # (e.g. "prize_C_1022_24"), stamped by DcpSubjectSource on every library draw, seeded or
    # pinned. None for a pair no library row produced (a product-A subject composed on demand,
    # a sweep-built pair). Carried so the .trace and the .brief can NAME the subject a piece
    # played; no realiser reads it, so the notes are untouched.
    source_stem:      str | None = None

@dataclass(frozen=True)
class Subject:
    """Product A (subject_gesture_first.md / sg_engaging_subjects_solution.md sec 4.1): a SOLO
    subject COMPOSED gesture-first (a head developed by spin operators into a close) and CHECKED
    legal on the realised line -- never solved. It carries no countersubject, answer or
    invertibility: those are the `complex` product (GeneratedSubjectPair), built on top of a
    frozen Subject in a later session. Conventions match the pair: `degrees` 1-based, `pitch_levels`
    the cumulative signed diatonic contour (pl[0]==0), `durations` whole-note Fractions summing to
    the frame span, `alteration` per-note semitones or None (diatonic). `zones` is the TRUTHFUL
    Kopf/Fortspinnung/Kadenz split (no codetta), `gesture` the construction provenance string
    (e.g. 'arpeggio(0,2,4)+seq(-1,x2)+neighbour+close'), `home_key` the realisation key."""
    degrees:      tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations:    tuple[Fraction, ...]
    alteration:   tuple[int, ...] | None
    zones:        SubjectZones
    gesture:      str
    home_key:     str
    metre:        tuple[int, int]
    # Per-note SOUNDING length, parallel to `durations` (canon_breathing_solution.md Stage A2).
    # `durations` is the inter-onset interval -- what the next note waits for -- so a line that
    # only carries it can never rest. `sounding[i] <= durations[i]` is how long note i is HELD;
    # the difference is silence. None (the default) means legato, every note sounding its whole
    # interval, which is what every subject built before this field meant and still means.
    sounding:     tuple[Fraction, ...] | None = None

    def __post_init__(self) -> None:
        assert self.sounding is None or (
            len(self.sounding) == len(self.durations)
            and all(0 < s <= d for s, d in zip(self.sounding, self.durations))), (
            f"subject sounding lengths {self.sounding} must be one per note and each within "
            f"(0, its duration] of {self.durations}; a note cannot sound longer than the "
            f"interval before the next attack, nor for no time at all")


@dataclass(frozen=True)
class SubjectScore:
    inversion_consonance:       float  # [0, 1]; fraction of strong beats consonant at all distances
    tonal_answer_compat:        float  # [0, 1]; 1 = stretto also passes against tonal answer
    cell_independence:          float  # [0, 1]; 0 = cells identical, 1 = fully independent
    melodic_quality:            float  # [0, 1]; heuristic: no augmented leaps, step recovery etc.
    cell_sequenceability:       float  # [0, 1]; nothing weights it -- the affect's
    #                                  sequenceability_weight was retired (#0440)
    overall:                    float  # weighted sum using per-genre priority table
    genre_type:                 str    # "fugue" | "invention"
    cs_rhythmic_complementarity: float = 0.0  # fraction of CS onsets between subject onsets
    cs_melodic_quality:          float = 0.0  # solo melodic quality of CS voice
    pair_sequenceability:        float = 0.0  # clean transposition levels for full pair
    fragment_yield:              float = 0.0  # validated two-voice fragment count
    cs_stretto_compatibility:    float = 0.0  # CS vs incoming subject at stretto offsets
