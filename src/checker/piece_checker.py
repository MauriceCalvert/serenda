"""Piece-level fault checker (acceptance criterion 2, v1_plan ruling 6).

Checks a complete rendered piece -- a flat list of Notes across all
voices -- for every kind in PIECE_FAULT_KINDS, among them:

- parallel perfect intervals at common offsets (D013), octaves on
  consecutive BEATS with a voice moving between them (W4, the beat-sampled
  arm the note-to-note walk cannot see), and similar perfects or contrary
  octaves on consecutive beats or subdivisions that neither of those two
  reports (`metric_parallels`, the metric class, docs/Tier4_Specs/metric_parallels.md)
- unprepared strong-beat dissonance (R015)
- range and spacing violations
- span-boundary violations (R016)

Each fault is tiered by D012 (`_assign_severities`): an error gates the
audition, a warning informs and steers, a cadence-scoped kind is an error
only inside an authentic cadence. Faults are reported, never raised
(D015): the full list comes back so the whole piece can be diagnosed in
one pass. The checker is a gate, not a fixer (D008): it changes nothing.

This module is the FACADE (M008): check_piece is the orchestrator; the
check groups live in cohesive sibling modules (piece_checker_faults,
piece_checker_timeline, piece_checker_applicator, piece_checker_parallels,
piece_checker_beat_octaves, piece_checker_geometry, piece_checker_chromatic,
piece_checker_dissonance, piece_checker_exposed_seconds,
piece_checker_exposed_sustain, piece_checker_proximity,
piece_checker_crossing, piece_checker_harmony, piece_checker_repetition,
piece_checker_repeat_runs, piece_checker_pitch_field, piece_checker_final,
piece_checker_spans, piece_checker_parts) and the long-standing ones are re-exported here so
external callers resolve the public surface unchanged.

LINES and SONORITY (G3d, docs/Tier3_Design/scarlatti_grips/design.md S4): the line kinds read
each voice as its line (`_split_by_voice`, the line rule); the sonority kinds -- range,
unwarranted chromatic, unresolved struck second, crossing and unison on the hand envelope,
cross relation, exposed second -- also read the members struck with each line note
(`theory.voice_line.voice_members`) through the predicates of piece_checker_sonority.

Spec: docs/Tier4_Specs/piece_checker.md.
"""

import logging
from fractions import Fraction

from common.constants import PIECE_VALID_METRE_DENOMINATORS
from common.domain import HarmonicGrid, Note
from common.domain_presence import PresenceRest
from theory.voice_line import voice_members

from checker.pair_scope import PairScope, VoiceNames
from checker.piece_checker_applicator import (
    _all_voice_pairs,
    verticals_for_pair,
    for_simultaneous_pairs,
)
from checker.piece_checker_beat_octaves import _check_beat_octaves, _check_metric_parallels
from checker.piece_checker_chromatic import (
    _check_chromatic_warrant,
    _check_cross_relations,
    _steps_to_licit,
)
from checker.piece_checker_crossing import (
    _crossing_fault,
    _unison_fault,
    voice_crossing_faults,
    voice_unison_faults,
)
from checker.piece_checker_dissonance import (
    _check_pair_dissonance,
    _check_strong_beat_dissonance,
)
from checker.piece_checker_exposed_seconds import (
    _check_exposed_pair,
    _check_exposed_seconds,
    _voice_leap_isolated,
)
from checker.piece_checker_exposed_sustain import exposed_second_over_sustain
from checker.piece_checker_parallel_seconds import parallel_seconds
from checker.piece_checker_struck_second import unresolved_struck_second
from checker.piece_checker_final import check_final_sonority
from checker.piece_checker_faults import PieceFault, PieceSpan, VerticalPair
from checker.piece_checker_harmony import check_chord_stated, check_rooted_arrivals
from checker.piece_checker_proximity import _check_masked_resolutions
from checker.piece_checker_geometry import _check_ranges
from common.domain_ground import PlannedGround
from checker.piece_checker_ground import check_ground
from checker.piece_checker_repetition import (
    _check_literal_repeats,
    _check_repetition_invariant,
)
from checker.piece_checker_pitch_field import check_pitch_field
from checker.piece_checker_repeat_runs import check_repeat_runs, repeat_runs
from checker.piece_checker_parallels import (
    _check_pair_parallels,
    _check_parallel_perfects,
    _pair_parallels_from_verticals,
    find_pair_parallels,
    is_parallel_perfect_pair,
)
from checker.piece_checker_handoffs import handoff_faults
from checker.piece_checker_parts import part_faults
from checker.piece_checker_render import at, line, midi, pcs, voices, window
from checker.piece_checker_sonority import Members
from checker.piece_checker_spans import _assign_severities, _check_span_boundaries
from checker.piece_checker_timeline import (
    _is_pedal_at,
    _note_index_at,
    _note_sounding_at,
    _pair_common_offsets,
    _sounding_walk,
    _split_by_voice,
)

