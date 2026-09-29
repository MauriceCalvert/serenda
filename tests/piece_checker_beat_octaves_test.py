"""Falsifiable fixtures for W4's beat-octave rule (`checker.piece_checker_beat_octaves`).

The rule: two SUCCESSIVE beat verticals (the metre's beats, `theory.metre_beats`) both a perfect
octave/unison class, with at least one voice having changed pitch -- similar, contrary or oblique,
any notes between. A held octave is one sonority; an open beat breaks the chain. The kind is a
WARNING (ruling 2026-09-18) and enters no generation or seat gate: the seats PRICE it.

Every fixture is authored from that rule, none taken from composed output (E008).

REJECT halves (E007): the passing-sixteenth case is invisible to D013 (asserted), so a walk over
common offsets fails it; the contrary and oblique cases fail a rule that tested direction; the 12/8
and 3/8 cases fail a beat model that read the denominator unit as the beat in a compound metre, or a
dotted group in 3/8; the three-voice case fails a walk that named the wrong pair; the off-beat
fragment fails a walk phased on the fragment's own start. The PASS halves fail a rule that counted a
held octave, skipped an open beat, or paired two beats that are not adjacent. The tier pins fail a
kind left untiered, or one that leaked into a gate. The partition must-reject re-enacts the omission
W4 found (masked_resolution emitted and tiered but absent from PIECE_FAULT_KINDS) on the constants'
own source and must refuse it at import. The pins cover both of the metric module's kinds: W4's
`beat_octaves` and the metric class's `metric_parallels` (docs/Tier4_Specs/metric_parallels.md).
"""
import ast
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import pytest

import common.constants_piece as constants_piece
from checker.piece_checker import PieceFault, PieceSpan
# Aliased: pytest's python_functions = check_* would otherwise collect the imported function.
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_beat_octaves import (
    KIND,
    METRIC_KIND,
    MOTIONS,
    find_pair_beat_octaves,
    is_beat_octave_pair,
    motion_name,
)
from common.constants_piece import (
    PAIR_GATE_HARD_KINDS,
    PIECE_CADENCE_SCOPED_KINDS,
    PIECE_ERROR_KINDS,
    PIECE_FAULT_KINDS,
    PIECE_WARNING_KINDS,
    SUBJECT_CLASS_HARD_KINDS,
    TWO_VOICE_HARD_ERROR_KINDS,
)
from common.domain import Note

METRE: tuple[int, int] = (4, 4)
Q: Fraction = Fraction(1, 4)
H: Fraction = Fraction(1, 2)
E: Fraction = Fraction(1, 8)
S: Fraction = Fraction(1, 16)


