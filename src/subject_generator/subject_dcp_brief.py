"""Genre-free frame for the DCP subject sweep (tools/dcp_subject_search.py).

The DCP search is a MECHANICAL search for subjects in invertible double
counterpoint: it drives the tonal subject generator (subject_dcp_search) and
certifies each subject/countersubject pair for invertibility at the octave,
tenth or twelfth. Invertibility is a transposition-invariant interval property,
so the search needs no genre, no affect and no key -- only a FRAME (how long a
subject, on what metre, at what harmonic rhythm, in which mode). The genre
preset the tool used before (`fugue`) was merely the carrier for those defaults;
it was culled from the roster (M010), so this module owns the frame directly.

Every field that is NOT the frame is set to one of two things:

  * its WIDEST LEGAL value, so the search space is gated by invertibility alone
    and not by a style -- these are search-DOMAIN bounds, not a mined grammar;
    widening one only enlarges the space the certifier filters.
    (rhythmic_archetype, stretto, and the complex product's head-class quota key
    `archetype`.)
  * an inert PLACEHOLDER, for fields no code on the subject+countersubject pair
    path reads -- only fugal-exposition assembly or output-metadata code, which
    this sweep never drives. (genre, affect, scope, exordium,
    sequenceability_weight; verified against the pair-path field audit.)
    `contour`, `notes_per_bar` and `interval_vocabulary` belong HERE, not in the
    first group: re-verified 2026-09-21 (#0440), NO generator reads any of them
    off a brief, so they bound no search domain and widening them enlarges
    nothing. The values below are kept at their widest anyway, so that whichever
    way #0440 is ruled -- retire the four, or wire one to a live generator --
    this frame stays style-free by construction rather than by accident.

Key is fixed for OUTPUT SPELLING only: a pair clean at the twelfth in one key is
clean at the twelfth in any key, so the key costs nothing. A subject is a MODE, not a
key, so it is spelled in the ACCIDENTAL-FREE canonical key of its mode -- C major for a
major sweep, A MINOR for a minor sweep ("Am", uppercase root + "m" per
theory.harmony_scale.parse_key), the same no-signature keys the demo renders in
(midi.subject_demo_seat.canonical_key). C minor (three flats) was the old spelling.
"""
from common.constants import HEAD_RHYTHM_CORPUS, HEAD_RHYTHM_DISTINCTIVE
from common.domain import ResolvedBrief
from common.domain_instrument import IntervalVocabulary

# --- Fixed by the nature of an invertible-DCP subject search -----------------
# "Double" counterpoint is two lines: the subject and its countersubject.
_VOICE_COUNT: int = 2
# Generation runs at the pipeline's octave discipline; invertibility at the
# tenth and twelfth is certified POST-HOC on the realised pair
# (subject_dcp_certify), never pushed into the brief -- inversion at a distance
# is a PAIR property, not a per-voice generation constraint.
_INVERSION_DISTANCES: tuple[int, ...] = (7,)
_MAJOR_KEY: str = "C"
_MINOR_KEY: str = "Am"
# The opening degree is a SWEPT dimension: the sweep runs both the tonic (1) and the
# dominant (5) opening (subject_dcp_run._OPENING_DEGREES). This default is only for a
# caller that does not sweep it (the render/compose path passes the drawn subject's own
# first degree). A composed subject opens on exactly this degree (counterpoint.gesture_compose).
_DEFAULT_OPENING_DEGREE: int = 1
_VALID_OPENING_DEGREES: tuple[int, ...] = (1, 5)
_OPENING_OCTAVE: int = 4
_ANSWER_INTERVAL: int = 8         # inert: no answer/exposition is assembled here
# No stretto CONSTRAINT on generation: countersubject.py pins the CS to a stretto
# offset whenever stretto != "none", which narrows the CS space. Stretto
# capability is instead measured post-hoc by the brief-free viable_stretto_offsets,
# so "none" keeps the pair space widest while still labelling every survivor.
_STRETTO: str = "none"
_SUBJECT_MODULATES: bool = False  # a single-key subject -> answer_key_path None

# --- Permissive shape: the widest LEGAL settings (search domain, not a style) --
_CONTOUR: str = "mixed"                   # no forced melodic direction
# The product-A head-class quota key (counterpoint.gesture_class): the COMPLEX sweep composes its
# subjects over this schedule. `mixed` applies no archetype bias -- the unscaled Bach class shares,
# the widest genre-free class mix. It stood among the inert placeholders as `scalar`, which the complex
# path does read: that doubled the scale heads and raised the neighbour heads by half.
_ARCHETYPE: str = "mixed"
_RHYTHMIC_ARCHETYPE: str = "mixed"        # widest kopfmotiv rhythm enumeration
_NOTES_PER_BAR: tuple[int, int] = (2, 8)  # sparse crotchet .. running semiquaver
_STEP_BIAS: float = 0.5                   # neutral: favours neither steps nor leaps
_MAX_LEAP_SEMITONES: int = 12             # up to an octave in the continuation/CS
_ASCENDING_BIAS: float = 0.5              # neutral: no up/down preference
# Diatonic subjects: the harmonic skeleton is diatonic Roman numerals, and
# chromatic invertible counterpoint is a separate axis, not the default search.
_CHROMATICISM: str = "none"
# The permissive floor for "the head carries a leap": a minor third is the
# smallest interval that is a leap at all (a whole step is still stepwise), so
# this admits the widest kopfmotiv pool that still has a characteristic leap.
_MIN_CHARACTERISTIC_LEAP_SEMITONES: int = 3