_logger: logging.Logger = logging.getLogger(__name__)


def check_piece(
    notes: list[Note],
    metre: tuple[int, int],
    spans: list[PieceSpan] | None = None,
    voice_ranges: dict[int, tuple[int, int]] | None = None,
    harmonic_grid: HarmonicGrid | None = None,
    cadence_onsets: tuple[Fraction, ...] | None = None,
    retrieved_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    free_tail_spans: tuple[tuple[Fraction, Fraction], ...] = (),
    check_span_boundary: bool = True,
    open_strings: dict[int, frozenset[int]] | None = None,
    runner_by_bar: dict[int, int] | None = None,
    *,
    pairs: PairScope,
    presence_rests: tuple[PresenceRest, ...] = (),
    rotation_owners: dict[int, int] | None = None,
    ground: PlannedGround | None = None,
) -> list[PieceFault]:
    """Check a complete piece. Returns every fault found, each tiered by D012
    (`_assign_severities`: error, warning, or cadence-scoped).

    pairs: the PAIR INPUT, REQUIRED and named (checker.pair_scope; nvoice_parts.md
    S8.2): which voice pairs the crossing and unison checks visit (shared-body pairs
    only, #0103) and which member of each is the upper, and the word a crossing's
    detail names a voice by;
    and the distinct-body pairs the part kinds visit (`part_fusion`, `part_collision`,
    S5.4) with the formation's veto bounds, which only a formation's scope carries.
    The final gate passes the scoring's formation (`formation_scope`: every pair of
    one body, oriented by the body's order, the parts' labels);
    every scoring-free caller passes `PAIR_DEFAULT` (one body, every pair in index
    order, the rank names), which is what the retired `voice_bodies=None` gave
    them. There is no silent default.
    notes: all voices, any order; voice index identifies the line.
    spans: R016 boundaries; when None the span check is skipped
    (the driver always passes them; None is for partial fixtures).
    check_span_boundary: when False the R016 span-boundary check is skipped even
    though `spans` is given -- the woven surface (weave_realizer_wiring) is laid as
    ONE continuous body, not rendered span-by-span, so its notes legitimately cross
    the plan's nominal span ends (a stretto follower runs past its lead's entry bar);
    `spans` is still passed for the crossing/unison exemptions and D012 severities.
    voice_ranges: per-voice (low, high) concert MIDI, one for EVERY voice
    sounding: the checker holds no instrument and no default range (nvoice_parts.md
    S10.6 item 159), so a voice without an entry is refused (`PairScope.range_of`).
    A composed piece passes its scoring's compass, a register-free check
    `FULL_MIDI_RANGE`, a tool or a test `driver_capability.default_voice_ranges`.
    harmonic_grid: chromatic warrant (amended L007/L010, OD-1/B2).
    When given, every sounded pitch outside its slot's natural scale
    must be licensed by the slot; when None the check is skipped
    (pre-grid fixtures and the entry planner's pre-grid gate).
    cadence_onsets: the cadence bars as absolute onsets. Structural arrivals
    must be ROOTED (piece_checker_harmony); the piece start is read off the grid,
    but a cadence is not derivable from it, so the driver passes them. None means
    cadences are not checked for rooting -- the piece start still is. (A bare key
    change is NOT an arrival -- corpus revision, piece_checker_harmony docstring.)
    retrieved_spans: [lo, hi) onset ranges owned by a verbatim retrieved cadence
    gesture. chord_not_stated and unrooted_arrival are scoped OUT of these spans --
    a transplanted real-Bach gesture is not generated harmony to police
    (piece_checker_harmony._in_spans); unprepared_dissonance AND masked_resolution are
    scoped out for verticals/resolutions INTERNAL to a span (Bach's own spacing, seated
    by a rigid transpose), but kept at the seam; exposed_second_over_sustain is scoped
    out; and unwarranted_chromatic gains L010's retrieved-gesture warrant there (a tone
    keeping the key contract the gesture's draw certified it by -- the grid over the span
    is a half-bar annotation, not the gesture's harmony), every other warrant intact.
    Default () exempts nothing.
    open_strings: per-voice open-string pitches of the body each voice rides
    (Scoring.voice_open_strings). The repeat-run law (#0491) reads it to tell a
    bariolage from a dead repeat, and the literal-repeat gate's P1 (D019,
    checker.repetition_pedal) to spare a bariolage over an open-string pedal; both
    read an unaccompanied BOWED line only -- a piece of one voice whose body declares
    strings. None (the default, and every partial fixture) skips the law and exempts
    nothing from the gate, exactly as a missing harmonic_grid skips the chromatic
    checks.
    runner_by_bar: bar -> the voice the PLAN seats as runner there (each span texture's
    runner, S1.0 C18): `bar_shape_repeat` then reads each bar's runner, never crossing a runner
    change, and leaves unplanned bars (the close) unaudited (RQ5). None (the default: a plan with
    no span texture, and every partial fixture) keeps the highest-mean lead voice.
    presence_rests / rotation_owners: the PLAN's entry marks and rotation owners per bar (T1d.2g): the
    plan-versus-surface warnings `unmarked_handoff` and `part_never_leads` read them on the notes
    (checker.piece_checker_handoffs). Empty / None (the defaults, every caller with no rotation plan) emit nothing.
    free_tail_spans: [lo, hi) onset ranges owned by an episode's directed FREE TAIL
    (finding 0314). Scopes the masked_resolution rule OUT of these spans in
    _check_masked_resolutions (a directed 2-voice tail sheds its leading tone by leap;
    operator ruling). NB: this no longer touches chord_not_stated -- the chordal third
    is now omissible EVERYWHERE (check_chord_stated / _omissible_third, operator ruling
    2026-08-24), so the third exemption needs no span. Default () exempts nothing.
    """
    _check_inputs(notes=notes, metre=metre, pairs=pairs)

    by_voice: dict[int, list[Note]] = _split_by_voice(notes=notes)
    # The SONORITY beside the lines (G3d, design S4): each line note's group members, read by the sonority kinds
    # (range, chromatic warrant, cross relation, exposed second, crossing and unison on the envelope); the line kinds
    # read by_voice alone. One grouping, the line rule's (theory.voice_line).
    members: Members = voice_members(notes=notes)

    faults: list[PieceFault] = []
    faults.extend(_check_ranges(
        by_voice=by_voice,
        voice_ranges=voice_ranges,
        pairs=pairs,
        members=members,
    ))
    ground_faults = check_ground(ground=ground, notes=notes)
    faults.extend(ground_faults + _check_literal_repeats(
        by_voice=by_voice, metre=metre, open_strings=open_strings, ground=None if ground_faults else ground))
    faults.extend(_check_repetition_invariant(
        by_voice=by_voice,
        metre=metre,
        runner_by_bar=runner_by_bar,
    ))
    # D013's note-to-note walk, W4's beat-sampled one and the metric class neither of them reports
    # (metric_parallels), side by side: one statement, because check_piece sits at the M008
    # function cap.
    faults.extend(_check_parallel_perfects(by_voice=by_voice)
                  + _check_beat_octaves(by_voice=by_voice, metre=metre)
                  + _check_metric_parallels(by_voice=by_voice, metre=metre))
    faults.extend(_check_strong_beat_dissonance(
        by_voice=by_voice,
        metre=metre,
        retrieved_spans=retrieved_spans,
    ))
    faults.extend(_check_exposed_seconds(
        by_voice=by_voice,
        metre=metre,
        members=members,
    ))
    faults.extend(_check_masked_resolutions(
        by_voice=by_voice, free_tail_spans=free_tail_spans,
        retrieved_spans=retrieved_spans,
    ))
    faults.extend(exposed_second_over_sustain(
        notes=notes, metre=metre, retrieved_spans=retrieved_spans))
    faults.extend(unresolved_struck_second(notes=notes, retrieved_spans=retrieved_spans)
                  + parallel_seconds(notes=notes, retrieved_spans=retrieved_spans))
    faults.extend(check_pitch_field(notes=notes, metre=metre))
    # The NOTES, chords intact: by_voice keeps a chord's head, which would read a chord's
    # lowest member as a restatement (the law groups the voices itself).
    faults.extend(check_repeat_runs(
        notes=notes, metre=metre, open_strings=open_strings,
    ))
    # #0399: the LAST chord, which no rule judged -- a bare fourth ended a piece with 0 errors.
    # Unconditional: it is dropped by KIND at the two-voice fragment gates, so it needs no flag
    # and nothing here guesses whether these notes are a whole piece.
    faults.extend(check_final_sonority(notes=notes))
    if spans is not None and check_span_boundary:
        faults.extend(_check_span_boundaries(
            notes=notes,
            spans=spans,
            metre=metre,
        ))
    if harmonic_grid is not None:
        faults.extend(_check_chromatic_warrant(
            by_voice=by_voice,
            harmonic_grid=harmonic_grid,
            retrieved_spans=retrieved_spans,
            members=members,
        ))
        faults.extend(_check_cross_relations(
            by_voice=by_voice,
            harmonic_grid=harmonic_grid,
            metre=metre,
            members=members,
        ))
        # The notes against the PLANNED chord. Every check above this reads the
        # voices against each other or against the KEY; these two are the only
        # ones that read the CHORD (operator ruling 2026-08-07).
        faults.extend(check_chord_stated(
            notes=notes, grid=harmonic_grid, metre=metre,
            retrieved_spans=retrieved_spans,
        ))
        faults.extend(check_rooted_arrivals(
            notes=notes, grid=harmonic_grid,
            cadences=cadence_onsets if cadence_onsets is not None else (),
            retrieved_spans=retrieved_spans,
        ))
    faults.extend(voice_crossing_faults(
        by_voice=by_voice,
        metre=metre,
        spans=spans,
        pairs=pairs,
        members=members,
    ))
    # The shared-body unison (the hand envelope: line + members) and the distinct-body PART kinds (the NOTES, chords
    # intact: they read a part by its top, as the census does -- piece_checker_parts), side by side: one statement, M008.
    faults.extend(voice_unison_faults(
        by_voice=by_voice,
        metre=metre,
        spans=spans,
        pairs=pairs,
        members=members,
    ) + part_faults(notes=notes, metre=metre, pairs=pairs, spans=spans)
      + handoff_faults(notes=notes, metre=metre, rests=presence_rests, owners=rotation_owners or {}))

    faults = _assign_severities(faults=faults, spans=spans)
    faults.sort(key=lambda f: (f.onset, f.kind, f.voices))
    return faults