def _n(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _kinds(faults: list[PieceFault]) -> set[str]:
    return {f.kind for f in faults}


def _voice(notes: list[Note], voice: int) -> list[Note]:
    return [n for n in notes if n.voice == voice]


def _pair_faults(notes: list[Note], metre: tuple[int, int]) -> list[PieceFault]:
    return find_pair_beat_octaves(_voice(notes, 0), _voice(notes, 1), metre=metre)


def _beat_octaves(notes: list[Note], metre: tuple[int, int]) -> list[PieceFault]:
    return [f for f in _check_piece(notes=notes, metre=metre) if f.kind == KIND]


# ---------------------------------------------------------------------------
# Must reject
# ---------------------------------------------------------------------------


def _passing_sixteenth() -> list[Note]:
    """C5/C4 on beat 1, E5/E4 on beat 2; the upper voice passes through D5 on the last sixteenth
    of beat 1, so D013's common offsets read C5/C4 -> D5/C4 -> E5/E4 and see no perfect pair."""
    return [_n(72, Fraction(0), 3 * S, 0), _n(74, 3 * S, S, 0), _n(76, Q, Q, 0),
            _n(60, Fraction(0), Q, 1), _n(64, Q, Q, 1)]


def check_octaves_on_beats_one_and_two_through_a_passing_sixteenth() -> None:
    notes: list[Note] = _passing_sixteenth()
    faults: list[PieceFault] = _pair_faults(notes, METRE)
    assert [(f.kind, f.onset, f.voices, f.detail) for f in faults] == [
        (KIND, Q, (0, 1), "beat octaves (similar): C5/C4 -> E5/E4")]
    kinds: set[str] = _kinds(_check_piece(notes=notes, metre=METRE))
    assert KIND in kinds
    assert "parallel_perfect" not in kinds, "D013 sees this pair; the fixture no longer isolates W4"


def check_the_checker_and_the_seat_detector_are_one_authority() -> None:
    notes: list[Note] = _passing_sixteenth()
    seat: list[PieceFault] = _pair_faults(notes, METRE)
    walk: list[PieceFault] = _beat_octaves(notes, METRE)
    assert [(f.onset, f.voices, f.detail) for f in walk] == [(f.onset, f.voices, f.detail) for f in seat]
    assert all(f.severity == "error" for f in seat), "a seat counts raw faults; only check_piece tiers"


def check_contrary_octaves_on_adjacent_beats() -> None:
    """B4/B3 -> F#5/F#3: the upper voice rises, the lower falls, and D013 exempts contrary motion."""
    notes: list[Note] = [_n(71, Fraction(0), Q, 0), _n(78, Q, Q, 0),
                         _n(59, Fraction(0), Q, 1), _n(54, Q, Q, 1)]
    faults: list[PieceFault] = _pair_faults(notes, METRE)
    assert [(f.onset, f.detail.split(":")[0]) for f in faults] == [(Q, "beat octaves (contrary)")]
    assert "parallel_perfect" not in _kinds(_check_piece(notes=notes, metre=METRE))


def check_oblique_octaves_one_voice_holding_the_other_leaping_an_octave() -> None:
    """The upper voice holds C5 across beats 1-2; the lower leaps C4 -> C3."""
    notes: list[Note] = [_n(72, Fraction(0), H, 0),
                         _n(60, Fraction(0), Q, 1), _n(48, Q, Q, 1)]
    faults: list[PieceFault] = _pair_faults(notes, METRE)
    assert [(f.onset, f.detail.split(":")[0]) for f in faults] == [(Q, "beat octaves (oblique)")]
    assert KIND in _kinds(_check_piece(notes=notes, metre=METRE))


def check_12_8_reads_its_beats_at_the_dotted_quarter() -> None:
    """Octaves on the first two DOTTED beats of 12/8 are the class; octaves on its first two
    EIGHTHS, with a sixth on the second dotted beat, are not."""
    dotted: list[Note] = [_n(72, Fraction(0), 3 * E, 0), _n(74, 3 * E, 3 * E, 0),
                          _n(60, Fraction(0), 3 * E, 1), _n(62, 3 * E, 3 * E, 1)]
    assert [f.onset for f in _pair_faults(dotted, (12, 8))] == [3 * E]
    assert KIND in _kinds(_check_piece(notes=dotted, metre=(12, 8)))
    eighths: list[Note] = [_n(72, Fraction(0), E, 0), _n(74, E, E, 0), _n(71, 2 * E, E, 0),
                           _n(72, 3 * E, 3 * E, 0),
                           _n(60, Fraction(0), E, 1), _n(62, E, E, 1), _n(67, 2 * E, E, 1),
                           _n(64, 3 * E, 3 * E, 1)]
    assert _pair_faults(eighths, (12, 8)) == []


def check_3_8_reads_its_beats_at_the_eighth() -> None:
    """3/8 is simple triple (#0476): C5/C4 -> D5/D3 on its first two eighths is the class."""
    notes: list[Note] = [_n(72, Fraction(0), E, 0), _n(74, E, E, 0), _n(76, 2 * E, E, 0),
                         _n(60, Fraction(0), E, 1), _n(50, E, E, 1), _n(55, 2 * E, E, 1)]
    faults: list[PieceFault] = _pair_faults(notes, (3, 8))
    assert [(f.onset, f.detail.split(":")[0]) for f in faults] == [(E, "beat octaves (contrary)")]
    assert KIND in _kinds(_check_piece(notes=notes, metre=(3, 8)))


def check_three_voices_name_the_octave_pair() -> None:
    """Voices 0 and 2 move in octaves; voice 1 makes thirds and sixths against both."""
    notes: list[Note] = [_n(76, Fraction(0), Q, 0), _n(79, Q, Q, 0),
                         _n(72, Fraction(0), Q, 1), _n(76, Q, Q, 1),
                         _n(64, Fraction(0), Q, 2), _n(67, Q, Q, 2)]
    assert [(f.onset, f.voices) for f in _beat_octaves(notes, METRE)] == [(Q, (0, 2))]


def check_a_fragment_is_read_on_the_piece_s_beats() -> None:
    """A fragment starting on the second eighth: its beats are the piece's (1/4, 1/2), not its own
    start plus a quarter (1/8, 3/8). Both readings see octaves; only the phase decides where."""
    notes: list[Note] = [_n(72, E, Q, 0), _n(74, 3 * E, Q, 0),
                         _n(60, E, Q, 1), _n(62, 3 * E, Q, 1)]
    assert [f.onset for f in _pair_faults(notes, METRE)] == [H]


# ---------------------------------------------------------------------------
# Must pass
# ---------------------------------------------------------------------------


def check_an_octave_then_a_third_passes() -> None:
    notes: list[Note] = [_n(72, Fraction(0), Q, 0), _n(76, Q, Q, 0), _n(60, Fraction(0), H, 1)]
    assert _pair_faults(notes, METRE) == []


def check_a_held_octave_passes_sustained_or_restruck() -> None:
    sustained: list[Note] = [_n(72, Fraction(0), H, 0), _n(60, Fraction(0), H, 1)]
    restruck: list[Note] = [_n(72, Fraction(0), Q, 0), _n(72, Q, Q, 0),
                            _n(60, Fraction(0), Q, 1), _n(60, Q, Q, 1)]
    assert _pair_faults(sustained, METRE) == []
    assert _pair_faults(restruck, METRE) == []


def check_an_open_beat_between_two_octaves_breaks_the_chain() -> None:
    """C5/C4 on beat 1, the upper voice silent on beat 2, D5/D4 on beat 3."""
    notes: list[Note] = [_n(72, Fraction(0), Q, 0), _n(74, H, Q, 0),
                         _n(60, Fraction(0), H, 1), _n(62, H, Q, 1)]
    assert _pair_faults(notes, METRE) == []
    assert KIND not in _kinds(_check_piece(notes=notes, metre=METRE))


def check_octave_sixth_octave_passes() -> None:
    """C5/C4, A4/C4, D5/D4 on beats 1-2-3: the two octaves are two beats apart."""
    notes: list[Note] = [_n(72, Fraction(0), Q, 0), _n(69, Q, Q, 0), _n(74, H, Q, 0),
                         _n(60, Fraction(0), H, 1), _n(62, H, Q, 1)]
    assert _pair_faults(notes, METRE) == []


def check_an_octave_restruck_through_a_neighbour_is_held() -> None:
    """C5/C4 on beat 3; the upper voice turns C5-D5 and is back on C5 at beat 4 over the held C4 --
    the same sonority on both beats (T3's `held`), not a beat-to-beat octave."""
    notes: list[Note] = [_n(72, H, E, 0), _n(74, H + E, E, 0), _n(72, 3 * Q, Q, 0),
                         _n(60, H, H, 1)]
    assert _pair_faults(notes, METRE) == []
    assert KIND not in _kinds(_check_piece(notes=notes, metre=METRE))


# ---------------------------------------------------------------------------
# The predicate, the motion names, the empty voice
# ---------------------------------------------------------------------------


def check_motion_name_returns_all_four_names() -> None:
    got: dict[str, str] = {
        "held": motion_name(a1=72, b1=60, a2=72, b2=60),
        "oblique": motion_name(a1=72, b1=60, a2=72, b2=48),
        "similar": motion_name(a1=72, b1=60, a2=74, b2=62),
        "contrary": motion_name(a1=71, b1=59, a2=78, b2=54),
    }
    assert all(name == value for name, value in got.items()), got
    assert set(got.values()) == set(MOTIONS)


def check_the_predicate_wants_two_octaves_and_a_move() -> None:
    assert is_beat_octave_pair(a1=72, b1=60, a2=74, b2=62)
    assert is_beat_octave_pair(a1=60, b1=60, a2=62, b2=62), "a unison is the octave class"
    assert not is_beat_octave_pair(a1=72, b1=60, a2=72, b2=60), "held"
    assert not is_beat_octave_pair(a1=72, b1=60, a2=74, b2=65), "the second vertical is a ninth"
    assert not is_beat_octave_pair(a1=72, b1=65, a2=74, b2=62), "the first vertical is a fifth"


def check_an_empty_voice_has_no_beat_octave() -> None:
    notes: list[Note] = [_n(72, Fraction(0), Q, 0), _n(74, Q, Q, 0)]
    assert find_pair_beat_octaves(notes, [], metre=METRE) == []
    assert find_pair_beat_octaves([], notes, metre=METRE) == []
    assert find_pair_beat_octaves([], [], metre=METRE) == []


# ---------------------------------------------------------------------------
# The tier
# ---------------------------------------------------------------------------


def check_beat_octaves_is_a_warning_with_or_without_spans() -> None:
    notes: list[Note] = _passing_sixteenth()
    bare: list[PieceFault] = _beat_octaves(notes, METRE)
    cadence: list[PieceFault] = [f for f in _check_piece(
        notes=notes, metre=METRE,
        spans=[PieceSpan(name="cadence@1", start=Fraction(0), end=H)]) if f.kind == KIND]
    assert bare and all(f.severity == "warning" for f in bare)
    assert cadence and all(f.severity == "warning" for f in cadence), "never cadence-scoped"


def check_beat_octaves_is_tiered_and_enters_no_gate() -> None:
    for kind in (KIND, METRIC_KIND):
        assert kind in PIECE_FAULT_KINDS and kind in PIECE_WARNING_KINDS, kind
        for gate in (PIECE_ERROR_KINDS, PIECE_CADENCE_SCOPED_KINDS, TWO_VOICE_HARD_ERROR_KINDS,
                     PAIR_GATE_HARD_KINDS, SUBJECT_CLASS_HARD_KINDS):
            assert kind not in gate, (kind, gate)


def _load_constants_with(mutate: Callable[[ast.Module], None]) -> None:
    """Execute constants_piece.py's own source after `mutate` has edited its syntax tree."""
    path: Path = Path(constants_piece.__file__)
    tree: ast.Module = ast.parse(path.read_text(encoding="utf-8"))
    mutate(tree)
    exec(compile(tree, str(path), "exec"), {"__name__": "constants_piece_mutant"})


def _kind_set(tree: ast.Module, name: str) -> ast.Set:
    """The `{...}` literal inside `NAME: frozenset[str] = frozenset({...})`."""
    values: list[ast.expr] = [
        node.value for node in tree.body
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
        and node.target.id == name and node.value is not None]
    assert len(values) == 1 and isinstance(values[0], ast.Call), f"{name}: not one frozenset(...) assignment"
    literal: ast.expr = values[0].args[0]
    assert isinstance(literal, ast.Set), f"{name}: not a set literal"
    return literal


def _drop(name: str, kind: str) -> Callable[[ast.Module], None]:
    def mutate(tree: ast.Module) -> None:
        literal: ast.Set = _kind_set(tree, name)
        literal.elts = [e for e in literal.elts if not (isinstance(e, ast.Constant) and e.value == kind)]
    return mutate


def _add(name: str, kind: str) -> Callable[[ast.Module], None]:
    def mutate(tree: ast.Module) -> None:
        _kind_set(tree, name).elts.append(ast.Constant(value=kind))
        ast.fix_missing_locations(tree)
    return mutate


def check_the_constants_load_unmutated() -> None:
    """The harness itself refuses nothing, so the refusals below are the assert's."""
    _load_constants_with(lambda tree: None)


def check_an_emitted_kind_missing_from_the_vocabulary_is_refused_at_import() -> None:
    with pytest.raises(AssertionError, match="severity tiers and PIECE_FAULT_KINDS disagree"):
        _load_constants_with(_drop("PIECE_FAULT_KINDS", "masked_resolution"))


def check_an_untiered_kind_is_refused_at_import() -> None:
    for kind in (KIND, METRIC_KIND):
        with pytest.raises(AssertionError, match="severity tiers and PIECE_FAULT_KINDS disagree"):
            _load_constants_with(_drop("PIECE_WARNING_KINDS", kind))


def check_an_unlisted_metric_kind_is_refused_at_import() -> None:
    with pytest.raises(AssertionError, match="severity tiers and PIECE_FAULT_KINDS disagree"):
        _load_constants_with(_drop("PIECE_FAULT_KINDS", METRIC_KIND))


def check_a_kind_in_two_tiers_is_refused_at_import() -> None:
    for kind in (KIND, METRIC_KIND):
        with pytest.raises(AssertionError, match="two severity tiers"):
            _load_constants_with(_add("PIECE_ERROR_KINDS", kind))