# --- Inert placeholders (no reader on the pair path) -------------------------
# genre != "invention" keeps the invention-only generation gates off (the widest
# space) and is emitted only as YAML metadata; the others are read solely by
# exposition/header/render code this sweep never reaches.
_GENRE: str = "dcp_search"
_AFFECT: str = "none"
_SCOPE: str = "short"
_EXORDIUM: str = "standard_exposition"
_SEQUENCEABILITY_WEIGHT: float = 0.5

_VALID_MODES: tuple[str, ...] = ("major", "minor")


def build_search_brief(
    *, mode: str, seed: int, length_bars: int,
    metre: tuple[int, int], harmonic_rhythm: str,
    opening_degree: int = _DEFAULT_OPENING_DEGREE,
    voice_count: int = _VOICE_COUNT,
    invertible: bool = True,
) -> ResolvedBrief:
    """The genre-free brief for one DCP sweep unit. *mode* is "major" or
    "minor" (a "both" sweep runs each in turn); *length_bars*, *metre* and
    *harmonic_rhythm* are the operator-owned frame; *seed* drives the per-unit
    RNG. *opening_degree* is the swept opening dimension -- the tonic (1) or the
    dominant (5); the subject opens on exactly this degree. *voice_count* is 2 (the
    S+CS1 invention sweep, the default -- byte-identical) or 3 (the sinfonia
    layered-CS2 sweep, design S8): it sizes the register-neutral solver domain
    (_solver_ranges reads brief.voice_count) and keys the library frame folder.
    *invertible* False sweeps a LINE frame (sg_engaging_subjects_solution.md 4.6/4.7): each
    composed subject's countersubject CONSTRUCTED from Bach's countersubject figures, the
    octave required, each subject's first-drawn survivor listed.
    Every other field is the widest legal value or an inert placeholder -- the search
    is gated by invertibility, not by a genre, affect or key."""
    assert mode in _VALID_MODES, f"mode must be major|minor, got {mode!r}"
    assert opening_degree in _VALID_OPENING_DEGREES, (
        f"opening_degree must be in {_VALID_OPENING_DEGREES}, got {opening_degree!r}"
    )
    assert voice_count in (2, 3), f"voice_count must be 2 or 3, got {voice_count!r}"
    home_key: str = _MAJOR_KEY if mode == "major" else _MINOR_KEY
    return ResolvedBrief(
        genre=_GENRE,
        affect=_AFFECT,
        mode=mode,
        home_key=home_key,
        subject_key_path=[home_key],
        answer_key_path=None,
        archetype=_ARCHETYPE,
        metre=metre,
        voice_count=voice_count,
        subject_length_bars=length_bars,
        # Inert on the pair path (invertibility is certified post-hoc, never pushed into
        # generation), but kept in the imitative convention len == voice_count - 1: [7] for
        # a duet, [7, 7] for the triple (octave double counterpoint on each new pair).
        inversion_distances=[_INVERSION_DISTANCES[0]] * (voice_count - 1),
        stretto=_STRETTO,
        opening_degree=opening_degree,
        harmonic_rhythm=harmonic_rhythm,
        scope=_SCOPE,
        opening_octave=_OPENING_OCTAVE,
        subject_modulates=_SUBJECT_MODULATES,
        answer_interval=_ANSWER_INTERVAL,
        exordium=_EXORDIUM,
        seed=seed,
        sequenceability_weight=_SEQUENCEABILITY_WEIGHT,
        rhythmic_archetype=_RHYTHMIC_ARCHETYPE,
        notes_per_bar=_NOTES_PER_BAR,
        contour=_CONTOUR,
        interval_vocabulary=IntervalVocabulary(
            step_bias=_STEP_BIAS,
            max_leap_semitones=_MAX_LEAP_SEMITONES,
            ascending_bias=_ASCENDING_BIAS,
            chromaticism=_CHROMATICISM,
            min_characteristic_leap_semitones=_MIN_CHARACTERISTIC_LEAP_SEMITONES,
        ),
        invertible=invertible,
    )


# The frame length whose composed heads draw their rhythm by Bach's counts (operator ruling 2026-09-15):
# on a 1-bar frame the corpus-weighted head leaves the subject more room, 0.7 notes more over the sweep's
# population (common.constants HEAD_RHYTHM_CORPUS). A longer frame has room after its head, so it keeps
# the distinctive draw.
_CORPUS_HEAD_RHYTHM_BARS: int = 1


def sweep_head_rhythm_policy(*, length_bars: int) -> str:
    """How a complex sweep's composed heads draw their opening rhythm for a *length_bars* frame."""
    assert length_bars >= 1, f"a subject frame is at least one bar, got {length_bars}"
    return HEAD_RHYTHM_CORPUS if length_bars == _CORPUS_HEAD_RHYTHM_BARS else HEAD_RHYTHM_DISTINCTIVE