def check_weave_surface(*, notes: list[Note], metre: tuple[int, int],
                        voice_ranges: dict[int, tuple[int, int]], pairs: PairScope,
                        check_parallels: bool = True, check_repeats: bool = True) -> list[PieceFault]:
    """Read the fragment rules used by the weave, in the same order as the piece checker."""
    _check_inputs(notes=notes, metre=metre, pairs=pairs)
    by_voice = _split_by_voice(notes=notes)
    faults = _check_ranges(by_voice=by_voice, voice_ranges=voice_ranges, pairs=pairs,
                           members=voice_members(notes=notes))
    if check_repeats:
        faults.extend(_check_literal_repeats(by_voice=by_voice, metre=metre, open_strings=None))
    if check_parallels:
        faults.extend(_check_parallel_perfects(by_voice=by_voice))
    faults.extend(_check_strong_beat_dissonance(by_voice=by_voice, metre=metre, retrieved_spans=()))
    faults.extend(_check_masked_resolutions(by_voice=by_voice, free_tail_spans=(), retrieved_spans=()))
    faults.extend(exposed_second_over_sustain(notes=notes, metre=metre, retrieved_spans=()))
    faults.extend(unresolved_struck_second(notes=notes, retrieved_spans=()))
    faults = _assign_severities(faults=faults, spans=None)
    faults.sort(key=lambda f: (f.onset, f.kind, f.voices))
    return faults


def _check_inputs(*, notes: list[Note], metre: tuple[int, int], pairs: PairScope) -> None:
    """check_piece's preconditions, refused by name (a helper: check_piece sits at the M008 function cap)."""
    assert isinstance(pairs, PairScope), (
        f"check_piece: `pairs` must name the pair input -- the scoring's formation "
        f"(checker.pair_scope.formation_scope) at the final gate, checker.pair_scope.PAIR_DEFAULT for a "
        f"scoring-free caller -- never a stand-in: got {pairs!r} (nvoice_parts.md S8.2)"
    )
    assert len(notes) > 0, "check_piece: empty note list"
    assert metre[1] in PIECE_VALID_METRE_DENOMINATORS, (
        f"check_piece: metre denominator {metre[1]} not in "
        f"{sorted(PIECE_VALID_METRE_DENOMINATORS)}"
    )
    for n in notes:
        assert n.duration > Fraction(0), (
            f"check_piece: non-positive duration {n.duration} at onset {n.onset} "
            f"voice {n.voice} -- fix the renderer, not the checker (D008)"
        )


def report_faults(*, faults: list[PieceFault], metre: tuple[int, int], names: VoiceNames) -> None:
    """Log a FINAL, accepted fault list to the console for the operator.

    check_piece is called many times per compose as an internal oracle (seat
    ranking, cross-rep counting, the DCP certifier), so logging inside it floods
    the console with transient faults from candidate surfaces that never reach the
    piece. The checker therefore only RETURNS faults; the two genuine display sites
    -- the compose gate (driver_pipeline._gate_and_score) and check_piece_cli --
    call this once on the final surface.

    ERRORS are the acceptance criterion (they gate and score); they go to the
    console at ERROR. WARNINGS never gate or score, but the operator wants to SEE
    them at the compose gate (ruling 2026-08-24, superseding the 2026-07-06 drop to
    DEBUG), so they go to the console at WARNING. The log record's own level name
    then carries the tier -- `line` no longer tags `[error]`/`[warning]` in the text.
    Rendered as music, never in the checker's own units: the operator judges by ear
    and reads bars and note names, so `at 12 voices=() ... [11] never sound in
    [12, 13)` reported nothing he could act on (piece_checker_render). *names* is the
    pair input's (`PairScope.names`): the parts' labels at the compose gate, the rank
    words at the CLI.
    """
    for f in faults:
        _logger.log(
            logging.ERROR if f.severity == "error" else logging.WARNING,
            "%s", line(fault=f, metre=metre, names=names),
        )
